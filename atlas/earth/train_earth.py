"""Atlas-Earth-10M (atlas/PREREG_EARTH.md §3): one Atlas core shared by every Earth element, each element with its own
input layer, reconstruction layer, forcing embedding, decoder and geometry-bias MLP; at most 10,000,000 trainable
parameters in total. Trained from scratch, seed 800, on the training years of every element together; the checkpoint
with the lowest mean validation error (2024; slow indices 2015-2017) is the one tested.

Data
  EARTH_DATA  the files of the release earth-data-v1 (fetch_earth.py): ocean.npz, sealevel.npz, rivers.npz, uscrn.npz,
              air_<k>.npz, slow.npz
  WX_DATA     the Atlas-WX observations: stations.json and wx_<YYYY>.npz (values [stations, hours of the year, 6]),
              2014-2025 (weather element; first five variables T, Td, WD, WS, SLP)

Each element is a set of sites with an hourly, daily or monthly series. A training window is one centre site and its
k-1 nearest sites of the same element: L steps in, H steps out, quantiles 10/50/90 by pinball loss, plus
reconstruction of 15% hidden inputs (the Atlas-WX recipe). Values are standardised with training-years statistics:
per variable over all sites (weather, air, ocean, uscrn), per site (sea level; rivers after log1p), per series (slow).

  python train_earth.py --selftest                                     # synthetic data, CPU, minutes
  python train_earth.py --steps 120000 --tag earth10m                  # Atlas-Earth-10M
  python train_earth.py --steps 120000 --tag wxonly10m --only weather  # the weather-only control (prediction E-10)
Re-running the same command resumes from OUT/<tag>_last.pt.
"""
import argparse, glob, json, math, os, sys, time

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from atlas.model import Atlas, QS                         # noqa: E402

EARTH = os.environ.get("EARTH_DATA", "/content/earth-data-v1")
WX = os.environ.get("WX_DATA", "/content/drive/MyDrive/PWM-WX/isd")
OUT = os.environ.get("ATLAS_OUT", "/content/drive/MyDrive/PWM-EARTH/runs")
DEV = "cuda" if torch.cuda.is_available() else "cpu"
MAX_TOTAL = 10_000_000
MIN_TRAIN_COVER = 0.05                                     # sites scaled per site need >= 5% of training steps present
SEED = 800
U, STATIC, GEO = 4, 4, 3

# element: variables, step, input L, horizon H, latent steps S, neighbourhood k, standardisation, lower bounds
ELEMENTS = {
    "weather":  dict(C=5, step="h", L=48, H=24, S=4, k=16, norm="var", lo=None),
    "air":      dict(C=3, step="h", L=72, H=72, S=4, k=8, norm="var", lo=[0, 0, 0]),
    "ocean":    dict(C=3, step="h", L=48, H=72, S=4, k=8, norm="var", lo=[0, 0, -3]),
    "sealevel": dict(C=1, step="h", L=72, H=72, S=4, k=8, norm="site", lo=None),
    "uscrn":    dict(C=7, step="h", L=48, H=72, S=4, k=8, norm="var", lo=[0, 0, 0, None, None, None, 0]),
    "rivers":   dict(C=1, step="D", L=30, H=10, S=2, k=8, norm="site_log", lo=None),
    "slow":     dict(C=1, step="M", L=36, H=6, S=2, k=7, norm="site", lo=None),
}
STEP_H = {"h": 1.0, "D": 24.0, "M": 730.485}
# split boundaries (dates, UTC) per step type: train < val_start <= validation < test_start
SPLIT = {"h": ("2024-01-01", "2025-01-01", "2026-01-01"), "D": ("2024-01-01", "2025-01-01", "2026-01-01"),
         "M": ("2015-01", "2018-01", "2026-01")}


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


# ------------------------------------------------------------------------------------------------ data
def idx_of(t0, step, date):
    unit = {"h": "h", "D": "D", "M": "M"}[step]
    return int((np.datetime64(date, unit) - np.datetime64(t0, unit)) / np.timedelta64(1, unit))


def neighbours(lat, lon, k):
    la, lo = np.radians(np.nan_to_num(lat)), np.radians(np.nan_to_num(lon))
    x = np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], 1)
    k = min(k, len(lat))
    nb = np.argsort(-(x @ x.T), 1)[:, :k]
    for i in range(len(lat)):
        row = [i] + [j for j in nb[i] if j != i]
        nb[i] = row[:k]
    return nb


def geometry(lat, lon, nb):
    la, lo = np.radians(np.nan_to_num(lat)[nb]), np.radians(np.nan_to_num(lon)[nb])
    dlo = (lo[:, None, :] - lo[:, :, None] + np.pi) % (2 * np.pi) - np.pi
    east = 6.371 * dlo * np.cos((la[:, None, :] + la[:, :, None]) / 2); north = 6.371 * (la[:, None, :] - la[:, :, None])
    return np.stack([east, north, np.sqrt(east ** 2 + north ** 2)], -1).astype(np.float32)


class MemZ:
    """A float16 array on local disk ([N, T, C], np.memmap) indexed like the in-memory torch tensor: returns torch
    tensors on the CPU. Used when the machine has too little RAM to hold the weather element (~9 GB)."""

    def __init__(self, mm):
        self.mm, self.shape, self.device = mm, mm.shape, torch.device("cpu")

    def numel(self):
        return int(np.prod(self.shape))

    def __getitem__(self, idx):
        idx = tuple(i.cpu().numpy() if isinstance(i, torch.Tensor) else i for i in (idx if isinstance(idx, tuple) else (idx,)))
        return torch.from_numpy(np.ascontiguousarray(self.mm[idx]))

    def float(self):
        return torch.from_numpy(np.asarray(self.mm, np.float32))


def ram_gb():
    try:
        return int(open("/proc/meminfo").read().split("MemTotal:")[1].split()[0]) / 1e6
    except Exception:
        return 999.0


def weather_lowmem(st, n, cfg, path="/content/wx_Z.npy"):
    """Weather element without holding 2014-2025 in RAM: per-variable statistics from every 7th training hour, then
    each year standardised straight into a float16 memmap on local disk. Same values as the in-memory path."""
    years = list(range(2014, 2026))
    lens = [int((np.datetime64(f"{y + 1}-01-01T00") - np.datetime64(f"{y}-01-01T00")) / np.timedelta64(1, "h")) for y in years]
    T, C = sum(lens), cfg["C"]
    n = min(n, np.load(os.path.join(WX, "wx_2014.npz"))["values"].shape[0])
    s1 = np.zeros(C); s2 = np.zeros(C); cnt = np.zeros(C); t = 0
    for y, L in zip(years, lens):
        if y <= 2023:
            v = np.load(os.path.join(WX, f"wx_{y}.npz"))["values"][:n, :, :C].astype(np.float16).astype(np.float32)
            idx = np.arange((7 - t % 7) % 7, L, 7); sub = v[:, idx]
            sub = sub.astype(np.float64)                      # float32 sums over ~1e8 values lose precision
            ok = np.isfinite(sub); s1 += np.where(ok, sub, 0).sum((0, 1)); s2 += np.where(ok, sub * sub, 0).sum((0, 1)); cnt += ok.sum((0, 1))
            del v, sub
        t += L
    mu = (s1 / np.maximum(cnt, 1)); sd = np.sqrt(np.maximum(s2 / np.maximum(cnt, 1) - mu * mu, 0))
    mu = np.nan_to_num(mu)[None, None].astype(np.float32); sd = np.where(sd > 1e-6, sd, 1.0)[None, None].astype(np.float32)
    log(f"  weather scalers computed on disk: mu {np.round(mu.ravel(), 3).tolist()} sd {np.round(sd.ravel(), 3).tolist()}")
    if os.environ.get("ATLAS_WX_SCALERS"):                 # the scalers a checkpoint was trained with (v1's): exact
        sc = json.load(open(os.environ["ATLAS_WX_SCALERS"]))
        mu = np.array(sc["mu"], np.float32).reshape(1, 1, -1)[..., :C]; sd = np.array(sc["sd"], np.float32).reshape(1, 1, -1)[..., :C]
        log(f"  weather scalers from {os.environ['ATLAS_WX_SCALERS']}: mu {np.round(mu.ravel(), 3).tolist()} sd {np.round(sd.ravel(), 3).tolist()}")
    mm = np.lib.format.open_memmap(path, mode="w+", dtype=np.float16, shape=(n, T, C))
    t = 0; present = 0
    for y, L in zip(years, lens):
        v = np.load(os.path.join(WX, f"wx_{y}.npz"))["values"][:n, :, :C].astype(np.float16).astype(np.float32)
        present += int(np.isfinite(v).sum()); mm[:, t:t + L] = ((v - mu) / sd).astype(np.float16); t += L
        del v
        log(f"  weather {y} written to {path}")
    mm.flush()
    return MemZ(np.load(path, mmap_mode="r")), mu, sd, present / max(1, n * T * C)


class Element:
    """One element's standardised values Z [N, T, C] (float16, NaN missing), neighbours, geometry, static features."""

    def __init__(self, name, x, lat, lon, elev, t0, ids, cfg, pre=None):
        self.name, self.cfg, self.t0, self.ids = name, cfg, str(t0), list(ids)
        st = cfg["step"]; a, b, c = (idx_of(t0, st, d) for d in SPLIT[st])
        T_ = x.shape[1] if pre is None else pre[0].shape[1]
        self.split = {"train": (0, a), "val": (a, b), "test": (b, min(c, T_))}
        if pre is not None:                                    # low-memory path: Z on disk, statistics given
            self.Z, self.mu, self.sd, frac = pre
            N, T, C = self.Z.shape
        else:
            N, T, C = x.shape
        if pre is not None:
            pass
        elif cfg["norm"] == "var":                               # per-variable statistics from a training subsample
            sub = x[:, :a:7].astype(np.float32)
            mu = np.nanmean(sub, (0, 1))[None, None]; sd = np.nanstd(sub, (0, 1))[None, None]; del sub
        else:
            tr = x[:, :a].astype(np.float32)
            if cfg["norm"] == "site_log":
                tr = np.log1p(np.maximum(tr, 0))
            mu = np.nanmean(tr, 1, keepdims=True); sd = np.nanstd(tr, 1, keepdims=True); del tr
        if pre is None:
            mu = np.nan_to_num(mu); sd = np.where(np.isfinite(sd) & (sd > 1e-6), sd, 1.0)
            self.mu, self.sd = mu.astype(np.float32), sd.astype(np.float32)
            self.Z = torch.empty((N, T, C), dtype=torch.float16)
            present = 0
            for i in range(0, N, 256):                             # standardise in chunks (weather is ~9 GB as float16)
                v = x[i:i + 256].astype(np.float32)
                if cfg["norm"] == "site_log":
                    v = np.log1p(np.maximum(v, 0))
                m_ = self.mu if self.mu.shape[0] == 1 else self.mu[i:i + 256]
                s_ = self.sd if self.sd.shape[0] == 1 else self.sd[i:i + 256]
                present += int(np.isfinite(v).sum())
                self.Z[i:i + 256] = torch.from_numpy(((v - m_) / s_).astype(np.float16))
            frac = present / max(1, N * T * C)
        self.nb = torch.from_numpy(neighbours(lat, lon, cfg["k"]))
        if name == "slow":                                 # the indices are nodes of one small graph, no geometry
            self.geo = torch.zeros(len(ids), self.nb.shape[1], self.nb.shape[1], GEO)
        else:
            self.geo = torch.from_numpy(geometry(lat, lon, self.nb.numpy()))
        self.static = torch.from_numpy(np.stack([np.nan_to_num(lat) / 90, np.sin(np.radians(np.nan_to_num(lon))),
                                                 np.cos(np.radians(np.nan_to_num(lon))), np.nan_to_num(elev) / 1000], 1).astype(np.float32))
        self.h0 = float((np.datetime64(t0, "h") - np.datetime64("2000-01-01T00", "h")) / np.timedelta64(1, "h")) \
            if st != "M" else float(idx_of("2000-01", "M", str(t0)[:7]) * STEP_H["M"])
        log(f"{name}: {len(ids)} sites x {T} {st} x {C} vars; present {frac:.3f}; "
            f"split {self.split}")

    def to(self, dev):
        for k in ("nb", "geo", "static"):
            setattr(self, k, getattr(self, k).to(dev))
        if dev != "cpu" and isinstance(self.Z, torch.Tensor) and self.Z.numel() * 2 < 6e9:
            self.Z = self.Z.to(dev)
        return self

    def time_feats(self, t0, n):
        h = self.h0 + (t0[:, None].float() + torch.arange(n, device=t0.device)[None]) * STEP_H[self.cfg["step"]]
        hod = 2 * math.pi * (h % 24) / 24; doy = 2 * math.pi * ((h / 24.0) % 365.2425) / 365.2425
        return torch.stack([torch.sin(hod), torch.cos(hod), torch.sin(doy), torch.cos(doy)], -1)

    def batch(self, s, t0, hide=0.0, gen=None):
        L, H = self.cfg["L"], self.cfg["H"]
        hd = self.Z.device
        s, t0 = s.to(hd), t0.to(hd)
        ids = self.nb.to(hd)[s]
        tt = t0[:, None] + torch.arange(L + H, device=hd)[None]
        w = self.Z[ids[:, :, None], tt[:, None, :]].float().to(DEV)
        m = torch.isfinite(w).float(); w = torch.nan_to_num(w)
        mc = m[:, :, :L].clone()
        if hide:
            keep = (torch.rand(mc.shape, device=DEV, generator=gen) >= hide).float()
            mc = mc * keep
        tf = self.time_feats(t0.to(DEV), L + H)[:, None].expand(-1, ids.shape[1], -1, -1)
        return dict(yc=w[:, :, :L] * mc, mc=mc, mfull=m[:, :, :L], yfull=w[:, :, :L], uc=tf[:, :, :L], uf=tf[:, :, L:],
                    geo=self.geo[s.to(self.geo.device)].to(DEV), static=self.static[ids.to(self.static.device)].to(DEV),
                    y=w[:, :, L:], my=m[:, :, L:])

    def sample(self, part, B, gen):
        """B (site, start) pairs inside `part` whose centre has >= 25% of target values present."""
        a, b = self.split[part]
        L, H = self.cfg["L"], self.cfg["H"]
        if part == "train":
            lo, hi = 0, b - L - H + 1                                       # targets before the validation start
        else:
            lo, hi = max(0, a - L), b - L - H + 1                           # targets wholly inside the part
        if hi <= lo:
            return None
        out_s, out_t = [], []
        for _ in range(8):
            s = torch.randint(0, len(self.ids), (4 * B,), generator=gen)
            t = torch.randint(lo, hi, (4 * B,), generator=gen)
            tgt = self.Z[s[:, None].to(self.Z.device), (t[:, None] + L + torch.arange(H)[None]).to(self.Z.device)]
            ok = torch.isfinite(tgt.float()).any(-1).float().mean(1).cpu() >= 0.25
            out_s.append(s[ok]); out_t.append(t[ok])
            if sum(len(x) for x in out_s) >= B:
                break
        s = torch.cat(out_s)[:B]; t = torch.cat(out_t)[:B]
        return (s, t) if len(s) else None


def load_npz(path):
    d = np.load(path, allow_pickle=False)
    return {k: d[k] for k in d.files}


def load_elements(only=None, quick=False):
    E = {}
    want = [only] if only else list(ELEMENTS)
    for name in want:
        cfg = ELEMENTS[name]
        try:
            if name == "weather":
                st = json.load(open(os.path.join(WX, "stations.json")))
                n = 60 if quick else len(st)
                lat_, lon_ = np.array([s["lat"] for s in st[:n]]), np.array([s["lon"] for s in st[:n]])
                el_, id_ = np.array([s.get("elev") or 0 for s in st[:n]], float), [s["id"] for s in st[:n]]
                if os.environ.get("ATLAS_LOWMEM") == "1" or (ram_gb() < 40 and not quick):
                    log(f"weather: {ram_gb():.0f} GB RAM, using the on-disk path")
                    pre = weather_lowmem(st, n, cfg, os.environ.get("ATLAS_LOWMEM_PATH", "/content/wx_Z.npy"))
                    m = pre[0].shape[0]
                    E[name] = Element(name, None, lat_[:m], lon_[:m], el_[:m], "2014-01-01T00", id_[:m], cfg, pre=pre)
                    continue
                xs = []
                for y in range(2014, 2026):
                    f = os.path.join(WX, f"wx_{y}.npz")
                    v = np.load(f)["values"][:n, :, :5]
                    xs.append(v.astype(np.float16))
                x = np.concatenate(xs, 1)
                E[name] = Element(name, x, np.array([s["lat"] for s in st[:n]]), np.array([s["lon"] for s in st[:n]]),
                                  np.array([s.get("elev") or 0 for s in st[:n]], float), "2014-01-01T00", [s["id"] for s in st[:n]], cfg)
                continue
            if name == "air":                                # Indian monitors (air_in_*) first; global sample after
                files = sorted(glob.glob(os.path.join(EARTH, "air_in_*.npz"))) + sorted(glob.glob(os.path.join(EARTH, "air_[0-9]*.npz")))
            else:
                files = [os.path.join(EARTH, f"{name}.npz")]
            parts = [load_npz(f) for f in files if os.path.exists(f)]
            parts = [p for p in parts if len(p["ids"])]
            seen = set()
            for p in parts:                                  # a site in two files is kept once (its first file)
                keep = np.array([i not in seen for i in p["ids"]]); seen.update(p["ids"].tolist())
                for k in ("ids", "lat", "lon", "elev", "names", "x"):
                    p[k] = p[k][keep]
            parts = [p for p in parts if len(p["ids"])]
            if not parts:
                log(f"{name}: no data found, element left out"); continue
            x = np.concatenate([p["x"] for p in parts], 0)
            if quick:
                x = x[:40]
            cat = lambda k: np.concatenate([p[k] for p in parts])[:len(x)]
            t0 = str(parts[0]["t0"])
            lat, lon, elev, ids = cat("lat"), cat("lon"), cat("elev"), cat("ids")
            if cfg["norm"] != "var":                         # per-site scalers need training-years data (addendum 3)
                a_ = idx_of(t0, cfg["step"], SPLIT[cfg["step"]][0])
                cov = np.isfinite(x[:, :a_]).any(-1).mean(1)
                keep = cov >= MIN_TRAIN_COVER
                if (~keep).any():
                    log(f"{name}: {int((~keep).sum())} sites left out (< {MIN_TRAIN_COVER:.0%} of training steps present): "
                        f"{list(ids[~keep][:12])}")
                x, lat, lon, elev, ids = x[keep], lat[keep], lon[keep], elev[keep], ids[keep]
            E[name] = Element(name, x, lat, lon, elev, t0, ids, cfg)
        except FileNotFoundError as e:
            log(f"{name}: {e}; element left out")
    return E


# ------------------------------------------------------------------------------------------------ model
CORE = ("enc", "dyn")


def make_views(d, heads, enc_depth, dyn_depth, names, mlp=2):
    views = {}
    for n in names:
        c = ELEMENTS[n]
        views[n] = Atlas(d=d, L=c["L"], H=c["H"], C=c["C"], U=U, enc_depth=enc_depth, dyn_depth=dyn_depth, lat_steps=c["S"],
                         heads=heads, spatial=True, geo_dim=GEO, lo=c["lo"] if c["lo"] is None else
                         [(-1e9 if v is None else v) for v in c["lo"]], static=STATIC, mlp=mlp)
    base = views[names[0]]
    for n in names[1:]:                                    # one shared core (Atlas-100M arrangement)
        v = views[n]; v.enc = base.enc; v.dyn = base.dyn
        v.sp.n, v.sp.qkv, v.sp.o = base.sp.n, base.sp.qkv, base.sp.o
    return nn.ModuleDict(views)


def n_unique(m):
    return sum(p.numel() for p in {id(p): p for p in m.parameters()}.values())


def sized_views(names, heads=8, enc_depth=4, dyn_depth=4, budget=MAX_TOTAL):
    lo, hi = 1, 128
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if n_unique(make_views(mid * heads, heads, enc_depth, dyn_depth, names)) <= budget:
            lo = mid
        else:
            hi = mid - 1
    return make_views(lo * heads, heads, enc_depth, dyn_depth, names), lo * heads


# The physics bounds of Atlas apply to the model's own (standardised) outputs, so element bounds are set in
# standardised units after loading: lo_std = (lo - mu) / sd per variable (sites sharing a variable scaler only).
def set_bounds(views, E):
    for n, v in views.items():
        c = ELEMENTS[n]
        if c["lo"] is None or c["norm"] != "var" or n not in E:
            v.lo = None
            if hasattr(v, "lo_t"):
                del v.lo_t
            continue
        mu, sd = E[n].mu[0, 0], E[n].sd[0, 0]
        lo = [(-1e9 if b is None else (b - mu[j]) / sd[j]) for j, b in enumerate(c["lo"])]
        v.register_buffer("lo_t", torch.tensor(lo, dtype=torch.float32)[:, None], persistent=False)


def pinball(q, y, m):
    e = y[..., None] - q
    qs = torch.tensor(QS, device=q.device)
    return (torch.maximum(qs * e, (qs - 1) * e) * m[..., None]).sum() / m.sum().clamp(min=1) / 3


def loss_on(view, b):
    q, rec, _ = view(b["yc"], b["mc"], b["uc"], b["uf"], b["geo"], None, b["static"])
    lp = pinball(q, b["y"], b["my"])
    hid = b["mfull"] * (1 - b["mc"])
    lr = ((rec - b["yfull"]) ** 2 * hid).sum() / hid.sum().clamp(min=1)
    return lp + 0.1 * lr


@torch.no_grad()
def evaluate(views, E, part="val", n=2048, bs=256):
    """Mean over variables of the centre site's median MAE in standardised units (= MAE / training std)."""
    out = {}
    for name, el in E.items():
        g = torch.Generator().manual_seed(12345)
        sm = el.sample(part, n, g)
        if sm is None:
            continue
        s, t = sm; ae = torch.zeros(el.cfg["C"], device=DEV); cnt = torch.zeros_like(ae)
        v = views[name]; v.eval()
        for i in range(0, len(s), bs):
            b = el.batch(s[i:i + bs], t[i:i + bs])
            q, _, _ = v(b["yc"], b["mc"], b["uc"], b["uf"], b["geo"], None, b["static"])
            e = (q[:, 0, :, :, 1] - b["y"][:, 0]).abs() * b["my"][:, 0]
            ae += e.sum((0, 1)); cnt += b["my"][:, 0].sum((0, 1))
        per = (ae / cnt.clamp(min=1)).cpu().numpy()
        out[name] = float(np.mean(per[cnt.cpu().numpy() > 0])) if (cnt > 0).any() else float("nan")
    return out


# ------------------------------------------------------------------------------------------------ training
def train(a):
    torch.manual_seed(SEED); np.random.seed(SEED)
    E = load_elements(a.only, a.quick)
    assert E, "no element data found (EARTH_DATA, WX_DATA)"
    names = list(E)
    views, d = sized_views(names, a.heads, a.enc_depth, a.dyn_depth, a.budget)
    set_bounds(views, E)
    views = views.to(DEV)
    for el in E.values():
        el.to(DEV)
    total = n_unique(views)
    assert total <= MAX_TOTAL, total
    log(f"Atlas-Earth: elements {names}; width d={d}; {total:,} trainable parameters (limit {MAX_TOTAL:,}); device {DEV}")
    w = np.array([math.sqrt(max(1, len(E[n].ids) * (E[n].split["train"][1]))) for n in names]); w = w / w.sum()
    log("element sampling weights:", dict(zip(names, np.round(w, 3))))
    opt = torch.optim.AdamW(views.parameters(), lr=a.lr, weight_decay=0.01)
    sched = torch.optim.lr_scheduler.LambdaLR(opt, lambda s: min(1.0, (s + 1) / 2000) * 0.5 * (1 + math.cos(math.pi * min(s, a.steps) / a.steps)))
    os.makedirs(OUT, exist_ok=True)
    last, best_f = os.path.join(OUT, f"{a.tag}_last.pt"), os.path.join(OUT, f"{a.tag}_best.pt")
    step, best, hist = 0, float("inf"), []
    if os.path.exists(last):
        ck = torch.load(last, map_location=DEV)
        views.load_state_dict(ck["sd"]); opt.load_state_dict(ck["opt"]); sched.load_state_dict(ck["sched"])
        step, best, hist = ck["step"], ck["best"], ck["hist"]
        log(f"resumed at step {step}, best {best:.5f}")
    gen = torch.Generator().manual_seed(SEED + step)
    rng = np.random.default_rng(SEED + step)
    bf16 = DEV == "cuda" and torch.cuda.is_bf16_supported()      # A100/L4: bfloat16; T4: float16 with loss scaling
    amp_dtype = torch.bfloat16 if bf16 else torch.float16
    scaler = torch.amp.GradScaler(enabled=DEV == "cuda" and not bf16)
    t_start = time.time()
    while step < a.steps:
        views.train()
        name = names[rng.choice(len(names), p=w)]
        el = E[name]
        sm = el.sample("train", a.batch, gen)
        if sm is None:
            continue
        b = el.batch(*sm, hide=0.15, gen=None)
        with torch.autocast("cuda", dtype=amp_dtype, enabled=DEV == "cuda"):
            loss = loss_on(views[name], b)
        opt.zero_grad(set_to_none=True)
        scaler.scale(loss).backward()
        scaler.unscale_(opt); nn.utils.clip_grad_norm_(views.parameters(), 1.0)
        scaler.step(opt); scaler.update(); sched.step(); step += 1
        if step % 200 == 0:
            log(f"step {step} {name} loss {loss.item():.4f} lr {sched.get_last_lr()[0]:.2e} {(time.time() - t_start) / 200:.3f}s/step")
            t_start = time.time()
        if step % a.eval_every == 0 or step == a.steps:
            ev = evaluate(views, E, "val", a.eval_n)
            mean = float(np.nanmean(list(ev.values())))
            hist.append(dict(step=step, mean=mean, **ev))
            log(f"VAL step {step}: mean {mean:.5f} " + " ".join(f"{k} {v:.4f}" for k, v in ev.items()))
            meta = dict(elements=names, cfg={n: ELEMENTS[n] for n in names}, d=d, heads=a.heads, enc_depth=a.enc_depth,
                        dyn_depth=a.dyn_depth, params=total, seed=SEED, prereg="atlas/PREREG_EARTH.md",
                        scalers={n: dict(mu=E[n].mu.tolist() if E[n].mu.size < 64 else None,
                                         sd=E[n].sd.tolist() if E[n].sd.size < 64 else None, t0=E[n].t0) for n in names})
            if mean < best:
                best = mean
                torch.save(dict(sd=views.state_dict(), step=step, val=ev, mean=mean, **meta), best_f)
                log(f"  new best -> {best_f}")
            torch.save(dict(sd=views.state_dict(), opt=opt.state_dict(), sched=sched.state_dict(), step=step, best=best,
                            hist=hist, **meta), last)
    json.dump(hist, open(os.path.join(OUT, f"{a.tag}_hist.json"), "w"), indent=1)
    log(f"done: best mean validation error {best:.5f}; checkpoint {best_f}")


# ------------------------------------------------------------------------------------------------ self-test
def selftest(a):
    """Synthetic data in the real formats; checks shapes, the 10M limit with every element, a short training run and
    resume. Never touches real data."""
    import tempfile
    global EARTH, WX, OUT
    tmp = tempfile.mkdtemp(); EARTH = WX = tmp; OUT = os.path.join(tmp, "runs")
    rng = np.random.default_rng(0)

    def series(N, T, C, period, scale=1.0, off=0.0):
        t = np.arange(T)
        x = off + scale * (np.sin(2 * np.pi * t / period)[None, :, None] + 0.3 * rng.standard_normal((N, T, C)))
        x[rng.random(x.shape) < 0.1] = np.nan
        return x.astype(np.float32)

    NH = int((np.datetime64("2026-01-01T00") - np.datetime64("2014-01-01T00")) / np.timedelta64(1, "h"))
    ND = NH // 24; NM = (2025 - 1950 + 1) * 12
    spec = {"ocean": (12, NH, 3, 24, "2014-01-01T00", "h"), "sealevel": (10, NH, 1, 12.42, "2014-01-01T00", "h"),
            "uscrn": (10, NH, 7, 24, "2014-01-01T00", "h"), "rivers": (10, ND, 1, 365, "2014-01-01", "D"),
            "slow": (7, NM, 1, 12, "1950-01", "M"), "air_0": (12, NH, 3, 24, "2014-01-01T00", "h")}
    for nm, (N, T, C, per, t0, st) in spec.items():
        x = series(N, T, C, per, 2.0, 5.0)
        np.savez_compressed(os.path.join(tmp, f"{nm}.npz"), ids=np.array([f"{nm}{i}" for i in range(N)]),
                            lat=rng.uniform(5, 35, N).astype(np.float32), lon=rng.uniform(65, 95, N).astype(np.float32),
                            elev=np.zeros(N, np.float32), names=np.array([f"s{i}" for i in range(N)]), t0=t0, step=st,
                            vars=np.array([f"v{j}" for j in range(C)]), units=np.array(["u"] * C), x=x)
    st = [dict(id=f"W{i}", lat=float(rng.uniform(5, 35)), lon=float(rng.uniform(65, 95)), elev=100.0) for i in range(20)]
    json.dump(st, open(os.path.join(tmp, "stations.json"), "w"))
    for y in range(2014, 2026):
        n = int((np.datetime64(f"{y + 1}-01-01T00") - np.datetime64(f"{y}-01-01T00")) / np.timedelta64(1, "h"))
        np.savez_compressed(os.path.join(tmp, f"wx_{y}.npz"), values=series(20, n, 6, 24, 5.0, 15.0).astype(np.float16))
    full, d = sized_views(list(ELEMENTS))
    log(f"full Atlas-Earth-10M with all {len(ELEMENTS)} elements: d={d}, {n_unique(full):,} parameters")
    assert n_unique(full) <= MAX_TOTAL
    a.quick = True; a.steps = 60; a.eval_every = 30; a.eval_n = 64; a.batch = 16; a.budget = 400_000
    train(a)
    a.steps = 80; train(a)                                                  # resume
    ck = torch.load(os.path.join(OUT, f"{a.tag}_best.pt"), map_location="cpu")
    log("SELFTEST OK:", ck["elements"], f"{ck['params']:,} params", {k: round(v, 3) for k, v in ck["val"].items()})


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--only", choices=list(ELEMENTS))
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--tag", default="earth10m")
    ap.add_argument("--steps", type=int, default=120000)
    ap.add_argument("--batch", type=int, default=256)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--heads", type=int, default=8)
    ap.add_argument("--enc-depth", type=int, default=4)
    ap.add_argument("--dyn-depth", type=int, default=4)
    ap.add_argument("--budget", type=int, default=MAX_TOTAL)
    ap.add_argument("--eval-every", type=int, default=4000)
    ap.add_argument("--eval-n", type=int, default=4096)
    a = ap.parse_args()
    selftest(a) if a.selftest else train(a)

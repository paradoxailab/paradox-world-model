"""Atlas-Earth-10M-H (atlas/PREREG_EARTH_V2.md): the v1 model plus guidance channels — the issued forecasts of other
systems for every forecast hour — for weather (IFS, GFS, AIFS), ocean (GFS-Wave) and USCRN sunlight and soil (GFS).
Warm start from the tested v1 checkpoint; `gemb` starts at zero, so step 0 reproduces v1 exactly (checked at start).

Data (in addition to train_earth.py's EARTH_DATA and WX_DATA, unchanged):
  NWP_DATA    issued IFS / GFS / AIFS at the 8,791 stations: <dir>/<system>/<system>_<YYYYMM>.npz (fetch_nwp_runs.py;
              2024-02..2025-12 is the Atlas-WX Stage 2 archive); files may also sit flat in EARTH_GUIDE
  EARTH_GUIDE gfswave_<YYYY-MM>.npz, gfsrad_<YYYY-MM>.npz, gfssoil_<YYYY-MM>.npz (releases earth-opponents-v1 and
              earth-guidance-v2) and, for 2026, <system>_<YYYYMM>.npz

Splits (v2): train to 2025-08-31 (guided windows from 2024-02-01), validation 2025-09-01..2025-12-31; scalers stay v1's.

  python train_earth_v2.py --selftest
  python train_earth_v2.py --v1-ckpt <runs>/earth10m_best.pt --tag earth10mH --steps 40000
"""
import argparse, glob, hashlib, json, math, os, sys, time

import numpy as np
import torch
import torch.nn as nn

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import train_earth as T                                    # noqa: E402
from atlas.model import Atlas                             # noqa: E402

DEV = T.DEV
SEED = 801
GUIDED = {"weather": 21, "ocean": 3, "uscrn": 4}
SPLIT_V2 = {"h": ("2025-09-01", "2026-01-01", "2026-12-01"), "D": ("2025-09-01", "2026-01-01", "2026-12-01"),
            "M": ("2025-09", "2026-01", "2026-12")}
G_START, G_END = np.datetime64("2024-02-01", "D"), np.datetime64("2026-12-01", "D")    # guidance days (00 UTC runs)
P_DROP = 0.2
NWP_VARS = ["T", "Td", "WS", "WD", "SLP"]                  # first five of fetch_nwp_runs VARS
WX_IDX = {"T": 0, "Td": 1, "WS": 3, "SLP": 4}              # in the weather element (T, Td, WD, WS, SLP)
log = T.log


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def months(a=G_START, b=G_END):
    m = a.astype("datetime64[M]")
    while m < b.astype("datetime64[M]"):
        yield m
        m += 1


def interp_hours(raw, steps, H, first=1):
    """raw [..., S] values at issued leads `steps` (hours, may hold NaN) -> [..., H] at hours first..first+H-1, linear
    in time between the nearest issued leads that are present on a 3-hourly grid, else on a 6-hourly grid."""
    steps = np.asarray(steps)
    out = None
    for grid in (3, 6):
        hrs = np.arange(first, first + H)
        lo = (hrs // grid) * grid; hi = lo + grid; w = (hrs - lo) / grid
        il = np.searchsorted(steps, lo); ih = np.searchsorted(steps, hi)
        ok = (il < len(steps)) & (ih < len(steps))
        il, ih = np.clip(il, 0, len(steps) - 1), np.clip(ih, 0, len(steps) - 1)
        ok &= (steps[il] == lo) & (steps[ih] == hi)
        v = raw[..., il] * (1 - w) + raw[..., ih] * w
        v = np.where(ok, v, np.nan)
        out = v if out is None else np.where(np.isfinite(out), out, v)
    return out


class Guide:
    """Guidance of one element for every 00 UTC day in [G_START, G_END): `get(sites [B, k], days [B])` -> [B, k, H, G]."""

    def __init__(self, el, name, nwp_dir, gdir):
        self.name, self.el, self.H = name, el, el.cfg["H"]
        self.days = np.arange(G_START, G_END)
        self.ids = {str(s): i for i, s in enumerate(el.ids)}
        N, D = len(el.ids), len(self.days)
        mu, sd = el.mu.reshape(-1), el.sd.reshape(-1)
        if name == "weather":
            self.steps = list(range(0, 25, 3))
            R = np.full((D, len(self.steps), N, 3, 5), np.nan, np.float16)
            for k, sysn in enumerate(("ifs", "gfs", "aifs")):
                for m in months():
                    f = None
                    for c in (os.path.join(nwp_dir, sysn, f"{sysn}_{str(m).replace('-', '')}.npz"),
                              os.path.join(gdir, f"{sysn}_{str(m).replace('-', '')}.npz")):
                        if os.path.exists(c):
                            f = c; break
                    if f is None:
                        continue
                    z = np.load(f); Vz = z["values"]
                    runs = np.array(z["runs"]).astype("datetime64[h]"); st = list(np.array(z["steps"]))
                    js = [st.index(s) for s in self.steps if s in st]; jo = [self.steps.index(s) for s in self.steps if s in st]
                    for i, r in enumerate(runs):
                        if r.astype(int) % 24 != 0:
                            continue
                        d = int((r.astype("datetime64[D]") - G_START) / np.timedelta64(1, "D"))
                        if 0 <= d < D:
                            v = np.asarray(Vz[i][js][:, :N, :5])
                            R[d, jo, :v.shape[1], k] = v
                log(f"guidance weather {sysn}: {int(np.isfinite(R[:, 0, 0, k, 0].astype(np.float32)).sum())} days with a run")
            self.R = torch.from_numpy(R)
            self.mu, self.sd = mu, sd
        elif name == "ocean":
            self.steps = list(range(0, 73, 3))
            R = np.full((D, len(self.steps), N, 2), np.nan, np.float16)
            for m in months():
                f = os.path.join(gdir, f"gfswave_{m}.npz")
                if os.path.exists(f):
                    self._fill(R, f, lambda v: v)
            self.R = torch.from_numpy(R)
            self.mu, self.sd = mu[:2], sd[:2]
        else:                                                   # uscrn: SOLARAD (3-h means 3..72), soil 24..240
            self.steps = list(range(3, 73, 3)); self.ssteps = [24, 48, 72]
            R = np.full((D, len(self.steps), N, 1), np.nan, np.float16)
            S = np.full((D, 3, N, 2), np.nan, np.float16)
            for m in months():
                f = os.path.join(gdir, f"gfsrad_{m}.npz")
                if os.path.exists(f):
                    self._fill(R, f, lambda v: v)
                f = os.path.join(gdir, f"gfssoil_{m}.npz")
                if os.path.exists(f):
                    self._fill(S, f, lambda v: v[:, :3])
            self.R, self.S = torch.from_numpy(R), torch.from_numpy(S)
            self.mu, self.sd = mu[[0, 1, 3]], sd[[0, 1, 3]]
        have = np.isfinite(self.R[:, 0 if name != "uscrn" else 1, :, 0].float().numpy() if name != "weather"
                           else self.R[:, 0, :, 0, 0].float().numpy())
        log(f"guidance {name}: {have.any(1).sum()} of {D} days, site-days present {have.mean():.3f}")

    def _fill(self, R, f, sel):
        z = np.load(f)
        ids = [str(s) for s in z["ids"]]; pos = [self.ids.get(s, -1) for s in ids]
        runs = np.array(z["runs"]).astype("datetime64[D]")
        v = sel(np.asarray(z["values"]))                         # [runs, steps, sites, vars]
        for i, r in enumerate(runs):
            d = int((r - G_START) / np.timedelta64(1, "D"))
            if 0 <= d < R.shape[0]:
                for j, p in enumerate(pos):
                    if p >= 0:
                        R[d, :, p] = v[i, :, j, :R.shape[-1]]

    def day_index(self, date):
        return int((np.datetime64(date, "D") - G_START) / np.timedelta64(1, "D"))

    def get(self, sites, days):
        """sites [B, k] (element site indices), days [B] (day indices) -> float tensor [B, k, H, G] on DEV."""
        s = sites.cpu().numpy(); d = days.cpu().numpy()
        H = self.H
        if self.name == "weather":
            r = self.R[d[:, None], :, s].float().numpy()                 # [B, k, S, 3, 5]
            r = np.moveaxis(r, 2, -1)                                    # [B, k, 3, 5, S]
            wd = np.radians(r[..., 3, :])
            comp = {"T": r[..., 0, :], "Td": r[..., 1, :], "WS": r[..., 2, :], "SLP": r[..., 4, :],
                    "sin": np.sin(wd), "cos": np.cos(wd)}
            ch = []
            for key in ("T", "Td", "WS", "SLP", "sin", "cos"):
                v = interp_hours(comp[key], self.steps, H)               # [B, k, 3, H]
                if key in WX_IDX:
                    j = WX_IDX[key]; v = (v - self.mu[j]) / self.sd[j]
                ch.append(v)
            g = np.stack(ch, -1)                                         # [B, k, 3, H, 6]
            flag = (np.isfinite(g[..., 0]).mean(-1) >= 0.5).astype(np.float32)   # [B, k, 3]
            g = np.nan_to_num(g) * flag[..., None, None]
            g = np.concatenate([np.moveaxis(g, 2, 3).reshape(*g.shape[:2], H, 18),
                                np.repeat(flag[:, :, None, :], H, 2)], -1)           # [B, k, H, 21]
        elif self.name == "ocean":
            r = np.moveaxis(self.R[d[:, None], :, s].float().numpy(), 2, -1)          # [B, k, 2, S]
            v = interp_hours(r, self.steps, H)                                         # [B, k, 2, H]
            v = (v - self.mu[None, None, :, None]) / self.sd[None, None, :, None]
            flag = (np.isfinite(v[:, :, 0]).mean(-1) >= 0.5).astype(np.float32)
            v = np.nan_to_num(np.moveaxis(v, 2, -1)) * flag[..., None, None]
            g = np.concatenate([v, np.repeat(flag[:, :, None, None], H, 2)], -1)       # [B, k, H, 3]
        else:
            r = self.R[d[:, None], :, s].float().numpy()[..., 0]                       # [B, k, 24]
            blk = (np.arange(1, H + 1) + 2) // 3 - 1                                   # hour h -> block ending 3*ceil(h/3)
            sol = r[..., np.clip(blk, 0, r.shape[-1] - 1)]
            so = np.moveaxis(self.S[d[:, None], :, s].float().numpy(), 2, -1)          # [B, k, 2, 3] at 24, 48, 72
            hrs = np.arange(1, H + 1); x = np.clip(hrs, 24, 72)
            soil = np.stack([np.interp(x, self.ssteps, row) if np.isfinite(row).all() else np.full(H, np.nan)
                             for row in so.reshape(-1, 3)]).reshape(*so.shape[:3], H)    # [B, k, 2, H]
            v = np.concatenate([sol[:, :, None], soil], 2)                             # [B, k, 3, H]
            v = (v - self.mu[None, None, :, None]) / self.sd[None, None, :, None]
            flag = (np.isfinite(v[:, :, 0]).mean(-1) >= 0.5).astype(np.float32)
            v = np.nan_to_num(np.moveaxis(v, 2, -1)) * flag[..., None, None]
            g = np.concatenate([v, np.repeat(flag[:, :, None, None], H, 2)], -1)       # [B, k, H, 4]
        return torch.from_numpy(g.astype(np.float32)).to(DEV)


# ------------------------------------------------------------------------------------------------ data
def v2_split(el):
    st = el.cfg["step"]; T_ = el.Z.shape[1]
    a, b, c = (T.idx_of(el.t0, st, d) for d in SPLIT_V2[st])
    el.split = {"train": (0, a), "val": (a, b), "test": (b, min(c, T_))}


def sample_guided(el, G, part, B, gen):
    """B (site, day) pairs: a 00 UTC day whose window's targets lie inside `part` and whose centre site has >= 25% of
    target values present. Training days start at G_START (the guidance archives)."""
    L, H = el.cfg["L"], el.cfg["H"]
    a, b = el.split[part]
    i0 = lambda d: T.idx_of(el.t0, "h", str(G_START + np.timedelta64(int(d), "D")) + "T00")
    lo = 0 if part == "train" else G.day_index(str(np.datetime64(el.t0, "h") + np.timedelta64(a, "h"))[:10])
    hi = len(G.days)
    while hi > lo and i0(hi - 1) + H >= b:                    # targets before the end of the part
        hi -= 1
    if part != "train":
        while lo < hi and i0(lo) + 1 < a:
            lo += 1
    if hi <= lo:
        return None
    out_s, out_d = [], []
    for _ in range(8):
        s = torch.randint(0, len(el.ids), (4 * B,), generator=gen)
        d = torch.randint(lo, hi, (4 * B,), generator=gen)
        t1 = torch.tensor([i0(x) + 1 for x in d.tolist()])
        tgt = el.Z[s[:, None].to(el.Z.device), (t1[:, None] + torch.arange(H)[None]).to(el.Z.device)]
        ok = torch.isfinite(tgt.float()).any(-1).float().mean(1).cpu() >= 0.25
        out_s.append(s[ok]); out_d.append(d[ok])
        if sum(len(x) for x in out_s) >= B:
            break
    s = torch.cat(out_s)[:B]; d = torch.cat(out_d)[:B]
    if not len(s):
        return None
    t0 = torch.tensor([i0(x) - L + 1 for x in d.tolist()])
    return s, t0, d


def make_batch(el, G, sm, hide=0.0, drop=0.0, gen=None):
    if G is None:
        return el.batch(*sm, hide=hide), None
    s, t0, d = sm
    b = el.batch(s, t0, hide=hide)
    gf = G.get(el.nb[s.to(el.nb.device)].cpu(), d)
    if drop:
        keep = (torch.rand(len(s), generator=gen) >= drop).float().to(DEV)
        gf = gf * keep[:, None, None, None]
    return b, gf


def run(view, b, gf):
    return view(b["yc"], b["mc"], b["uc"], b["uf"], b["geo"], None, b["static"], gf=gf)


# ------------------------------------------------------------------------------------------------ model
def make_views_v2(d, heads, enc_depth, dyn_depth, names, mlp=2):
    views = {}
    for n in names:
        c = T.ELEMENTS[n]
        views[n] = Atlas(d=d, L=c["L"], H=c["H"], C=c["C"], U=T.U, enc_depth=enc_depth, dyn_depth=dyn_depth,
                         lat_steps=c["S"], heads=heads, spatial=True, geo_dim=T.GEO,
                         lo=c["lo"] if c["lo"] is None else [(-1e9 if v is None else v) for v in c["lo"]],
                         static=T.STATIC, mlp=mlp, guide=GUIDED.get(n, 0))
    base = views[names[0]]
    for n in names[1:]:
        v = views[n]; v.enc = base.enc; v.dyn = base.dyn
        v.sp.n, v.sp.qkv, v.sp.o = base.sp.n, base.sp.qkv, base.sp.o
    return nn.ModuleDict(views)


@torch.no_grad()
def evaluate(views, E, Gs, part="val", n=2048, bs=256):
    out = {}
    for name, el in E.items():
        if name == "slow":
            continue
        g = torch.Generator().manual_seed(12345)
        G = Gs.get(name)
        sm = sample_guided(el, G, part, n, g) if G is not None else el.sample(part, n, g)
        if sm is None:
            continue
        ae = torch.zeros(el.cfg["C"], device=DEV); cnt = torch.zeros_like(ae)
        v = views[name]; v.eval()
        for i in range(0, len(sm[0]), bs):
            b, gf = make_batch(el, G, tuple(x[i:i + bs] for x in sm))
            q, _, _ = run(v, b, gf)
            e = (q[:, 0, :, :, 1] - b["y"][:, 0]).abs() * b["my"][:, 0]
            ae += e.sum((0, 1)); cnt += b["my"][:, 0].sum((0, 1))
        per = (ae / cnt.clamp(min=1)).cpu().numpy()
        out[name] = float(np.mean(per[cnt.cpu().numpy() > 0])) if (cnt > 0).any() else float("nan")
    return out


# ------------------------------------------------------------------------------------------------ training
def train(a):
    torch.manual_seed(SEED); np.random.seed(SEED)
    ck1 = torch.load(a.v1_ckpt, map_location="cpu")
    v1sha = sha256(a.v1_ckpt)
    E = T.load_elements(None, a.quick)
    names = [n for n in ck1["elements"] if n in E]
    assert names == list(ck1["elements"]), (names, ck1["elements"])
    for el in E.values():
        v2_split(el)
    Gs = {n: Guide(E[n], n, a.nwp, a.guide_dir) for n in names if n in GUIDED}
    views = make_views_v2(ck1["d"], ck1["heads"], ck1["enc_depth"], ck1["dyn_depth"], names)
    missing, unexpected = views.load_state_dict(ck1["sd"], strict=False)
    assert not unexpected and all(".gemb." in k for k in missing), (missing, unexpected)
    T.set_bounds(views, E)
    views = views.to(DEV)
    for el in E.values():
        el.to(DEV)
    total = T.n_unique(views)
    assert total <= T.MAX_TOTAL, total
    log(f"Atlas-Earth-10M-H: {names}; d={ck1['d']}; {total:,} trainable parameters (limit {T.MAX_TOTAL:,}); "
        f"v1 {a.v1_ckpt} sha256 {v1sha}")
    # function-preserving check: v1 forecasts == v2 forecasts at step 0 (guidance present, gemb zero)
    v1v = T.make_views(ck1["d"], ck1["heads"], ck1["enc_depth"], ck1["dyn_depth"], names)
    v1v.load_state_dict(ck1["sd"]); T.set_bounds(v1v, E); v1v = v1v.to(DEV).eval(); views.eval()
    gen0 = torch.Generator().manual_seed(7); mx = 0.0
    with torch.no_grad():
        for n in names:
            G = Gs.get(n)
            sm = sample_guided(E[n], G, "train", 8, gen0) if G is not None else E[n].sample("train", 8, gen0)
            if sm is None:
                continue
            b, gf = make_batch(E[n], G, sm)
            q1, _, _ = v1v[n](b["yc"], b["mc"], b["uc"], b["uf"], b["geo"], None, b["static"])
            q2, _, _ = run(views[n], b, gf)
            mx = max(mx, float((q1 - q2).abs().max()))
    log(f"function-preserving check: max |v2 - v1| at step 0 = {mx:.3g}")
    assert mx <= 1e-6, mx
    del v1v
    w = np.array([math.sqrt(max(1, len(E[n].ids) * E[n].split["train"][1])) for n in names]); w = w / w.sum()
    opt = torch.optim.AdamW(views.parameters(), lr=a.lr, weight_decay=0.01)
    sched = torch.optim.lr_scheduler.LambdaLR(
        opt, lambda s: min(1.0, (s + 1) / a.warmup) * 0.5 * (1 + math.cos(math.pi * min(s, a.steps) / a.steps)))
    os.makedirs(T.OUT, exist_ok=True)
    last, best_f = os.path.join(T.OUT, f"{a.tag}_last.pt"), os.path.join(T.OUT, f"{a.tag}_best.pt")
    step, best, hist = 0, float("inf"), []
    if os.path.exists(last):
        try:
            ck = torch.load(last, map_location=DEV)
        except Exception as e:                       # a runtime that died mid-write before saves were atomic
            raise SystemExit(f"{last} cannot be read ({type(e).__name__}); not resuming from a damaged checkpoint")
        views.load_state_dict(ck["sd"]); opt.load_state_dict(ck["opt"]); sched.load_state_dict(ck["sched"])
        step, best, hist = ck["step"], ck["best"], ck["hist"]
        log(f"resumed at step {step}, best {best:.5f}")
    gen = torch.Generator().manual_seed(SEED + step); rng = np.random.default_rng(SEED + step)
    bf16 = DEV == "cuda" and torch.cuda.is_bf16_supported()
    amp = torch.bfloat16 if bf16 else torch.float16
    scaler = torch.amp.GradScaler(enabled=DEV == "cuda" and not bf16)
    meta = dict(elements=names, cfg={n: T.ELEMENTS[n] for n in names}, guide=GUIDED, d=ck1["d"], heads=ck1["heads"],
                enc_depth=ck1["enc_depth"], dyn_depth=ck1["dyn_depth"], params=total, seed=SEED,
                prereg="atlas/PREREG_EARTH_V2.md", v1_sha256=v1sha, split=SPLIT_V2, scalers=ck1.get("scalers"))
    t_start = time.time()
    while step < a.steps:
        views.train()
        name = names[rng.choice(len(names), p=w)]
        el, G = E[name], Gs.get(name)
        sm = sample_guided(el, G, "train", a.batch, gen) if G is not None else el.sample("train", a.batch, gen)
        if sm is None:
            continue
        b, gf = make_batch(el, G, sm, hide=0.15, drop=P_DROP, gen=gen)
        with torch.autocast("cuda", dtype=amp, enabled=DEV == "cuda"):
            q, rec, _ = run(views[name], b, gf)
            hid = b["mfull"] * (1 - b["mc"])
            loss = T.pinball(q, b["y"], b["my"]) + 0.1 * ((rec - b["yfull"]) ** 2 * hid).sum() / hid.sum().clamp(min=1)
        opt.zero_grad(set_to_none=True)
        scaler.scale(loss).backward()
        scaler.unscale_(opt); nn.utils.clip_grad_norm_(views.parameters(), 1.0)
        scaler.step(opt); scaler.update(); sched.step(); step += 1
        if step % 200 == 0:
            log(f"step {step} {name} loss {loss.item():.4f} lr {sched.get_last_lr()[0]:.2e} {(time.time() - t_start) / 200:.3f}s/step")
            t_start = time.time()
        if step % a.eval_every == 0 or step == a.steps:
            ev = evaluate(views, E, Gs, "val", a.eval_n)
            mean = float(np.nanmean(list(ev.values())))
            hist.append(dict(step=step, mean=mean, **ev))
            log(f"VAL step {step}: mean {mean:.5f} " + " ".join(f"{k} {v:.4f}" for k, v in ev.items()))
            if mean < best:
                best = mean
                save_atomic(dict(sd=views.state_dict(), step=step, val=ev, mean=mean, **meta), best_f)
                log(f"  new best -> {best_f}")
            save_atomic(dict(sd=views.state_dict(), opt=opt.state_dict(), sched=sched.state_dict(), step=step, best=best,
                             hist=hist, **meta), last)
    json.dump(hist, open(os.path.join(T.OUT, f"{a.tag}_hist.json"), "w"), indent=1)
    log(f"done: best mean validation error {best:.5f}; checkpoint {best_f}")


def save_atomic(obj, path):
    """Write to a temporary file next to `path`, then rename: a runtime that dies mid-save leaves the old file intact.
    Changes nothing about what is saved."""
    tmp = path + ".tmp"
    torch.save(obj, tmp)
    os.replace(tmp, path)


def selftest(a):
    """Synthetic data only: a tiny v1 (train_earth selftest), synthetic guidance files in the real formats, the
    function-preserving check, a short v2 run and resume."""
    sa = argparse.Namespace(selftest=True, only=None, quick=True, tag="earth10m", steps=60, batch=16, lr=1e-3, heads=8,
                            enc_depth=4, dyn_depth=4, budget=400_000, eval_every=30, eval_n=64)
    T.selftest(sa)
    tmp = T.EARTH; gdir = os.path.join(tmp, "guide"); nwp = os.path.join(tmp, "nwp"); os.makedirs(gdir); os.makedirs(nwp)
    rng = np.random.default_rng(3)
    st = json.load(open(os.path.join(tmp, "stations.json")))
    for m in list(months(np.datetime64("2025-06-01", "D"), np.datetime64("2026-01-01", "D"))):
        days = np.arange(m.astype("datetime64[D]"), (m + 1).astype("datetime64[D]"))
        runs = np.array([f"{d}T00" for d in days] + [f"{d}T12" for d in days])
        for sysn in ("ifs", "gfs", "aifs"):
            os.makedirs(os.path.join(nwp, sysn), exist_ok=True)
            steps = np.arange(0, 169, 3) if sysn != "aifs" else np.arange(0, 169, 6)
            v = rng.normal(15, 5, (len(runs), len(steps), len(st), 6)).astype(np.float16)
            np.savez_compressed(os.path.join(nwp, sysn, f"{sysn}_{str(m).replace('-', '')}.npz"), values=v, runs=runs, steps=steps)
        for kind, f, steps, V in (("gfswave", "ocean.npz", np.arange(0, 73, 3), 2), ("gfsrad", "uscrn.npz", np.arange(3, 73, 3), 1),
                                  ("gfssoil", "uscrn.npz", np.arange(24, 241, 24), 2)):
            ids = np.load(os.path.join(tmp, f))["ids"]
            np.savez_compressed(os.path.join(gdir, f"{kind}_{m}.npz"), ids=ids, runs=np.array([f"{d}T00" for d in days]),
                                steps=steps, values=rng.normal(2, 1, (len(days), len(steps), len(ids), V)).astype(np.float32))
    global G_START
    G_START = np.datetime64("2025-06-01", "D")                  # synthetic guidance covers 2025-06..2025-12 only
    a.v1_ckpt = os.path.join(T.OUT, "earth10m_best.pt"); a.nwp = nwp; a.guide_dir = gdir
    a.quick = True; a.steps = 40; a.eval_every = 20; a.eval_n = 64; a.batch = 16; a.tag = "earth10mH"; a.warmup = 10
    train(a)
    a.steps = 60; train(a)
    ck = torch.load(os.path.join(T.OUT, "earth10mH_best.pt"), map_location="cpu")
    log("SELFTEST V2 OK:", ck["elements"], f"{ck['params']:,} params", {k: round(v, 3) for k, v in ck["val"].items()})


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--v1-ckpt", default=os.path.join(T.OUT, "earth10m_best.pt"))
    ap.add_argument("--nwp", default=os.environ.get("NWP_DATA", "/content/drive/MyDrive/PWM-WX/nwp"))
    ap.add_argument("--guide-dir", default=os.environ.get("EARTH_GUIDE", "/content/earth-guide"))
    ap.add_argument("--tag", default="earth10mH")
    ap.add_argument("--steps", type=int, default=40000)
    ap.add_argument("--batch", type=int, default=256)
    ap.add_argument("--lr", type=float, default=3e-4)
    ap.add_argument("--warmup", type=int, default=1000)
    ap.add_argument("--eval-every", type=int, default=2000)
    ap.add_argument("--eval-n", type=int, default=4096)
    a = ap.parse_args()
    selftest(a) if a.selftest else train(a)

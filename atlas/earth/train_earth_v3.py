"""Atlas-Earth-10M-A (atlas/PREREG_EARTH_V3.md): v2's guidance architecture with bias-adaptive weather guidance and
per-system dropout, plus Control C (the v2 recipe on v3's training window). Reuses train_earth_v2.py's training loop.

Bias-adaptive weather guidance (PREREG_EARTH_V3 §1): for each system s, station i, variable v in (T, Td, WS, SLP) and
issued step k, the trailing bias of the 00 UTC run of day d is the mean of F_s(d', k) - O(d' + k) over runs
d' = d-30 .. d-1 (pairs present; < 10 pairs -> 0). Only observations at or before 00 UTC of day d enter. Per system the
model reads F - b (T, Td, WS, SLP), the wind direction as sin and cos, and b (T, Td, SLP): 9 channels, plus a flag
per system: 30 channels. Per-system dropout 0.3 on top of the whole-guidance dropout 0.2.

  python train_earth_v3.py --selftest
  python train_earth_v3.py --variant v3      --v1-ckpt <runs>/earth10m_best.pt --extend /content/earth-data-v2 --tag earth10mA
  python train_earth_v3.py --variant control --v1-ckpt <runs>/earth10m_best.pt --extend /content/earth-data-v2 --tag earth10mC
"""
import argparse, json, os, sys

import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import train_earth as T                                    # noqa: E402
import train_earth_v2 as V                                 # noqa: E402

DEV = T.DEV
SEED = 901
SPLIT_V3 = {"h": ("2026-09-01", "2026-12-01", "2027-03-01"), "D": ("2026-09-01", "2026-12-01", "2027-03-01"),
            "M": ("2026-09", "2026-12", "2027-03")}
G_END_V3 = np.datetime64("2027-03-01", "D")
P_SYS = 0.3
WIN, MIN_PAIRS = 30, 10
BVARS = [("T", 0, 0), ("Td", 1, 1), ("WS", 2, 3), ("SLP", 4, 4)]   # (name, index in the NWP archive, in the element)
log = T.log


class GuideV3(V.Guide):
    """Weather: bias-adaptive channels (30). Ocean and USCRN: exactly v2's guidance."""
    per_system_drop = P_SYS
    nsys_ch = 9

    def __init__(self, el, name, nwp_dir, gdir):
        super().__init__(el, name, nwp_dir, gdir)
        if name != "weather":
            return
        D, S_, N = self.R.shape[0], len(self.steps), self.R.shape[2]
        mu, sd = el.mu.reshape(-1), el.sd.reshape(-1)
        t00 = np.array([T.idx_of(el.t0, "h", str(d) + "T00") for d in self.days])
        idx = (t00[:, None] + np.array(self.steps)[None]).reshape(-1)              # [D * S]
        ok_t = idx < el.Z.shape[1]
        Zc = el.Z.cpu() if isinstance(el.Z, torch.Tensor) else el.Z            # T.MemZ (on-disk path) indexes to torch
        B = np.zeros((D, S_, N, 3, len(BVARS)), np.float16)
        for j, (_, ia, ie) in enumerate(BVARS):
            O = np.full((N, D * S_), np.nan, np.float32)
            O[:, ok_t] = Zc[:, torch.as_tensor(idx[ok_t]), ie].float().numpy() * sd[ie] + mu[ie]
            O = O.reshape(N, D, S_).transpose(1, 2, 0)                             # [D, S, N]
            for k in range(3):
                e = self.R[:, :, :, k, ia].float().numpy() - O                    # [D, S, N]
                fin = np.isfinite(e)
                cs = np.concatenate([np.zeros((1,) + e.shape[1:], np.float64), np.cumsum(np.where(fin, e, 0), 0)])
                cn = np.concatenate([np.zeros((1,) + e.shape[1:], np.float64), np.cumsum(fin, 0)])
                d = np.arange(D)
                lo = np.maximum(d - WIN, 0); hi = d                                 # runs lo .. d-1
                s_ = cs[hi] - cs[lo]; n_ = cn[hi] - cn[lo]
                b = np.where(n_ >= MIN_PAIRS, s_ / np.maximum(n_, 1), 0.0)
                B[:, :, :, k, j] = b.astype(np.float16)
            del O
        self.B = torch.from_numpy(B)
        log(f"guidance weather (v3): trailing {WIN}-day bias, |b| mean T " +
            " ".join(f"{s} {float(np.abs(B[..., k, 0].astype(np.float32)).mean()):.2f}" for k, s in enumerate(("ifs", "gfs", "aifs"))))

    def get(self, sites, days):
        if self.name != "weather":
            return super().get(sites, days)
        s = sites.cpu().numpy(); d = days.cpu().numpy(); H = self.H
        r = np.moveaxis(self.R[d[:, None], :, s].float().numpy(), 2, -1)          # [B, k, 3, 5, S]
        b = np.moveaxis(self.B[d[:, None], :, s].float().numpy(), 2, -1)          # [B, k, 3, 4, S]
        mu, sd = self.mu, self.sd
        wd = np.radians(r[..., 3, :])
        comp = []
        for j, (nm, ia, ie) in enumerate(BVARS):                                  # F - b, standardised
            comp.append(((r[..., ia, :] - b[..., j, :]) - mu[ie]) / sd[ie])
        comp += [np.sin(wd), np.cos(wd)]
        for j in (0, 1, 3):                                                        # b for T, Td, SLP (scale only)
            comp.append(b[..., j, :] / sd[BVARS[j][2]])
        ch = [V.interp_hours(c, self.steps, H) for c in comp]                      # each [B, k, 3, H]
        g = np.stack(ch, -1)                                                       # [B, k, 3, H, 9]
        flag = (np.isfinite(g[..., 0]).mean(-1) >= 0.5).astype(np.float32)         # [B, k, 3]
        g = np.nan_to_num(g) * flag[..., None, None]
        g = np.concatenate([np.moveaxis(g, 2, 3).reshape(*g.shape[:2], H, 27),
                            np.repeat(flag[:, :, None, :], H, 2)], -1)             # [B, k, H, 30]
        return torch.from_numpy(g.astype(np.float32)).to(DEV)


_make_batch_v2 = V.make_batch


def make_batch_v3(el, G, sm, hide=0.0, drop=0.0, gen=None):
    b, gf = _make_batch_v2(el, G, sm, hide=hide, drop=drop, gen=gen)
    p = getattr(G, "per_system_drop", 0) if G is not None else 0
    if gf is not None and drop and p and G.name == "weather":                    # training only (drop > 0)
        keep = (torch.rand(gf.shape[0], 3, generator=gen) >= p).float().to(gf.device)   # [B, 3]
        m = torch.ones(gf.shape[0], gf.shape[-1], device=gf.device)
        for k in range(3):
            m[:, G.nsys_ch * k:G.nsys_ch * (k + 1)] = keep[:, k:k + 1]
            m[:, 3 * G.nsys_ch + k] = keep[:, k]
        gf = gf * m[:, None, None, :]
    return b, gf


def v3_split(el):
    """v2's split with every boundary clamped to the element's data (the slow indices end in 2025: they train on all
    their data and have no validation or test part in v3)."""
    st = el.cfg["step"]; T_ = el.Z.shape[1]
    a, b, c = (min(T.idx_of(el.t0, st, d), T_) for d in V.SPLIT_V2[st])
    el.split = {"train": (0, a), "val": (a, b), "test": (b, c)}


def configure(variant, split=SPLIT_V3, g_end=G_END_V3, seed=None):
    """Point train_earth_v2's training loop at the v3 setting (module globals are read at call time). `seed`: the
    pre-registered 901, or a replicate seed (PREREG_EARTH_V3 addendum 6)."""
    global SEED
    if seed is not None:
        SEED = seed
    V.SEED = SEED
    V.SPLIT_V2 = split
    V.G_END = g_end
    V.months.__defaults__ = (V.G_START, g_end)
    V.make_batch = make_batch_v3
    V.v2_split = v3_split
    if variant == "v3":
        V.GUIDED = {"weather": 30, "ocean": 3, "uscrn": 4}
        V.Guide = GuideV3
    else:                                                                         # Control C: v2 recipe
        V.GUIDED = {"weather": 21, "ocean": 3, "uscrn": 4}
        V.Guide = _GuideV2


_GuideV2 = V.Guide


def with_extend(d2):
    """Training/validation reach 2026-11-30: append release earth-data-v2 to every element (v1 scalers kept)."""
    import score_earth as S
    orig = T.load_elements

    def load(only=None, quick=False):
        E = orig(only, quick)
        if d2:
            S.extend(E, d2)
        return E
    T.load_elements = load


def stamp(path, variant):
    if os.path.exists(path):
        ck = torch.load(path, map_location="cpu")
        ck.update(prereg="atlas/PREREG_EARTH_V3.md", variant=variant, seed=SEED, split=V.SPLIT_V2,
                  model="Atlas-Earth-10M-A" if variant == "v3" else "Control C (v2 recipe, v3 window)")
        torch.save(ck, path)


def train(a):
    configure(a.variant, seed=a.seed)
    with_extend(a.extend)
    log(f"PREREG_EARTH_V3 variant {a.variant}: weather guidance {V.GUIDED['weather']} channels, "
        f"per-system dropout {P_SYS if a.variant == 'v3' else 0}, seed {SEED}, split {V.SPLIT_V2['h']}")
    V.train(a)
    for f in (f"{a.tag}_best.pt", f"{a.tag}_last.pt"):
        stamp(os.path.join(T.OUT, f), a.variant)


def selftest(a):
    """Synthetic data only: v2's selftest data, then a short v3 run, the trailing-bias arithmetic, and Control C."""
    sa = argparse.Namespace(selftest=True, only=None, quick=True, tag="earth10m", steps=60, batch=16, lr=1e-3, heads=8,
                            enc_depth=4, dyn_depth=4, budget=400_000, eval_every=30, eval_n=64)
    T.selftest(sa)
    tmp = T.EARTH; gdir = os.path.join(tmp, "guide"); nwp = os.path.join(tmp, "nwp"); os.makedirs(gdir); os.makedirs(nwp)
    rng = np.random.default_rng(3)
    st = json.load(open(os.path.join(tmp, "stations.json")))
    g0 = np.datetime64("2025-06-01", "D"); g1 = np.datetime64("2026-01-01", "D")
    for m in list(V.months(g0, g1)):
        days = np.arange(m.astype("datetime64[D]"), (m + 1).astype("datetime64[D]"))
        runs = np.array([f"{d}T00" for d in days])
        for sysn in ("ifs", "gfs", "aifs"):
            os.makedirs(os.path.join(nwp, sysn), exist_ok=True)
            steps = np.arange(0, 25, 3) if sysn != "aifs" else np.arange(0, 25, 6)
            v = rng.normal(15, 5, (len(runs), len(steps), len(st), 6)).astype(np.float16)
            np.savez_compressed(os.path.join(nwp, sysn, f"{sysn}_{str(m).replace('-', '')}.npz"), values=v, runs=runs, steps=steps)
        for kind, f, steps, nv in (("gfswave", "ocean.npz", np.arange(0, 73, 3), 2), ("gfsrad", "uscrn.npz", np.arange(3, 73, 3), 1),
                                   ("gfssoil", "uscrn.npz", np.arange(24, 241, 24), 2)):
            ids = np.load(os.path.join(tmp, f))["ids"]
            np.savez_compressed(os.path.join(gdir, f"{kind}_{m}.npz"), ids=ids, runs=runs, steps=steps,
                                values=rng.normal(2, 1, (len(days), len(steps), len(ids), nv)).astype(np.float32))
    V.G_START = g0
    split = {"h": ("2025-10-01", "2026-01-01", "2026-03-01"), "D": ("2025-10-01", "2026-01-01", "2026-03-01"),
             "M": ("2025-10", "2026-01", "2026-03")}
    a.v1_ckpt = os.path.join(T.OUT, "earth10m_best.pt"); a.nwp = nwp; a.guide_dir = gdir; a.extend = None
    a.quick = True; a.steps = 40; a.eval_every = 20; a.eval_n = 64; a.batch = 16; a.warmup = 10
    # trailing-bias arithmetic on one station / system / step against a direct computation
    configure("v3", split, g1)
    E = T.load_elements(None, True); el = E["weather"]
    G = GuideV3(el, "weather", nwp, gdir)
    i, k, si, d = 3, 2, 4, 100
    mu, sd = el.mu.reshape(-1), el.sd.reshape(-1)
    errs = []
    for dd in range(d - WIN, d):
        t = T.idx_of(el.t0, "h", str(G.days[dd]) + "T00") + G.steps[si]
        o = float(el.Z[i, t, 0]) * sd[0] + mu[0]
        f_ = float(G.R[dd, si, i, k, 0])
        if np.isfinite(o) and np.isfinite(f_):
            errs.append(f_ - o)
    want = np.mean(errs) if len(errs) >= MIN_PAIRS else 0.0
    got = float(G.B[d, si, i, k, 0])
    log(f"trailing bias check: direct {want:.4f} vs GuideV3 {got:.4f}")
    assert abs(want - got) < 0.02 * max(1.0, abs(want)), (want, got)
    gf = G.get(torch.as_tensor([[i, 0]]), torch.as_tensor([d]))
    assert gf.shape[-1] == 30 and torch.isfinite(gf).all(), gf.shape
    a.variant, a.tag = "v3", "earth10mA"; configure("v3", split, g1); V.train(a); stamp(os.path.join(T.OUT, "earth10mA_best.pt"), "v3")
    a.steps = 60; V.train(a); stamp(os.path.join(T.OUT, "earth10mA_best.pt"), "v3")    # resume
    a.variant, a.tag, a.steps = "control", "earth10mC", 40; configure("control", split, g1); V.train(a)
    stamp(os.path.join(T.OUT, "earth10mC_best.pt"), "control")
    for tag in ("earth10mA", "earth10mC"):
        ck = torch.load(os.path.join(T.OUT, f"{tag}_best.pt"), map_location="cpu")
        log(f"{tag}: {ck.get('model')} guide {ck['guide']['weather']} ch, {ck['params']:,} params, prereg {ck.get('prereg')}")
    log("SELFTEST V3 OK")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--variant", choices=["v3", "control"], default="v3")
    ap.add_argument("--v1-ckpt", default=os.path.join(T.OUT, "earth10m_best.pt"))
    ap.add_argument("--nwp", default=os.environ.get("NWP_DATA", "/content/drive/MyDrive/PWM-WX/nwp"))
    ap.add_argument("--guide-dir", default=os.environ.get("EARTH_GUIDE", "/content/earth-guide"))
    ap.add_argument("--extend", default=os.environ.get("EARTH_V2", "/content/earth-data-v2"))
    ap.add_argument("--tag", default="earth10mA")
    ap.add_argument("--steps", type=int, default=40000)
    ap.add_argument("--batch", type=int, default=256)
    ap.add_argument("--lr", type=float, default=3e-4)
    ap.add_argument("--warmup", type=int, default=1000)
    ap.add_argument("--eval-every", type=int, default=2000)
    ap.add_argument("--eval-n", type=int, default=4096)
    ap.add_argument("--seed", type=int, default=SEED, help="901 (pre-registered); 902, 903 = replicates (addendum 6)")
    a = ap.parse_args()
    selftest(a) if a.selftest else train(a)

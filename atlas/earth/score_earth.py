"""Atlas-Earth-10M: the single scoring run on the test period (atlas/PREREG_EARTH.md §4-§6). Written before the scoring
run; run once, after training, on the checkpoint chosen on validation (earth10m_best.pt).

Forecasts start every day of 2025 (slow indices: every month of 2018-2025) from the observations up to the start;
Atlas-Earth-10M's median is scored against every opponent of §4 that was obtained, raw and bias-corrected (30-day
trailing mean error per site x lead), plus persistence and climatology. Families: element x variable x region x lead
band; Holm within each family over its opponents; WIN / TIE / LOSS as §5. Every family is written out.

Start alignment: the last Atlas input is the hour (day, month) of the opponents' run time (00 UTC), so lead 1 is the
first hour after it, as for a run issued at 00 UTC.

  python score_earth.py --ckpt $ATLAS_OUT/earth10m_best.pt --opp /content/earth-opponents-v1 \\
         --nwp /content/drive/MyDrive/PWM-WX/nwp --out $ATLAS_OUT/score_2025
"""
import argparse, glob, json, math, os, sys, time

import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import train_earth as T                                      # noqa: E402

TIDES_H = {"M2": 12.4206012, "S2": 12.0, "N2": 12.65834751, "K2": 11.96723606, "K1": 23.93447213, "O1": 25.81933871,
           "P1": 24.06588766, "Q1": 26.868350, "M4": 6.210300601, "MS4": 6.103339, "M6": 4.140200401,
           "Sa": 8766.15265, "Ssa": 4383.076325}
BANDS = {"h": [("day 1", 1, 24), ("days 2-3", 25, 72)], "D": [("days 1-3", 1, 3), ("days 4-10", 4, 10)],
         "M": [("months 1-3", 1, 3), ("months 4-6", 4, 6)]}
NWP_VARS = ["T", "Td", "WS", "WD", "SLP", "P"]
WX_TO_NWP = [0, 1, 3, 2, 4]                                  # Atlas weather order T, Td, WD, WS, SLP
CIRC = {("weather", 2)}                                      # wind direction: angular error


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


# ------------------------------------------------------------------------------------------------ Atlas forecasts
@torch.no_grad()
def atlas_forecast(view, el, starts, sites, bs=512, guide=None):
    """starts: indices of the first target step; sites: centre sites (indices). -> median forecasts in raw units
    [n, S, H, C] and truth [n, S, H, C]. guide: an Atlas-Earth-10M-H Guide (v2), read for the 00 UTC run at the last
    input hour."""
    L, H, C = el.cfg["L"], el.cfg["H"], el.cfg["C"]
    N = len(sites); S = len(starts)
    F = np.full((N, S, H, C), np.nan, np.float32); Y = np.full((N, S, H, C), np.nan, np.float32)
    view.eval()
    sites = torch.as_tensor(np.asarray(sites), dtype=torch.long)
    for j, s in enumerate(starts):
        for i in range(0, N, bs):
            ss = sites[i:i + bs]; t0 = torch.full((len(ss),), s - L, dtype=torch.long)
            b = el.batch(ss, t0)
            gf = None
            if guide is not None:
                day = guide.day_index(str(np.datetime64(el.t0, "h") + np.timedelta64(int(s) - 1, "h"))[:10])
                gf = guide.get(el.nb[ss.to(el.nb.device)].cpu(), torch.full((len(ss),), day, dtype=torch.long))
            q, _, _ = view(b["yc"], b["mc"], b["uc"], b["uf"], b["geo"], None, b["static"], gf=gf)
            F[i:i + bs, j] = q[:, 0, :, :, 1].float().cpu().numpy()
            y = b["y"][:, 0].cpu().numpy(); y[b["my"][:, 0].cpu().numpy() == 0] = np.nan
            Y[i:i + bs, j] = y
        if j % 50 == 0:
            log(f"  {el.name}: start {j + 1}/{S} (sites {int(sites[0])}-{int(sites[-1])})")
    return raw(el, F, sites.numpy()), raw(el, Y, sites.numpy())


def raw(el, Z, sites=None):
    """Standardised values with sites first and variables last ([n, ..., C]) -> raw units (per-site scalers taken for
    `sites` when given)."""
    pick = lambda m: m if (m.shape[0] == 1 or sites is None) else m[np.asarray(sites)]
    shp = lambda m: m.reshape(m.shape[0], *([1] * (Z.ndim - 2)), m.shape[-1])
    X = Z * shp(pick(el.sd)) + shp(pick(el.mu))
    return np.expm1(X) if el.cfg["norm"] == "site_log" else X


def zrows(el, sites, a, b):
    """Standardised values of `sites` over steps [a, b) as float32 numpy [n, b - a, C] (works for the on-disk weather)."""
    a = max(0, a)
    if isinstance(el.Z, T.MemZ):
        return np.stack([np.asarray(el.Z.mm[int(i), a:b], np.float32) for i in sites])
    return el.Z[torch.as_tensor(np.asarray(sites), dtype=torch.long)][:, a:b].float().cpu().numpy()


def last_obs(el, starts, sites, back=48):
    """Persistence: the last observed value at or before the last input step, per site and variable (raw units)."""
    lo = int(starts[0]) - back; blk = zrows(el, sites, lo, int(starts[-1]))           # [n, len, C]
    out = np.full((len(sites), len(starts), el.cfg["C"]), np.nan, np.float32)
    for j, s in enumerate(starts):
        w = blk[:, max(0, s - back - max(lo, 0)):s - max(lo, 0)]
        ok = np.isfinite(w)
        idx = np.where(ok.any(1), w.shape[1] - 1 - np.argmax(ok[:, ::-1], 1), -1)
        v = np.take_along_axis(w, np.maximum(idx, 0)[:, None, :], 1)[:, 0]
        out[:, j] = np.where(idx >= 0, v, np.nan)
    return raw(el, out, sites)


def climatology(el, starts, sites):
    """Training-years mean by site x month (x hour of day for hourly elements), in raw units, at every target step."""
    st = el.cfg["step"]; a = el.split["train"][1]; N, C, H = len(sites), el.cfg["C"], el.cfg["H"]
    t0 = np.datetime64(el.t0[:7] if st == "M" else el.t0, {"h": "h", "D": "D", "M": "M"}[st])
    def keys(idx):
        t = t0 + np.asarray(idx)
        if st == "M":
            return (t.astype(int) % 12), np.zeros(len(idx), int)
        days = t.astype("datetime64[D]")
        mon = days.astype("datetime64[M]").astype(int) % 12
        hod = (t - days).astype("timedelta64[h]").astype(int) if st == "h" else np.zeros(len(idx), int)
        return mon, hod
    nh = 24 if st == "h" else 1
    acc = np.zeros((N, 12, nh, C)); cnt = np.zeros((N, 12, nh, C))
    step = 24 * 365 if st == "h" else 10 ** 6
    for c0 in range(0, a, step):
        idx = np.arange(c0, min(a, c0 + step))
        X = raw(el, zrows(el, sites, idx[0], idx[-1] + 1), sites)                  # [n, len, C]
        mon, hod = keys(idx)
        ok = np.isfinite(X)
        for m in range(12):
            for h in range(nh):
                sel = (mon == m) & (hod == h)
                if sel.any():
                    acc[:, m, h] += np.where(ok[:, sel], X[:, sel], 0).sum(1); cnt[:, m, h] += ok[:, sel].sum(1)
    clim = np.where(cnt > 0, acc / np.maximum(cnt, 1), np.nan)
    out = np.full((N, len(starts), H, C), np.nan, np.float32)
    for j, s in enumerate(starts):
        mon, hod = keys(np.arange(s, s + H))
        out[:, j] = clim[:, mon, hod]
    return out


# ------------------------------------------------------------------------------------------------ opponents
def bias_corrected(fc, y, lead_steps_per_start, days=30):
    """fc, y [N, S, H, C] over consecutive daily (monthly) starts. Minus the mean error of the previous `days` starts
    whose targets were all observed before this start."""
    e = fc - y; ok = np.isfinite(e)
    cs = np.concatenate([np.zeros_like(e[:, :1]), np.cumsum(np.where(ok, e, 0), 1)], 1)
    cn = np.concatenate([np.zeros(ok[:, :1].shape, np.int32), np.cumsum(ok, 1, dtype=np.int32)], 1)
    out = np.full_like(fc, np.nan); S = fc.shape[1]; i = np.arange(S)
    for l in range(fc.shape[2]):
        back = int(math.ceil((l + 1) / lead_steps_per_start))
        hi = np.clip(i - back + 1, 0, S); lo = np.minimum(np.clip(i - days, 0, S), hi)
        m = np.where(cn[:, hi, l] - cn[:, lo, l] > 0, (cs[:, hi, l] - cs[:, lo, l]) / np.maximum(cn[:, hi, l] - cn[:, lo, l], 1), np.nan)
        out[:, :, l] = fc[:, :, l] - m
    return out


def runs_series(files, ids_el, starts_time, H, var_idx, step_hours=1):
    """Run/lead archives (opp npz: values [runs, steps, sites, V], runs ISO, steps hours) -> [N, S, H, len(var_idx)]
    at leads 1..H (NaN where the archive has no such lead)."""
    out = np.full((len(ids_el), len(starts_time), H, len(var_idx)), np.nan, np.float32)
    pos = {str(i): k for k, i in enumerate(ids_el)}
    tpos = {str(t)[:13]: j for j, t in enumerate(starts_time)}
    for f in sorted(files):
        d = np.load(f)
        sid = [pos.get(str(i), -1) for i in d["ids"]]; keep = [k for k, v in enumerate(sid) if v >= 0]
        rows = np.array([sid[k] for k in keep])
        for ri, r in enumerate(d["runs"]):
            j = tpos.get(str(r)[:13])
            if j is None:
                continue
            for si, st in enumerate(d["steps"]):
                l = int(st) // step_hours - 1
                if 0 <= l < H:
                    out[rows, j, l] = d["values"][ri, si][keep][:, var_idx]
    return out


def series_at(f, ids_el, valid_idx_fn, starts, H, var_idx, H0="2025-01-01T00"):
    """Continuous hourly 2025 archive (values [sites, 8760, V]) -> [N, S, H, V] at the target hours."""
    d = np.load(f); pos = {str(i): k for k, i in enumerate(d["ids"])}
    rows = np.array([pos.get(str(i), -1) for i in ids_el]); have = np.where(rows >= 0)[0]
    Vh = d["values"][rows[have]][:, :, var_idx]                             # [n, 8760, V]
    out = np.full((len(ids_el), len(starts), H, len(var_idx)), np.nan, np.float32)
    for j, s in enumerate(starts):
        k = valid_idx_fn(s) + np.arange(H); ok = np.where((k >= 0) & (k < Vh.shape[1]))[0]
        if len(have) and len(ok):
            out[have[:, None], j, ok[None, :]] = Vh[:, k[ok]]
    return out


def harmonic_tide(el, starts):
    """Least-squares tide (TIDES_H constituents, mean) fitted per gauge on 2021-2023 (training years), plus persistence
    of the surge (the last residual before the start). -> (tide + surge persistence, tide alone) [N, S, H, 1]."""
    t0 = np.datetime64(el.t0, "h"); a = el.split["train"][1]
    f0 = int((np.datetime64("2021-01-01T00") - t0) / np.timedelta64(1, "h"))
    om = np.array([2 * np.pi / p for p in TIDES_H.values()])
    def design(idx):
        t = np.asarray(idx, float)[:, None]
        return np.concatenate([np.ones((len(idx), 1)), np.cos(om * t), np.sin(om * t)], 1)
    X = raw(el, el.Z.float().cpu().numpy())[:, :, 0]                      # [N, T]
    tr = np.arange(f0, a); A = design(tr)
    N, H = len(el.ids), el.cfg["H"]
    tide_s = np.full((N, len(starts), H, 1), np.nan, np.float32); both = tide_s.copy()
    for n in range(N):
        y = X[n, tr]; ok = np.isfinite(y)
        if ok.sum() < 24 * 120:
            continue
        coef, *_ = np.linalg.lstsq(A[ok], y[ok], rcond=None)
        for j, s in enumerate(starts):
            tt = design(np.arange(s - 48, s + H)) @ coef
            tide_s[n, j, :, 0] = tt[48:]
            hist = X[n, s - 48:s] - tt[:48]; okh = np.isfinite(hist)
            last = hist[okh][-1] if okh.any() else 0.0
            both[n, j, :, 0] = tt[48:] + last
    return both, tide_s


def damped_persistence(el, starts):
    """Anomaly (vs training monthly climatology) persisted with the training lag-1 autocorrelation, per series."""
    X = raw(el, el.Z.float().cpu().numpy())[:, :, 0]                      # [N, M]
    a = el.split["train"][1]; N, H = X.shape[0], el.cfg["H"]
    mon = np.arange(X.shape[1]) % 12                                       # t0 is a January
    clim = np.array([[np.nanmean(X[n, :a][mon[:a] == m]) for m in range(12)] for n in range(N)])
    A = X - clim[:, mon]
    rho = np.array([np.corrcoef(A[n, :a][1:][np.isfinite(A[n, :a][1:]) & np.isfinite(A[n, :a][:-1])],
                                A[n, :a][:-1][np.isfinite(A[n, :a][1:]) & np.isfinite(A[n, :a][:-1])])[0, 1]
                    if np.isfinite(A[n, :a]).sum() > 24 else 0.0 for n in range(N)])
    out = np.full((N, len(starts), H, 1), np.nan, np.float32)
    for j, s in enumerate(starts):
        last = A[:, s - 1]
        for l in range(H):
            out[:, j, l, 0] = clim[:, (s + l) % 12] + np.nan_to_num(last) * rho ** (l + 1)
    return out


# ------------------------------------------------------------------------------------------------ statistics
def dm_test(d):
    d = d[np.isfinite(d)]; n = len(d)
    if n < 10:
        return np.nan, np.nan
    m = d.mean(); e = d - m; L = int(n ** (1 / 3))
    v = (e @ e) / n + 2 * sum((1 - k / (L + 1)) * (e[k:] @ e[:-k]) / n for k in range(1, L + 1))
    t = m / math.sqrt(max(v, 1e-18) / n)
    return float(t), float(math.erfc(abs(t) / math.sqrt(2)))


def holm(ps):
    ps = np.asarray(ps, float); order = np.argsort(np.where(np.isfinite(ps), ps, 9)); m = len(ps); adj = np.full(m, np.nan)
    run = 0.0
    for r, i in enumerate(order):
        if np.isfinite(ps[i]):
            run = max(run, (m - r) * ps[i]); adj[i] = min(1.0, run)
    return adj


class Acc:
    """Additive statistics of one (family, opponent) pair, summed over site chunks: per-start sums of the loss
    difference (DM test), per-site sums (site-block bootstrap), and the two MAEs."""

    def __init__(self, S):
        self.ds = np.zeros(S); self.dc = np.zeros(S); self.ss, self.sc = [], []; self.la = self.lb = 0.0; self.n = 0

    def add(self, la, lb):
        both = np.isfinite(la) & np.isfinite(lb)
        if not both.any():
            return
        d = np.where(both, la - lb, 0.0)
        self.ds += d.sum((0, 2)); self.dc += both.sum((0, 2))
        self.ss.append(d.sum((1, 2))); self.sc.append(both.sum((1, 2)))
        self.la += float(np.where(both, la, 0).sum()); self.lb += float(np.where(both, lb, 0).sum()); self.n += int(both.sum())

    def result(self, B=10000, seed=0):
        if self.n == 0:
            return None
        daily = np.where(self.dc > 0, self.ds / np.maximum(self.dc, 1), np.nan)
        t, p = dm_test(daily)
        ss, sc = np.concatenate(self.ss), np.concatenate(self.sc); have = sc > 0
        if have.sum() >= 3:
            rng = np.random.default_rng(seed); n = int(have.sum())
            idx = rng.integers(0, n, (B, n)); s_, c_ = ss[have][idx].sum(1), sc[have][idx].sum(1)
            ci = [float(np.percentile(s_ / np.maximum(c_, 1), 2.5)), float(np.percentile(s_ / np.maximum(c_, 1), 97.5))]
        else:
            ci = [float("nan"), float("nan")]
        return dict(mean_diff=float(ss.sum() / sc.sum()), mae_atlas=self.la / self.n, mae_opp=self.lb / self.n,
                    n_pairs=self.n, sites=int(have.sum()), dm_t=t, p=p, ci95=ci)


def verdict(r, p_adj):
    if r is None or not np.isfinite(p_adj):
        return "n/a"
    ci_ok_w = (not np.isfinite(r["ci95"][1])) or r["ci95"][1] < 0
    ci_ok_l = (not np.isfinite(r["ci95"][0])) or r["ci95"][0] > 0
    if r["mean_diff"] < 0 and p_adj < 0.01 and ci_ok_w:
        return "WIN"
    if r["mean_diff"] > 0 and p_adj < 0.01 and ci_ok_l:
        return "LOSS"
    return "TIE"


def loss(F, Y, circ=False):
    e = np.abs(F - Y)
    return np.minimum(e, 360 - e) if circ else e


# ------------------------------------------------------------------------------------------------ main
def regions(name, el):
    ids = [str(i) for i in el.ids]; lat = np.nan_to_num(el.static[:, 0].cpu().numpy() * 90)
    lon = np.degrees(np.arctan2(el.static[:, 1].cpu().numpy(), el.static[:, 2].cpu().numpy()))
    if name == "weather":
        ind = np.array([i.startswith("IN") for i in ids])
    elif name == "air":
        ind = np.array(el.india_mask)
    elif name == "sealevel":
        ind = (lat >= 6) & (lat <= 24) & (lon >= 68) & (lon <= 93)
    elif name == "ocean":
        ind = (lat >= -15) & (lat <= 30) & (lon >= 30) & (lon <= 100)
    else:
        return {"USA" if name in ("rivers", "uscrn") else "global": np.ones(len(ids), bool)}
    lab = "Indian Ocean" if name == "ocean" else "India"
    out = {"rest of world": ~ind}
    if ind.sum() >= (1 if name in ("weather", "air") else 3):
        out = {lab: ind, **out}
    return out


def extend(E, d2):
    """Append the 2026 observations (release earth-data-v2, same frozen sites) to each element, standardised with the
    element's own (v1, training-years) scalers; sites are matched by id."""
    for name, el in E.items():
        if name == "slow":
            continue
        if name == "weather":
            z = np.load(os.path.join(d2, "wx_2026.npz")); pos = {str(i): k for k, i in enumerate(z["ids"])}
            x = z["values"][:, :, :5]
        else:
            files = sorted(glob.glob(os.path.join(d2, "air_in_*.npz"))) + sorted(glob.glob(os.path.join(d2, "air_[0-9]*.npz"))) \
                if name == "air" else [os.path.join(d2, f"{name}.npz")]
            parts = [np.load(f) for f in files if os.path.exists(f)]
            if not parts:
                log(f"{name}: no 2026 data"); continue
            pos, xs, off = {}, [], 0
            for p in parts:
                for k, i in enumerate(p["ids"]):
                    pos.setdefault(str(i), off + k)
                off += len(p["ids"]); xs.append(p["x"])
            x = np.concatenate(xs, 0)
        rows = np.array([pos.get(str(i), -1) for i in el.ids])
        v = np.full((len(el.ids),) + x.shape[1:], np.nan, np.float32)
        v[rows >= 0] = x[rows[rows >= 0]].astype(np.float32)
        if el.cfg["norm"] == "site_log":
            v = np.log1p(np.maximum(v, 0))
        z_ = torch.from_numpy(((v - el.mu) / el.sd).astype(np.float16))
        n0 = el.Z.shape[1]
        if isinstance(el.Z, T.MemZ):                       # on-disk path: append on disk, never load 2014-2025 into RAM
            old = el.Z.mm.filename; new = old[:-4] + "_ext.npy"
            mm = np.lib.format.open_memmap(new, mode="w+", dtype=np.float16, shape=(el.Z.shape[0], n0 + z_.shape[1], el.Z.shape[2]))
            for i in range(0, el.Z.shape[0], 256):
                mm[i:i + 256, :n0] = el.Z.mm[i:i + 256]
            mm[:, n0:] = z_.numpy(); mm.flush(); del mm
            el.Z = T.MemZ(np.load(new, mmap_mode="r"))
            try:
                os.remove(old)                              # the copy is complete; free the disk
            except OSError:
                pass
        else:
            el.Z = torch.cat([el.Z.cpu() if isinstance(el.Z, torch.Tensor) else el.Z.float().half(), z_], 1)
        st = el.cfg["step"]; a_, b_, c_ = (T.idx_of(el.t0, st, d) for d in T.SPLIT[st])
        el.split["test"] = (b_, min(c_, el.Z.shape[1]))
        log(f"{name}: + {x.shape[1]} steps of 2026 ({int((rows >= 0).sum())}/{len(rows)} sites matched); "
            f"steps {n0} -> {el.Z.shape[1]}; test {el.split['test']}")


def main(a):
    for k, v in dict(year="2025", test_end="2026-12-01", extend=None, v1_opp=None, wx_s2=None).items():
        if not hasattr(a, k):
            setattr(a, k, v)
    year = str(a.year)
    if year != "2025":                                       # v2 (PREREG_EARTH_V2): test year 2026, v1 scalers kept
        T.SPLIT = {"h": ("2024-01-01", f"{year}-01-01", a.test_end), "D": ("2024-01-01", f"{year}-01-01", a.test_end),
                   "M": ("2015-01", "2018-01", f"{year}-01")}
    ck = torch.load(a.ckpt, map_location=T.DEV)
    names = ck["elements"]
    log("checkpoint", a.ckpt, "step", ck["step"], "validation", {k: round(v, 4) for k, v in ck["val"].items()})
    E = T.load_elements()
    E = {n: E[n] for n in names if n in E}
    if a.extend:
        extend(E, a.extend)
    guides = {}
    if ck.get("guide"):                                      # Atlas-Earth-10M-H
        import train_earth_v2 as V
        views = V.make_views_v2(ck["d"], ck["heads"], ck["enc_depth"], ck["dyn_depth"], names)
        guides = {n: V.Guide(E[n], n, a.nwp, a.opp) for n in names if n in V.GUIDED}
    else:
        views = T.make_views(ck["d"], ck["heads"], ck["enc_depth"], ck["dyn_depth"], names)
    T.set_bounds(views, E)
    views.load_state_dict(ck["sd"]); views = views.to(T.DEV)
    v1views = None
    if a.v1_opp:                                             # the lab's v1 model as an opponent (PREREG_EARTH_V2 §4)
        c1 = torch.load(a.v1_opp, map_location=T.DEV)
        v1views = T.make_views(c1["d"], c1["heads"], c1["enc_depth"], c1["dyn_depth"], c1["elements"])
        T.set_bounds(v1views, E); v1views.load_state_dict(c1["sd"]); v1views = v1views.to(T.DEV)
    for el in E.values():
        el.to(T.DEV)
    if "air" in E:                                           # Indian monitors are the air_in_* files
        india = set()
        for f in glob.glob(os.path.join(T.EARTH, "air_in_*.npz")):
            india |= set(map(str, np.load(f)["ids"]))
        E["air"].india_mask = [str(i) in india for i in E["air"].ids]
    os.makedirs(a.out, exist_ok=True)
    store, not_tested = {}, []
    for name, el in E.items():
        st = el.cfg["step"]; H = el.cfg["H"]; C = el.cfg["C"]; N = len(el.ids)
        if name == "slow" and year != "2025":
            not_tested.append("slow: not tested in v2 (PREREG_EARTH_V2 §2: 11 months too short for monthly indices)"); continue
        b0, b1 = el.split["test"]
        if st == "h":                                        # last input at 00 UTC of each day: first target 01 UTC
            day0 = b0 + (24 - (b0 % 24)) % 24
            starts = np.arange(day0 + 1, b1 - H + 1, 24)
        else:
            starts = np.arange(b0, b1 - H + 1)
        if not len(starts):
            not_tested.append(f"{name}: no complete test window"); continue
        unit = {"h": "h", "D": "D", "M": "M"}[st]
        t0 = np.datetime64(el.t0[:7] if st == "M" else el.t0, unit)
        last_input_time = t0 + (starts - 1)
        S = len(starts); per_start = {"h": 24, "D": 1, "M": 1}[st]
        regs = regions(name, el) if name != "slow" else {str(i): np.array([k == j for k in range(N)]) for j, i in enumerate(el.ids)}
        chunk = N if N * S * H * C <= a.cells else max(1, int(a.cells // (S * H * C)))
        log(f"{name}: {N} sites x {S} starts, site chunks of {chunk}")
        comp = {}
        if name == "weather" and a.nwp:
            st_ids = [s["id"] for s in json.load(open(os.path.join(T.WX, "stations.json")))]
            for sysn in ("ifs", "gfs", "aifs"):
                fs = sorted(glob.glob(os.path.join(a.nwp, sysn, f"{sysn}_{year}*.npz")) +
                            glob.glob(os.path.join(a.opp, f"{sysn}_{year}*.npz")))
                if fs:
                    comp[sysn] = nwp_load(fs, st_ids, el, last_input_time, H)
                else:
                    not_tested.append(f"weather: {sysn} archive not found")
        for part, c0 in enumerate(range(0, N, chunk)):
            sites = np.arange(c0, min(N, c0 + chunk)); ids_c = [el.ids[i] for i in sites]
            F, Y = atlas_forecast(views[name], el, starts, sites, guide=guides.get(name))
            np.savez_compressed(os.path.join(a.out, f"atlas_{name}_{part}.npz"), F=F.astype(np.float32), ids=np.array(ids_c),
                                starts=np.array([str(t) for t in last_input_time]))
            P = np.repeat(last_obs(el, starts, sites)[:, :, None], H, 2)
            opp = {"persistence": P, "climatology": climatology(el, starts, sites)}
            fc_opp = {k: nwp_expand(v, sites, S, H) for k, v in comp.items()}
            if v1views is not None and name in v1views:
                fc_opp["Atlas-Earth-10M v1"] = atlas_forecast(v1views[name], el, starts, sites)[0]
            if name == "ocean":
                fs = sorted(glob.glob(os.path.join(a.opp, f"gfswave_{year}-*.npz")))
                if fs:
                    g = runs_series(fs, ids_c, last_input_time, H, [0, 1])
                    fc_opp["GFS-Wave"] = np.concatenate([g, np.full(g.shape[:3] + (1,), np.nan, np.float32)], 3)
                elif part == 0:
                    not_tested.append("ocean: GFS-Wave not obtained")
                f = os.path.join(a.opp, f"wam_{year}.npz")
                if os.path.exists(f):
                    fc_opp["ECMWF WAM (day 1)"] = day1_only(series_at(f, ids_c, lambda s: s - h_year(el, year), starts, H, [0, 1, 2]))
                elif part == 0:
                    not_tested.append("ocean: ECMWF WAM not obtained")
            if name == "air":
                f = os.path.join(a.opp, f"cams_{year}.npz")
                if os.path.exists(f):
                    fc_opp["CAMS (day 1)"] = day1_only(series_at(f, ids_c, lambda s: s - h_year(el, year), starts, H, [0, 1, 2]))
                elif part == 0:
                    not_tested.append("air: CAMS not obtained")
            if name == "sealevel":                           # one chunk (small element)
                both, tide = harmonic_tide(el, starts)
                fc_opp["tide + surge persistence"] = both[sites]; fc_opp["tide"] = tide[sites]
            if name == "uscrn":
                fs = sorted(glob.glob(os.path.join(a.opp, f"gfssoil_{year}-*.npz")))
                if fs:
                    g = runs_series(fs, ids_c, last_input_time, H, [0, 0, 1])     # layer value vs SM5, SM10, ST5
                    fc = np.full(F.shape, np.nan, np.float32); fc[..., 1:4] = g
                    fc_opp["GFS soil"] = fc
                elif part == 0:
                    not_tested.append("soil: GFS soil not obtained")
                fs = sorted(glob.glob(os.path.join(a.opp, f"gfsrad_{year}-*.npz")))
                if fs:
                    sunlight(el, F, Y, P, fs, last_input_time, H, per_start, sites, store)
                elif part == 0:
                    not_tested.append("sunlight: GFS DSWRF not obtained")
            if name == "slow":
                opp["damped persistence"] = damped_persistence(el, starts)[sites]
            for k, v in fc_opp.items():
                opp[k] = v; opp[k + " bc"] = bias_corrected(v, Y, per_start)
            families(name, el, F, Y, opp, H, st, sites, regs, store)
            del F, Y, P, opp, fc_opp
        if name == "weather" and year != "2025":
            not_tested += ["weather: Atlas-WX Stage 2 2026 forecasts not made before this scoring run" if not a.wx_s2 else "",
                           "weather: FGN2, FourCastNet v2, Aurora 1.0 (2026 forecasts not obtained)"]
            not_tested = [x for x in not_tested if x]
        if name == "sealevel":
            not_tested.append("sea level: STOFS not fetched in v1")
        if name == "rivers":
            not_tested += ["rivers: National Water Model not fetched in v1", "rivers: GloFAS (only a reanalysis archive reachable)"]
        if name == "slow":
            not_tested.append("slow: IRI ENSO plume archive not found")
    results = finish_all(store)
    json.dump(dict(results=results, not_tested=not_tested, checkpoint=a.ckpt, step=ck["step"], year=year,
                   v1_opponent=a.v1_opp), open(os.path.join(a.out, "results.json"), "w"), indent=1)
    write_md(results, not_tested, os.path.join(a.out, "RESULTS.md"),
             "Atlas-Earth-10M" if not guides else "Atlas-Earth-10M-H", year, ck.get("prereg", "atlas/PREREG_EARTH.md"))
    log("wrote", os.path.join(a.out, "RESULTS.md"))


def h2025(el):
    return h_year(el, "2025")


def h_year(el, year):
    return int((np.datetime64(f"{year}-01-01T00") - np.datetime64(el.t0, "h")) / np.timedelta64(1, "h"))


def day1_only(X):
    X = X.copy(); X[:, :, 24:] = np.nan
    return X


def nwp_load(files, st_ids, el, last_input_time, H):
    """Atlas-WX run archives (values [runs, steps, stations, 6]: T, Td, WS, WD, SLP, P) -> compact {lead: [S, N, 5]}
    in Atlas order for the leads 1..H that the archive has (all stations; expanded per site chunk)."""
    pos = {s: k for k, s in enumerate(st_ids)}; rows = np.array([pos[str(i)] for i in el.ids])
    tpos = {str(t)[:13]: j for j, t in enumerate(last_input_time)}
    out = {}
    for f in files:
        d = np.load(f); vals = d["values"]
        for si, s in enumerate(d["steps"]):
            if not 1 <= int(s) <= H:
                continue
            arr = out.setdefault(int(s), np.full((len(last_input_time), len(el.ids), 5), np.nan, np.float32))
            for ri, r in enumerate(d["runs"]):
                j = tpos.get(str(r)[:13])
                if j is not None:
                    arr[j] = vals[ri, si][rows][:, WX_TO_NWP]
        del vals
    return out


def nwp_expand(comp, sites, S, H):
    out = np.full((len(sites), S, H, 5), np.nan, np.float32)
    for lead, arr in comp.items():
        out[:, :, lead - 1] = arr[:, sites].transpose(1, 0, 2)
    return out


def sunlight(el, F, Y, P, files, last_input_time, H, per_start, sites, store):
    """GFS DSWRF 3-hour means vs Atlas (and persistence) 3-hour means of hourly SOLARAD, leads 3..72."""
    g = runs_series(files, [el.ids[i] for i in sites], last_input_time, H, [0])[..., 0]   # 3-h mean ending at the lead
    k = np.arange(2, H, 3)
    m3 = lambda X: np.stack([np.nanmean(X[:, :, l - 2:l + 1, 0], 2) for l in k], 2)[..., None]
    Fa, Ya, Pa = m3(F), m3(Y), m3(P)
    G = g[:, :, k][..., None]
    opp = {"GFS DSWRF": G, "GFS DSWRF bc": bias_corrected(G, Ya, per_start / 3), "persistence": Pa}
    for band, lo, hi in [("day 1", 1, 24), ("days 2-3", 25, 72)]:
        sel = [i for i, l in enumerate(k + 1) if lo <= l <= hi]
        for o, v in opp.items():
            key = ("sunlight (3-h mean)", "SOLARAD", "USA", band, o)
            store.setdefault(key, Acc(F.shape[1])).add(loss(Fa[:, :, sel, 0], Ya[:, :, sel, 0]), loss(v[:, :, sel, 0], Ya[:, :, sel, 0]))


VARS = {"weather": ["T", "Td", "WD", "WS", "SLP"], "air": ["PM2.5", "NO2", "O3"], "ocean": ["WVHT", "DPD", "WTMP"],
        "sealevel": ["level"], "uscrn": ["SOLARAD", "SM5", "SM10", "ST5", "ST10", "T", "P"], "rivers": ["Q"], "slow": ["value"]}


def families(name, el, F, Y, opp, H, st, sites, regs, store):
    for c, v in enumerate(VARS[name]):
        if name == "uscrn" and v in ("T", "P"):
            continue                                         # forcing variables, not E6/E7 targets
        for rg, msk_all in regs.items():
            msk = msk_all[sites]
            if not msk.any():
                continue
            for band, lo, hi in BANDS[st]:
                if lo > H:
                    continue
                sel = slice(lo - 1, min(hi, H))
                la = loss(F[msk, :, sel, c], Y[msk, :, sel, c], (name, c) in CIRC)
                for o, X in opp.items():
                    key = (name, v if name != "slow" else rg, rg if name != "slow" else "global", band, o)
                    store.setdefault(key, Acc(F.shape[1])).add(la, loss(X[msk, :, sel, c], Y[msk, :, sel, c], (name, c) in CIRC))


def finish_all(store):
    fams = {}
    for (e, v, r, b, o), acc in store.items():
        fams.setdefault((e, v, r, b), {})[o] = acc.result()
    out = []
    for (e, v, r, b), rows in fams.items():
        rows = {k: x for k, x in rows.items() if x is not None}
        adj = holm([x["p"] for x in rows.values()])
        for (o, x), pa in zip(rows.items(), adj):
            out.append(dict(element=e, variable=v, region=r, band=b, opponent=o, p_holm=float(pa),
                            verdict=verdict(x, pa) + (" (indicative)" if e == "slow" else ""), **x))
    return out


def write_md(results, not_tested, path, model="Atlas-Earth-10M", year="2025", prereg="atlas/PREREG_EARTH.md"):
    L = [f"# {model} — {year} test (single scoring run)", "",
         f"MAE of {model} (median) and of each opponent on the same site-hours; WIN / TIE / LOSS per "
         f"{prereg} §5 (Holm within each family). Every family is listed.", "",
         "| element | variable | region | lead | opponent | MAE Atlas | MAE opp. | diff | Holm p | 95% CI | verdict | pairs |",
         "|---|---|---|---|---|---:|---:|---:|---:|---|---|---:|"]
    for r in results:
        ci = "–" if not np.isfinite(r["ci95"][0]) else f"[{r['ci95'][0]:.3g}, {r['ci95'][1]:.3g}]"
        L.append(f"| {r['element']} | {r['variable']} | {r['region']} | {r['band']} | {r['opponent']} | {r['mae_atlas']:.4g} | "
                 f"{r['mae_opp']:.4g} | {r['mean_diff']:+.3g} | {r['p_holm']:.2g} | {ci} | **{r['verdict']}** | {r['n_pairs']} |")
    from collections import Counter
    c = Counter(r["verdict"].split()[0] for r in results)
    L += ["", f"Totals: WIN {c['WIN']}, TIE {c['TIE']}, LOSS {c['LOSS']}, n/a {c['n/a']} of {len(results)}.", "",
          "## Not tested", ""] + [f"- {x}" for x in not_tested]
    open(path, "w").write("\n".join(L) + "\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--ckpt", required=True); ap.add_argument("--opp", default="/content/earth-opponents-v1")
    ap.add_argument("--nwp", default="/content/drive/MyDrive/PWM-WX/nwp"); ap.add_argument("--out", required=True)
    ap.add_argument("--cells", type=float, default=6e7, help="site chunk size: sites x starts x leads x variables")
    ap.add_argument("--year", default="2025"); ap.add_argument("--test-end", default="2026-12-01")
    ap.add_argument("--extend", default=None, help="v2: directory of release earth-data-v2 (2026 observations)")
    ap.add_argument("--v1-opp", default=None, help="v2: the v1 checkpoint, scored as an opponent")
    ap.add_argument("--wx-s2", default=None, help="v2: Atlas-WX Stage 2 2026 forecasts (not implemented: listed as not tested)")
    main(ap.parse_args())

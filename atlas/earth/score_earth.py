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
def atlas_forecast(view, el, starts, bs=512):
    """starts: indices of the first target step. -> median forecasts in raw units [N, S, H, C] and truth [N, S, H, C]."""
    L, H, C = el.cfg["L"], el.cfg["H"], el.cfg["C"]
    N = len(el.ids); S = len(starts)
    F = np.full((N, S, H, C), np.nan, np.float32); Y = np.full((N, S, H, C), np.nan, np.float32)
    view.eval()
    sites = torch.arange(N)
    for j, s in enumerate(starts):
        for i in range(0, N, bs):
            ss = sites[i:i + bs]; t0 = torch.full((len(ss),), s - L, dtype=torch.long)
            b = el.batch(ss, t0)
            q, _, _ = view(b["yc"], b["mc"], b["uc"], b["uf"], b["geo"], None, b["static"])
            F[i:i + bs, j] = q[:, 0, :, :, 1].float().cpu().numpy()
            y = b["y"][:, 0].cpu().numpy(); y[b["my"][:, 0].cpu().numpy() == 0] = np.nan
            Y[i:i + bs, j] = y
        if j % 50 == 0:
            log(f"  {el.name}: start {j + 1}/{S}")
    return raw(el, F), raw(el, Y)


def raw(el, Z):
    """Standardised values with sites first and variables last ([N, ..., C]) -> raw units."""
    shp = lambda m: m.reshape(m.shape[0], *([1] * (Z.ndim - 2)), m.shape[-1])
    X = Z * shp(el.sd) + shp(el.mu)
    return np.expm1(X) if el.cfg["norm"] == "site_log" else X


def last_obs(el, starts, back=48):
    """Persistence: the last observed value at or before the last input step, per site and variable."""
    out = np.full((len(el.ids), len(starts), el.cfg["C"]), np.nan, np.float32)
    for j, s in enumerate(starts):
        w = el.Z[:, max(0, s - back):s].float().cpu().numpy()                # [N, back, C]
        ok = np.isfinite(w)
        idx = np.where(ok.any(1), w.shape[1] - 1 - np.argmax(ok[:, ::-1], 1), -1)
        v = np.take_along_axis(w, np.maximum(idx, 0)[:, None, :], 1)[:, 0]
        out[:, j] = np.where(idx >= 0, v, np.nan)
    return raw(el, out)


def climatology(el, starts):
    """Training-years mean by site x month (x hour of day for hourly elements), in raw units, at every target step."""
    st = el.cfg["step"]; a = el.split["train"][1]; N, C, H = len(el.ids), el.cfg["C"], el.cfg["H"]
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
    for c0 in range(0, a, 24 * 365):
        idx = np.arange(c0, min(a, c0 + 24 * 365))
        X = raw(el, el.Z[:, idx].float().cpu().numpy())                      # [N, len, C]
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


def compare(la, lb, B=10000, seed=0):
    """la, lb [N, S, Hb] losses (NaN = not scored); pairs on common cells."""
    both = np.isfinite(la) & np.isfinite(lb)
    if both.sum() == 0:
        return None
    d = np.where(both, la - lb, 0.0)
    daily = np.array([d[:, j].sum() / both[:, j].sum() if both[:, j].any() else np.nan for j in range(d.shape[1])])
    t, p = dm_test(daily)
    ss, sc = d.sum((1, 2)), both.sum((1, 2)); have = sc > 0
    if have.sum() >= 3:
        rng = np.random.default_rng(seed); n = int(have.sum())
        idx = rng.integers(0, n, (B, n)); s_, c_ = ss[have][idx].sum(1), sc[have][idx].sum(1)
        ci = [float(np.percentile(s_ / np.maximum(c_, 1), 2.5)), float(np.percentile(s_ / np.maximum(c_, 1), 97.5))]
    else:
        ci = [float("nan"), float("nan")]
    return dict(mean_diff=float(d.sum() / both.sum()), mae_atlas=float(np.where(both, la, 0).sum() / both.sum()),
                mae_opp=float(np.where(both, lb, 0).sum() / both.sum()), n_pairs=int(both.sum()), sites=int(have.sum()),
                dm_t=t, p=p, ci95=ci)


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


def main(a):
    ck = torch.load(a.ckpt, map_location=T.DEV)
    names = ck["elements"]
    log("checkpoint", a.ckpt, "step", ck["step"], "validation", {k: round(v, 4) for k, v in ck["val"].items()})
    E = T.load_elements()
    E = {n: E[n] for n in names if n in E}
    views = T.make_views(ck["d"], ck["heads"], ck["enc_depth"], ck["dyn_depth"], names)
    T.set_bounds(views, E)
    views.load_state_dict(ck["sd"]); views = views.to(T.DEV)
    for el in E.values():
        el.to(T.DEV)
    if "air" in E:                                           # Indian monitors are the air_in_* files
        india = set()
        for f in glob.glob(os.path.join(T.EARTH, "air_in_*.npz")):
            india |= set(map(str, np.load(f)["ids"]))
        E["air"].india_mask = [str(i) in india for i in E["air"].ids]
    os.makedirs(a.out, exist_ok=True)
    results, not_tested = [], []
    for name, el in E.items():
        st = el.cfg["step"]; H = el.cfg["H"]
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
        log(f"{name}: {len(el.ids)} sites x {len(starts)} starts")
        F, Y = atlas_forecast(views[name], el, starts)
        np.savez_compressed(os.path.join(a.out, f"atlas_{name}.npz"), F=F.astype(np.float16), ids=np.array(el.ids),
                            starts=np.array([str(t) for t in last_input_time]))
        P = np.repeat(last_obs(el, starts)[:, :, None], H, 2)
        opp = {"persistence": P, "climatology": climatology(el, starts)}
        per_start = {"h": 24, "D": 1, "M": 1}[st]
        fc_opp = {}
        if name == "weather" and a.nwp:
            for sysn in ("ifs", "gfs", "aifs"):
                fs = sorted(glob.glob(os.path.join(a.nwp, sysn, f"{sysn}_2025*.npz")))
                if not fs:
                    not_tested.append(f"weather: {sysn} archive not found"); continue
                st_ids = [s["id"] for s in json.load(open(os.path.join(T.WX, "stations.json")))]
                fc_opp[sysn] = nwp_weather(fs, st_ids, el, last_input_time, H)
        if name == "ocean":
            fs = sorted(glob.glob(os.path.join(a.opp, "gfswave_2025-*.npz")))
            if fs:
                g = runs_series(fs, el.ids, last_input_time, H, [0, 1])
                fc_opp["GFS-Wave"] = np.concatenate([g, np.full(g.shape[:3] + (1,), np.nan, np.float32)], 3)
            else:
                not_tested.append("ocean: GFS-Wave not obtained")
            f = os.path.join(a.opp, "wam_2025.npz")
            if os.path.exists(f):
                fc_opp["ECMWF WAM (day 1)"] = day1_only(series_at(f, el.ids, lambda s: s - h2025(el), starts, H, [0, 1, 2]))
            else:
                not_tested.append("ocean: ECMWF WAM not obtained")
        if name == "air":
            f = os.path.join(a.opp, "cams_2025.npz")
            if os.path.exists(f):
                fc_opp["CAMS (day 1)"] = day1_only(series_at(f, el.ids, lambda s: s - h2025(el), starts, H, [0, 1, 2]))
            else:
                not_tested.append("air: CAMS not obtained")
        if name == "sealevel":
            both, tide = harmonic_tide(el, starts)
            fc_opp["tide + surge persistence"] = both; fc_opp["tide"] = tide
            not_tested.append("sea level: STOFS not fetched in v1")
        if name == "uscrn":
            fs = sorted(glob.glob(os.path.join(a.opp, "gfssoil_2025-*.npz")))
            if fs:
                g = runs_series(fs, el.ids, last_input_time, H, [0, 0, 1])          # layer value vs SM5, SM10, ST5
                fc = np.full(F.shape, np.nan, np.float32); fc[..., 1:4] = g
                fc_opp["GFS soil"] = fc
            else:
                not_tested.append("soil: GFS soil not obtained")
        if name == "rivers":
            not_tested += ["rivers: National Water Model not fetched in v1", "rivers: GloFAS (only a reanalysis archive reachable)"]
        if name == "slow":
            opp["damped persistence"] = damped_persistence(el, starts)
            not_tested.append("slow: IRI ENSO plume archive not found")
        for k, v in fc_opp.items():
            opp[k] = v; opp[k + " bc"] = bias_corrected(v, Y, per_start)
        if name == "uscrn":                                  # sunlight against GFS: 3-hour means ending at each lead
            fs = sorted(glob.glob(os.path.join(a.opp, "gfsrad_2025-*.npz")))
            if fs:
                results += sunlight(el, F, Y, P, fs, last_input_time, H, per_start)
            else:
                not_tested.append("sunlight: GFS DSWRF not obtained")
        results += families(name, el, F, Y, opp, H, st)
    json.dump(dict(results=results, not_tested=not_tested, checkpoint=a.ckpt, step=ck["step"]),
              open(os.path.join(a.out, "results.json"), "w"), indent=1)
    write_md(results, not_tested, os.path.join(a.out, "RESULTS.md"))
    log("wrote", os.path.join(a.out, "RESULTS.md"))


def h2025(el):
    return int((np.datetime64("2025-01-01T00") - np.datetime64(el.t0, "h")) / np.timedelta64(1, "h"))


def day1_only(X):
    X = X.copy(); X[:, :, 24:] = np.nan
    return X


def nwp_weather(files, st_ids, el, last_input_time, H):
    """Atlas-WX run archives (values [runs, steps, stations, 6]: T, Td, WS, WD, SLP, P) -> [N, S, H, 5] in Atlas order."""
    pos = {s: k for k, s in enumerate(st_ids)}; rows = np.array([pos[str(i)] for i in el.ids])
    tpos = {str(t)[:13]: j for j, t in enumerate(last_input_time)}
    out = np.full((len(el.ids), len(last_input_time), H, 5), np.nan, np.float32)
    for f in files:
        d = np.load(f)
        for ri, r in enumerate(d["runs"]):
            j = tpos.get(str(r)[:13])
            if j is None:
                continue
            for si, s in enumerate(d["steps"]):
                if 1 <= int(s) <= H:
                    out[:, j, int(s) - 1] = d["values"][ri, si][rows][:, WX_TO_NWP]
    return out


def sunlight(el, F, Y, P, files, last_input_time, H, per_start):
    """GFS DSWRF 3-hour means vs Atlas (and persistence) 3-hour means of hourly SOLARAD, leads 3..72."""
    g = runs_series(files, el.ids, last_input_time, H, [0])[..., 0]            # value at lead l = 3-h mean ending at l
    k = np.arange(2, H, 3)
    m3 = lambda X: np.stack([np.nanmean(X[:, :, l - 2:l + 1, 0], 2) for l in k], 2)[..., None]
    Fa, Ya, Pa = m3(F), m3(Y), m3(P)
    G = g[:, :, k][..., None]
    opp = {"GFS DSWRF": G, "GFS DSWRF bc": bias_corrected(G, Ya, per_start / 3), "persistence": Pa}
    res = []
    for band, lo, hi in [("day 1", 1, 24), ("days 2-3", 25, 72)]:
        sel = [i for i, l in enumerate(k + 1) if lo <= l <= hi]
        rows = {o: compare(loss(Fa[:, :, sel, 0], Ya[:, :, sel, 0]), loss(v[:, :, sel, 0], Ya[:, :, sel, 0])) for o, v in opp.items()}
        res += finish("sunlight (3-h mean)", "SOLARAD", "USA", band, rows)
    return res


def families(name, el, F, Y, opp, H, st):
    vars_ = {"weather": ["T", "Td", "WD", "WS", "SLP"], "air": ["PM2.5", "NO2", "O3"], "ocean": ["WVHT", "DPD", "WTMP"],
             "sealevel": ["level"], "uscrn": ["SOLARAD", "SM5", "SM10", "ST5", "ST10", "T", "P"], "rivers": ["Q"],
             "slow": ["value"]}[name]
    out = []
    regs = regions(name, el) if name != "slow" else {str(i): np.array([k == j for k in range(len(el.ids))]) for j, i in enumerate(el.ids)}
    for c, v in enumerate(vars_):
        if name == "uscrn" and v in ("T", "P"):
            continue                                         # forcing variables, not E6/E7 targets
        for rg, msk in regs.items():
            for band, lo, hi in BANDS[st]:
                if lo > H:
                    continue
                sel = slice(lo - 1, min(hi, H))
                la = loss(F[msk, :, sel, c], Y[msk, :, sel, c], (name, c) in CIRC)
                rows = {o: compare(la, loss(X[msk, :, sel, c], Y[msk, :, sel, c], (name, c) in CIRC)) for o, X in opp.items()}
                out += finish(name, v if name != "slow" else rg, rg if name != "slow" else "global", band, rows)
    return out


def finish(element, var, region, band, rows):
    rows = {k: v for k, v in rows.items() if v is not None}
    adj = holm([r["p"] for r in rows.values()])
    out = []
    for (o, r), pa in zip(rows.items(), adj):
        out.append(dict(element=element, variable=var, region=region, band=band, opponent=o, p_holm=float(pa),
                        verdict=verdict(r, pa) + (" (indicative)" if element == "slow" else ""), **r))
    return out


def write_md(results, not_tested, path):
    L = ["# Atlas-Earth-10M — 2025 test (single scoring run)", "",
         "MAE of Atlas-Earth-10M (median) and of each opponent on the same site-hours; WIN / TIE / LOSS per "
         "atlas/PREREG_EARTH.md §5 (Holm within each family). Every family is listed.", "",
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
    main(ap.parse_args())

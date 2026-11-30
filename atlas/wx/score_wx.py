"""Atlas-WX: opponents, MOS baseline and the 2025 test (atlas/PREREG_WX.md sections 4-6 and the Stage 2 addendum).

Forecast starts: 00 and 12 UTC; registered leads 1-48 h hourly, 51-168 h three-hourly (stage2.LEADS). Variables scored:
T, Td, WS, SLP (MAE) and P6 (MAE; CRPS too, from the hybrid's three quantiles, the opponents' as point forecasts).

Opponents, each for every start of the scored period:
  raw          each frozen system (stage2.SYSTEMS), freshest run issued >= 6 h before the start, read at the station
  bc           the same minus its mean error at that station, variable and lead over the 30 days before the start
               (only starts whose valid hour is at or before the start)
  mos          per station x variable x lead, least squares on all frozen systems' forecasts plus the last observation,
               fitted on the 2024 starts (a missing system is replaced by the mean of the systems present); a station
               with fewer than 120 complete 2024 starts (60 days) falls back to bias-corrected IFS
  persistence  the observation at the same hour of the latest day at or before the start
  climatology  station x day-of-year x hour mean of 1995-2023 (+-7 days), from `clim`

  python score_wx.py clim     --obs PWM-WX/isd --out PWM-WX/score            # once (reads 1995-2023)
  python score_wx.py opponents --obs ... --nwp PWM-WX/nwp --out PWM-WX/score  # raw, bc, mos, persistence, climatology
  python score_wx.py score    --pred PWM-WX/stage2/pred --out PWM-WX/score    # families, WIN / TIE / LOSS
"""
import argparse, glob, json, math, os, sys

import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stage2 as S2                                         # noqa: E402

VARS = ["T", "Td", "WS", "SLP", "P6"]
VI = {"T": 0, "Td": 1, "WD": 2, "WS": 3, "SLP": 4, "P6": 5}  # channel in the Stage 2 arrays
BANDS = {"day1": (1, 24), "days2-3": (25, 72), "days4-7": (73, 168)}
EUROPE = set("AL AN AU BE BK BO BU CY DA EI EN FI FO FR GK GM GR HR HU IC IM IT JE LG LH LO LS LU MD MJ MK MN MT NL NO PL "
             "PO RI RO RS SI SM SP SW SZ UK UP VT".split())
EAST_ASIA = set("CH JA KS KN TW MG HK MC".split())


def region(station_id):
    """GHCNh station IDs start with the FIPS country code."""
    c = station_id[:2]
    if c == "IN":
        return "India"
    if c in EUROPE:
        return "Europe"
    if c in ("US", "CA", "MX"):
        return "North America"
    if c in EAST_ASIA:
        return "East Asia"
    return "Rest of world"


def starts_between(a, b):
    """Start hours (Stage 2 axis) at 00 and 12 UTC in [a, b)."""
    h0 = S2.hr(a); return np.arange(h0, S2.hr(b), 12)


def truth(Z, starts, leads=S2.LEADS):
    """Observations [N, starts, leads, 6] in own units (NaN missing)."""
    v = Z[:, (starts[:, None] + leads[None]).reshape(-1)].float().numpy().reshape(Z.shape[0], len(starts), len(leads), 6)
    return v * S2.SC_SD + S2.SC_MU


def raw_forecast(nwp, starts, i0, i1, leads=S2.LEADS, bs=64):
    """One system's forecasts [i1 - i0, starts, leads, 6] for stations i0..i1-1 (own units; P as 6 h totals)."""
    out = np.full((i1 - i0, len(starts), len(leads), 6), np.nan, np.float32)
    for i in range(i0, i1, bs):
        j = min(i1, i + bs)
        st = torch.arange(i, j).repeat_interleave(len(starts))
        s = torch.from_numpy(starts).repeat(j - i)
        valid = s[:, None] + torch.from_numpy(leads)[None]
        f = nwp.forcing(s, valid, st)                                          # [B, leads, 8], standardised
        x = f[..., :6].numpy() * S2.SC_SD + S2.SC_MU
        x[f[..., 7].numpy() == 0] = np.nan
        out[i - i0:j - i0] = x.reshape(-1, len(starts), len(leads), 6)
    return out


def bias_corrected(fc, y, starts, leads=S2.LEADS, days=30):
    """fc, y [N, S, Lh, C] over consecutive 12-hourly starts. Minus the mean error over the 30 days before each start,
    using only starts whose valid hour is at or before that start. NaN where no past error exists."""
    e = fc - y
    ok = np.isfinite(e)
    cs = np.concatenate([np.zeros_like(e[:, :1]), np.cumsum(np.where(ok, e, 0), 1)], 1)
    cn = np.concatenate([np.zeros(ok[:, :1].shape, np.int32), np.cumsum(ok, 1, dtype=np.int32)], 1)
    out = np.full_like(fc, np.nan)
    Sn = len(starts)
    for li, L in enumerate(leads):
        back = int(math.ceil(L / 12))                                          # s_j + L <= s_i  <=>  j <= i - back
        i = np.arange(Sn)
        hi = np.clip(i - back + 1, 0, Sn); lo = np.clip(i - days * 2, 0, Sn)    # j in [i - 60, i - back]
        lo = np.minimum(lo, hi)
        ssum = cs[:, hi, li] - cs[:, lo, li]; scnt = cn[:, hi, li] - cn[:, lo, li]
        mean = np.where(scnt > 0, ssum / np.maximum(scnt, 1), np.nan)
        out[:, :, li] = fc[:, :, li] - mean
    return out


def mos_fit(F, y, last, ridge=1e-3, min_rows=120):
    """F [Ms, N, S, Lh] system forecasts of one variable, y [N, S, Lh], last [N, S] last observation.
    Returns coefficients [N, Lh, Ms + 2] (intercept, systems, last obs) and a usable flag [N, Lh]."""
    Ms, N, Sn, Lh = F.shape
    X = mos_design(F, last)                                                    # [N, S, Lh, P]
    ok = np.isfinite(X).all(-1) & np.isfinite(y)
    Xz = np.where(ok[..., None], X, 0).astype(np.float64); yz = np.where(ok, y, 0).astype(np.float64)
    XtX = np.einsum("nslp,nslq->nlpq", Xz, Xz); Xty = np.einsum("nslp,nsl->nlp", Xz, yz)
    P = X.shape[-1]
    lam = ridge * np.maximum(ok.sum(1), 1)[..., None, None] * np.eye(P)
    lam[..., 0, 0] = 0
    coef = np.linalg.solve(XtX + lam + 1e-9 * np.eye(P), Xty[..., None])[..., 0]
    return coef.astype(np.float32), ok.sum(1) >= min_rows


def mos_design(F, last):
    """[N, S, Lh, Ms + 2]: 1, each system (missing -> mean of the systems present), last observation."""
    Ms, N, Sn, Lh = F.shape
    m = np.nanmean(np.where(np.isfinite(F), F, np.nan), 0) if Ms > 1 else F[0]
    Fi = np.where(np.isfinite(F), F, m[None])
    last_b = np.broadcast_to(last[:, :, None], (N, Sn, Lh))
    return np.stack([np.ones((N, Sn, Lh), np.float32)] + [Fi[k] for k in range(Ms)] + [last_b], -1)


def last_obs(Z, starts):
    """The last observed value at or before each start (within 48 h) [N, S, 6], own units."""
    L = 48
    w = Z[:, (starts[:, None] - L + 1 + np.arange(L)[None]).reshape(-1)].float().numpy()
    w = w.reshape(Z.shape[0], len(starts), L, 6) * S2.SC_SD + S2.SC_MU
    ok = np.isfinite(w)
    idx = np.where(ok, np.arange(L)[None, None, :, None], -1).max(2)
    out = np.take_along_axis(np.nan_to_num(w), np.clip(idx, 0, None)[:, :, None, :], 2)[:, :, 0]
    return np.where(idx >= 0, out, np.nan)


def persistence(Z, starts, leads=S2.LEADS):
    """Same hour of the latest day at or before the start: the observation at valid - 24 * ceil(lead / 24)."""
    back = 24 * np.ceil(leads / 24).astype(int)
    hrs = (starts[:, None] + leads[None] - back[None]).reshape(-1)
    v = Z[:, hrs].float().numpy().reshape(Z.shape[0], len(starts), len(leads), 6)
    return v * S2.SC_SD + S2.SC_MU


def climatology(root, out, n=None, years=range(1995, 2024), half=7, chunk=1000):
    """Station x day-of-year x hour means [N, 366, 24, 6] of 1995-2023, smoothed over +-half days (circular), saved as
    float16. Memory-lean: one year at a time, smoothing station-chunk by station-chunk (~4 GB peak for 8,791 stations).
    P6 here is the hourly-derived total (the 6 h reports were fetched for 2023-2025 only)."""
    st = json.load(open(os.path.join(root, "stations.json"))); n = n or len(st)
    s = np.zeros((n, 366, 24, 6), np.float32); c = np.zeros((n, 366, 24, 6), np.int16)
    for y in years:
        V = np.load(os.path.join(root, f"wx_{y}.npz"))["values"][:n]              # float16
        t = np.arange(V.shape[1]); doy = (t // 24); hod = t % 24
        if V.shape[1] < 8784:                                                  # non-leap year: skip 29 Feb slot
            doy = np.where(doy >= 59, doy + 1, doy)
        for i in range(0, n, chunk):
            v = V[i:i + chunk].astype(np.float32)
            v[..., 5] = S2.p6_from_hourly(v[..., 5])
            ok = np.isfinite(v)
            s[i:i + chunk, doy, hod] += np.where(ok, v, 0)                     # (day, hour) pairs are unique in a year
            c[i:i + chunk, doy, hod] += ok.astype(np.int16)
        del V
        print("clim", y, flush=True)
    os.makedirs(out, exist_ok=True)
    clim = np.lib.format.open_memmap(os.path.join(out, "climatology.npy.part"), mode="w+", dtype=np.float16, shape=s.shape)
    for i in range(0, n, chunk):
        ss = np.zeros_like(s[i:i + chunk]); cc = np.zeros(ss.shape, np.int32)
        for d in range(-half, half + 1):
            ss += np.roll(s[i:i + chunk], d, 1); cc += np.roll(c[i:i + chunk], d, 1)
        clim[i:i + chunk] = np.where(cc > 0, ss / np.maximum(cc, 1), np.nan).astype(np.float16)
    clim.flush(); del clim
    os.replace(os.path.join(out, "climatology.npy.part"), os.path.join(out, "climatology.npy"))


def clim_forecast(clim, starts, leads=S2.LEADS):
    t = S2.T0 + (starts[:, None] + leads[None]).astype("timedelta64[h]")
    days = t.astype("datetime64[D]")
    doy = (days - days.astype("datetime64[Y]")).astype(int)
    leap = ((days.astype("datetime64[Y]").astype(int) + 1970) % 4 == 0)
    doy = np.where(~leap & (doy >= 59), doy + 1, doy)
    hod = (t - days).astype("timedelta64[h]").astype(int)
    return clim[:, doy, hod]                                                   # [N, S, Lh, 6]


# ------------------------------------------------------------------------------------------------ statistics
def dm_test(d):
    """Diebold-Mariano on a daily series d (mean loss difference), Newey-West variance with lag floor(n^(1/3))."""
    d = d[np.isfinite(d)]; n = len(d)
    if n < 10:
        return np.nan, np.nan
    m = d.mean(); e = d - m; L = int(n ** (1 / 3))
    v = (e @ e) / n + 2 * sum((1 - k / (L + 1)) * (e[k:] @ e[:-k]) / n for k in range(1, L + 1))
    t = m / math.sqrt(max(v, 1e-18) / n)
    p = math.erfc(abs(t) / math.sqrt(2))
    return float(t), float(p)


def station_bootstrap(diff_sum, cnt, B=10000, seed=0):
    """diff_sum, cnt [stations]: per-station sums of loss differences and pair counts. 95% interval of the pooled mean."""
    rng = np.random.default_rng(seed)
    n = len(cnt)
    idx = rng.integers(0, n, (B, n))
    ms = diff_sum[idx].sum(1) / np.maximum(cnt[idx].sum(1), 1)
    return float(np.percentile(ms, 2.5)), float(np.percentile(ms, 97.5))


def holm(ps):
    ps = np.asarray(ps, float); order = np.argsort(ps); m = len(ps); adj = np.empty(m)
    run = 0.0
    for r, i in enumerate(order):
        run = max(run, (m - r) * ps[i]); adj[i] = min(1.0, run)
    return adj


def compare(loss_a, loss_b, start_day, stations_sel):
    """loss_a, loss_b [N, S, Lh] (NaN = not scored). Pairs on common station-hours. Returns mean difference (a - b),
    DM t and p on daily means, and the station-block bootstrap interval."""
    both = np.isfinite(loss_a) & np.isfinite(loss_b)
    d = np.where(both, loss_a - loss_b, 0.0)[stations_sel]; c = both[stations_sel]
    if c.sum() == 0:
        return None
    days = np.unique(start_day)
    daily = np.array([d[:, start_day == dd].sum() / max(c[:, start_day == dd].sum(), 1) if c[:, start_day == dd].any()
                      else np.nan for dd in days])
    t, p = dm_test(daily)
    lo, hi = station_bootstrap(d.sum((1, 2)), c.sum((1, 2)))
    return dict(mean_diff=float(d.sum() / c.sum()), n_pairs=int(c.sum()), dm_t=t, p=p, ci95=[lo, hi])


def verdict(r, p_adj):
    if r is None or not np.isfinite(p_adj):
        return "n/a"
    if r["mean_diff"] < 0 and p_adj < 0.01 and r["ci95"][1] < 0:
        return "WIN"
    if r["mean_diff"] > 0 and p_adj < 0.01 and r["ci95"][0] > 0:
        return "LOSS"
    return "TIE"


def score_families(losses, hybrid="atlas_wx", ids=None, starts=None, leads=S2.LEADS):
    """losses: {variable: {forecast name: loss [N, S, Lh]}}. All 75 families, Holm within each over its opponents."""
    reg = np.array([region(i) for i in ids])
    start_day = (starts // 24)
    out = []
    for v, L in losses.items():
        for band, (l0, l1) in BANDS.items():
            li = (leads >= l0) & (leads <= l1)
            for rg in ["India", "Europe", "North America", "East Asia", "Rest of world"]:
                sel = np.where(reg == rg)[0]
                rows = []
                for opp in [k for k in L if k != hybrid]:
                    r = compare(L[hybrid][:, :, li], L[opp][:, :, li], start_day, sel) if len(sel) else None
                    rows.append((opp, r))
                ps = [r["p"] if r and np.isfinite(r["p"]) else 1.0 for _, r in rows]
                adj = holm(ps) if rows else []
                for (opp, r), pa in zip(rows, adj):
                    out.append(dict(variable=v, band=band, region=rg, opponent=opp, verdict=verdict(r, pa),
                                    p_holm=float(pa), **(r or {})))
    return out


# ------------------------------------------------------------------------------------------------ commands
def opponents(a):
    """Writes opp_<i0>.npz per chunk of stations: truth, raw_/bc_ per system, mos, persistence, climatology (2025)."""
    Z, lat, lon, elev, ids = S2.load_obs(a.obs, quick=a.quick)
    N = Z.shape[0]
    nwps = {s: S2.NWP(a.nwp, s, N) for s in S2.SYSTEMS}
    fit = starts_between("2024-02-01T00", "2025-01-01T00") if not a.quick else starts_between("2024-02-01T00", "2024-04-01T00")
    test = starts_between("2024-12-01T00", "2026-01-01T00")                    # December 2024 feeds the 30-day correction
    keep = test >= S2.hr("2025-01-01T00")
    fc = os.path.join(a.out, "climatology.npy")
    clim = np.load(fc, mmap_mode="r") if os.path.exists(fc) else None
    os.makedirs(a.out, exist_ok=True)
    for i0 in range(0, N, a.chunk):
        i1 = min(N, i0 + a.chunk); f = os.path.join(a.out, f"opp_{i0:05d}.npz")
        if os.path.exists(f):
            continue
        Zc = Z[i0:i1]
        yf, yt = truth(Zc, fit), truth(Zc, test)
        raw_f = {s: raw_forecast(n, fit, i0, i1) for s, n in nwps.items()}
        raw_t = {s: raw_forecast(n, test, i0, i1) for s, n in nwps.items()}
        lf, lt = last_obs(Zc, fit), last_obs(Zc, test)
        save = dict(starts=test[keep], leads=S2.LEADS, stations=np.array(ids[i0:i1]), truth=yt[:, keep].astype(np.float16))
        bc = {s: bias_corrected(raw_t[s], yt, test) for s in S2.SYSTEMS}
        for s in S2.SYSTEMS:
            save[f"raw_{s}"] = raw_t[s][:, keep].astype(np.float16); save[f"bc_{s}"] = bc[s][:, keep].astype(np.float16)
        mos = np.full_like(yt, np.nan)
        for v in VARS:
            c = VI[v]
            coef, usable = mos_fit(np.stack([raw_f[s][..., c] for s in S2.SYSTEMS]), yf[..., c], lf[..., c])
            pred = np.einsum("nslp,nlp->nsl", mos_design(np.stack([raw_t[s][..., c] for s in S2.SYSTEMS]), lt[..., c]), coef)
            if v == "P6":
                pred = np.maximum(pred, 0)
            mos[..., c] = np.where(usable[:, None, :], pred, bc["ifs"][..., c])
        save["mos"] = mos[:, keep].astype(np.float16)
        save["persistence"] = persistence(Zc, test)[:, keep].astype(np.float16)
        if clim is not None:
            save["climatology"] = clim_forecast(np.asarray(clim[i0:i1]), test[keep]).astype(np.float16)
        np.savez_compressed(f, **save)
        print(f"written {os.path.basename(f)} (stations {i0}-{i1 - 1})", flush=True)


def score(a):
    """Scores the 75 families (+ P6 CRPS) from the per-chunk files opp_<i0>.npz and pred_<i0>.npz, accumulating per
    family and opponent the daily sums (for Diebold-Mariano) and per-station sums (for the station bootstrap)."""
    fs = sorted(glob.glob(os.path.join(a.out, "opp_*.npz")))
    O0 = np.load(fs[0]); starts, leads = O0["starts"], O0["leads"]
    names = [k for k in O0.files if k.startswith(("raw_", "bc_")) or k in ("mos", "persistence", "climatology")]
    day = (starts - starts[0]) // 24; nd = int(day.max()) + 1
    REG = ["India", "Europe", "North America", "East Asia", "Rest of world"]
    acc = {}                                                   # (v, band, region, opp) -> dict of sums
    for f in fs:
        O = np.load(f); P = np.load(os.path.join(a.pred, "pred_" + os.path.basename(f)[4:]))
        ids = [str(x) for x in O["stations"]]
        assert list(P["stations"]) == list(O["stations"]) and np.array_equal(P["starts"], starts)
        reg = np.array([region(i) for i in ids])
        for v in VARS + ["P6_crps"]:
            c = VI[v[:2] if v.startswith("P6") else v]
            y = O["truth"][..., c].astype(np.float32)
            med = P["median"][..., c].astype(np.float32)
            if v == "P6_crps":
                qs = [(0.1, P["p6_q10"].astype(np.float32)), (0.5, med), (0.9, P["p6_q90"].astype(np.float32))]
                lh = 2 / 3 * sum(np.maximum(t * (y - q), (t - 1) * (y - q)) for t, q in qs)
            else:
                lh = np.abs(med - y)
            for opp in names:
                lo = np.abs(O[opp][..., c].astype(np.float32) - y)
                both = np.isfinite(lh) & np.isfinite(lo)
                d = np.where(both, lh - lo, 0.0)
                for band, (l0, l1) in BANDS.items():
                    li = (leads >= l0) & (leads <= l1)
                    db, cb = d[:, :, li].sum(2), both[:, :, li].sum(2)          # [stations, starts]
                    for rg in REG:
                        sel = reg == rg
                        if not sel.any():
                            continue
                        k = (v, band, rg, opp)
                        e = acc.setdefault(k, dict(ds=np.zeros(nd), dc=np.zeros(nd), ss=[], sc=[]))
                        np.add.at(e["ds"], day, db[sel].sum(0)); np.add.at(e["dc"], day, cb[sel].sum(0))
                        e["ss"].append(db[sel].sum(1)); e["sc"].append(cb[sel].sum(1))
        print("scored", os.path.basename(f), flush=True)
    rows = []
    for v in VARS + ["P6_crps"]:
        for band in BANDS:
            for rg in REG:
                res = []
                for opp in names:
                    e = acc.get((v, band, rg, opp))
                    if e is None or e["dc"].sum() == 0:
                        res.append((opp, None)); continue
                    daily = np.where(e["dc"] > 0, e["ds"] / np.maximum(e["dc"], 1), np.nan)
                    t, pval = dm_test(daily)
                    ss, sc = np.concatenate(e["ss"]), np.concatenate(e["sc"])
                    lo, hi = station_bootstrap(ss, sc)
                    res.append((opp, dict(mean_diff=float(e["ds"].sum() / e["dc"].sum()), n_pairs=int(e["dc"].sum()),
                                          dm_t=t, p=pval, ci95=[lo, hi], stations=int((sc > 0).sum()))))
                ps = [r["p"] if r and np.isfinite(r["p"]) else 1.0 for _, r in res]
                adj = holm(ps) if res else []
                for (opp, r), pa in zip(res, adj):
                    rows.append(dict(variable=v, band=band, region=rg, opponent=opp, verdict=verdict(r, pa),
                                     p_holm=float(pa), **(r or {})))
    json.dump(rows, open(os.path.join(a.out, "families_2025.json"), "w"), indent=1, default=float)
    tally = {k: sum(r["verdict"] == k for r in rows) for k in ("WIN", "TIE", "LOSS", "n/a")}
    print("families written;", tally, flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["clim", "opponents", "score"])
    ap.add_argument("--obs", default="/content/drive/MyDrive/PWM-WX/isd")
    ap.add_argument("--nwp", default="/content/drive/MyDrive/PWM-WX/nwp")
    ap.add_argument("--pred", default="/content/drive/MyDrive/PWM-WX/stage2/pred")
    ap.add_argument("--out", default="/content/drive/MyDrive/PWM-WX/score")
    ap.add_argument("--quick", action="store_true"); ap.add_argument("--chunk", type=int, default=256)
    ap.add_argument("--years", default="1995-2023")
    a = ap.parse_args()
    if a.cmd == "clim":
        y0, y1 = (int(x) for x in a.years.split("-"))
        climatology(a.obs, a.out, n=40 if a.quick else None, years=range(y0, y1 + 1))
    else:
        {"opponents": opponents, "score": score}[a.cmd](a)

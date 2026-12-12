"""Exploratory India validation check for Atlas-Earth v3 (PREREG_EARTH_V3 addendum 5). Validation period only.

Day-1 errors of the frozen v1, v2, Control C and v3 checkpoints, with raw and bias-corrected IFS, GFS and AIFS for
context, at the 112 Indian stations and a fixed random sample of 400 other stations (seed 801, as the v2 India
diagnostic), for daily 00 UTC starts 2026-09-01 .. 2026-11-29 (targets up to 2026-11-30 23 UTC).

It reads only 2026-01 .. 2026-11 observations (release earth-data-v2) and guidance for 2026-07 .. 2026-11 (release
earth-guidance-v2), so it can run on a laptop CPU. The weather element is rebuilt from 2026 alone with v1's scalers
(stored in the checkpoint); the 48-h inputs, the guidance and v3's trailing 30-day bias for these starts are exactly
what training-time validation used. It reads no test-period data, grades no prediction and changes no rule.

  python3 atlas/earth/val_india_v3.py --stations stations.json --wx2026 <dir with wx_2026.npz> --guide <dir> \\
      --v1 earth10m_best.pt --v2 earth10mH_best.pt --control earth10mC_best.pt --v3 earth10mA_best.pt --out <dir>
"""
import argparse, glob, hashlib, json, os, sys

import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import train_earth as T                                      # noqa: E402
import train_earth_v2 as V                                   # noqa: E402
import train_earth_v3 as M3                                  # noqa: E402
import score_earth as S                                      # noqa: E402
import score_earth_v3 as SV                                  # noqa: E402

VARS = ["T", "Td", "WD", "WS", "SLP"]
KINDS = ["v1", "v2", "control", "v3"]
log = T.log
VAL_START, VAL_END = "2026-09-01T00", "2026-12-01T00"
G0 = np.datetime64("2026-07-01", "D")                        # guidance days needed: 30 before the first start


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def weather_2026(stations, wx_dir, scalers):
    """Weather element over 2026-01-01 .. 2026-11-30 only, standardised with v1's scalers, stations in v1's order."""
    cfg = T.ELEMENTS["weather"]
    z = np.load(os.path.join(wx_dir, "wx_2026.npz"))
    assert str(z["start"])[:13] == "2026-01-01T00", z["start"]
    pos = {str(i): k for k, i in enumerate(z["ids"])}
    ids = [s["id"] for s in stations]
    rows = np.array([pos.get(i, -1) for i in ids])
    mu = np.array(scalers["mu"], np.float32).reshape(1, 1, -1)[..., :5]
    sd = np.array(scalers["sd"], np.float32).reshape(1, 1, -1)[..., :5]
    vals = z["values"]
    N, Tn = len(ids), vals.shape[1]
    Z = torch.full((N, Tn, 5), float("nan"), dtype=torch.float16)
    present = 0
    for i in range(0, N, 512):
        r = rows[i:i + 512]
        v = np.full((len(r), Tn, 5), np.nan, np.float32)
        v[r >= 0] = vals[r[r >= 0], :, :5].astype(np.float32)
        present += int(np.isfinite(v).sum())
        Z[i:i + 512] = torch.from_numpy(((v - mu) / sd).astype(np.float16))
    log(f"weather 2026: {int((rows >= 0).sum())}/{N} stations matched, {Tn} h")
    lat = np.array([s["lat"] for s in stations]); lon = np.array([s["lon"] for s in stations])
    elev = np.array([s.get("elev") or 0 for s in stations], float)
    return T.Element("weather", None, lat, lon, elev, "2026-01-01T00", ids, cfg,
                     pre=(Z, mu, sd, present / max(1, N * Tn * 5)))


def mae(F, Y, v):
    e = np.abs(F[..., v] - Y[..., v])
    return np.minimum(e, 360 - e) if v == 2 else e


def nanmean(x, axis=None):
    with np.errstate(invalid="ignore"):
        return np.nanmean(x, axis=axis)


def boot_diff(ea, eb, n=2000, seed=11):
    """Mean of (ea - eb) over pairs present in both, with a site-block bootstrap 95% interval. ea, eb: [sites, ...]."""
    d = ea - eb
    per = np.array([[np.nansum(d[i]), np.isfinite(d[i]).sum()] for i in range(d.shape[0])])
    ok = per[:, 1] > 0; per = per[ok]
    if not len(per):
        return None
    rng = np.random.default_rng(seed)
    bs = [(lambda p: p[:, 0].sum() / p[:, 1].sum())(per[rng.integers(0, len(per), len(per))]) for _ in range(n)]
    return dict(mean=float(per[:, 0].sum() / per[:, 1].sum()), lo=float(np.percentile(bs, 2.5)),
                hi=float(np.percentile(bs, 97.5)), sites=int(len(per)))


def main(a):
    stations = json.load(open(a.stations))
    paths = {"v1": a.v1, "v2": a.v2, "control": a.control, "v3": a.v3}
    shas = {k: sha(p) for k, p in paths.items()}
    for k, p in paths.items():
        log(f"{k}: {p} sha256 {shas[k]}")
    assert shas["v1"] == "4eab8ad2ea8d444fbe5ceb8ac34e03021c0de4ee6c4edb18d32145fb9161839b", "not the pre-registered v1"
    c1 = torch.load(a.v1, map_location="cpu")
    el = weather_2026(stations, a.wx2026, c1["scalers"]["weather"]); del c1
    E = {"weather": el}
    V.G_START = G0                                           # guidance array covers 2026-07 .. 2026-11 only
    M3.configure("v3", g_end=np.datetime64("2026-12-01", "D"))
    models = {k: SV.load_model(paths[k], k, E) for k in KINDS}
    el.to(T.DEV)
    nwp = os.path.join(a.out, "_none")                       # all guidance comes from the release files in --guide
    g3 = M3.GuideV3(el, "weather", nwp, a.guide)
    g2 = M3._GuideV2(el, "weather", nwp, a.guide)
    guides = {"v1": None, "v2": g2, "control": g2, "v3": g3}

    H = el.cfg["H"]
    b0, b1 = T.idx_of(el.t0, "h", VAL_START), min(T.idx_of(el.t0, "h", VAL_END), el.Z.shape[1])
    day0 = b0 + (24 - (b0 % 24)) % 24
    starts = np.arange(day0 + 1, b1 - H + 1, 24)
    lit = np.datetime64(el.t0, "h") + (starts - 1)
    log(f"validation starts {lit[0]} .. {lit[-1]} ({len(starts)})")
    india = np.array([s["id"].startswith("IN") for s in stations])
    rng = np.random.default_rng(801)
    row = np.sort(rng.choice(np.where(~india)[0], 400, replace=False))
    groups = {"India": np.where(india)[0], "rest of world (400 random)": row}

    st_ids = [s["id"] for s in stations]
    months = sorted({str(t)[:7].replace("-", "") for t in lit})
    comp = {}
    for s_ in ("ifs", "gfs", "aifs"):
        fs = [f for m in months for f in sorted(glob.glob(os.path.join(a.guide, f"{s_}_{m}.npz")))]
        log(f"{s_}: {len(fs)} monthly files for {months}")
        if fs:
            comp[s_] = S.nwp_load(fs, st_ids, el, lit, H)

    out = {"period": f"{lit[0]} .. {lit[-1]} (daily 00 UTC starts, day 1)", "checkpoints_sha256": shas,
           "note": "Exploratory validation check (PREREG_EARTH_V3 addendum 5). Not the test; grades no prediction."}
    month = np.array([int(str(t)[5:7]) for t in lit])
    for gname, sites in groups.items():
        F = {}
        for k in KINDS:
            F[k], Y = S.atlas_forecast(models[k][0]["weather"], el, starts, sites, guide=guides[k])
            log(f"{gname}: {k} done")
        for s_, v in comp.items():
            r = S.nwp_expand(v, sites, len(starts), H)
            F[s_.upper()] = r
            F[s_.upper() + " bc"] = S.bias_corrected(r, Y, 24)
        res = {}
        for vi, vn in enumerate(VARS):
            ok = np.isfinite(Y[..., vi])
            for k in KINDS:
                ok &= np.isfinite(F[k][..., vi])                 # the same site-hours for the four Atlas models
            E_ = {k: np.where(ok, mae(F[k], Y, vi), np.nan) for k in KINDS}
            res[vn] = {"MAE": {k: float(nanmean(E_[k])) for k in KINDS}, "pairs": int(ok.sum())}
            if vn in ("T", "Td", "SLP"):
                res[vn]["mean error (F-O)"] = {k: float(nanmean(np.where(ok, F[k][..., vi] - Y[..., vi], np.nan)))
                                              for k in KINDS}
            res[vn]["v3 - Control C"] = boot_diff(E_["v3"], E_["control"])
            res[vn]["v3 - v2"] = boot_diff(E_["v3"], E_["v2"])
            res[vn]["v3 - v1"] = boot_diff(E_["v3"], E_["v1"])
            nw = {}                                              # each NWP system on its own lead hours, paired with v3
            for k in [k for k in F if k not in KINDS]:
                okp = ok & np.isfinite(F[k][..., vi])
                if okp.any():
                    ep = np.where(okp, mae(F[k], Y, vi), np.nan); e3 = np.where(okp, E_["v3"], np.nan)
                    nw[k] = dict(MAE=float(nanmean(ep)), v3_MAE_same_hours=float(nanmean(e3)), pairs=int(okp.sum()),
                                 v3_minus=boot_diff(e3, ep))
            res[vn]["NWP (paired with v3)"] = nw
            if vn in ("T", "Td"):
                res[vn]["by month"] = {int(m): {k: float(nanmean(E_[k][:, month == m])) for k in KINDS}
                                       for m in sorted(set(month))}
                ps = np.array([[nanmean(E_[k][i]) for k in ("control", "v3")] for i in range(len(sites))])
                d = ps[:, 1] - ps[:, 0]; okd = np.isfinite(d)
                res[vn]["stations: v3 better / worse than Control C"] = [int((d[okd] < 0).sum()), int((d[okd] > 0).sum())]
        out[gname] = res
    os.makedirs(a.out, exist_ok=True)
    json.dump(out, open(os.path.join(a.out, "val_india_v3.json"), "w"), indent=1)
    log("done:", os.path.join(a.out, "val_india_v3.json"))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for k in ("stations", "wx2026", "guide", "v1", "v2", "control", "v3", "out"):
        ap.add_argument(f"--{k}", required=True)
    main(ap.parse_args())

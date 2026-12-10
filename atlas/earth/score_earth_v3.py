"""Test-period scorer for Atlas-Earth-10M-A (atlas/PREREG_EARTH_V3.md §4-§5, §7 step 5): weather only,
2026-12-01 -> 2027-02-28, one run.

Systems on the same site-hours: the primary model (v3 by default; `--primary v2` gives the frozen-v2 run that
prediction A-10 needs) against every other system: Atlas-Earth-10M-A (v3), Control C, Atlas-Earth-10M-H (v2),
Atlas-Earth-10M (v1), ECMWF IFS, NOAA GFS, ECMWF AIFS (00 UTC runs), persistence and climatology, each raw and
bias-corrected by its trailing 30-day mean error per site x lead. Families: variable x region (India, rest of world)
x day 1. Statistics and verdicts: score_earth.py (Diebold-Mariano with Newey-West, site-block bootstrap, Holm).

  python score_earth_v3.py --v3 <runs>/earth10mA_best.pt --control <runs>/earth10mC_best.pt --v2 <runs>/earth10mH_best.pt \\
         --v1 <runs>/earth10m_best.pt --nwp <PWM-WX/nwp> --guide <earth-guide> \\
         --extend /content/earth-data-v2/wx_2026.npz /content/earth-data-v3/wx_v3.npz --out <runs>/score_v3
"""
import argparse, glob, json, os, sys

import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import train_earth as T                                    # noqa: E402
import train_earth_v2 as V                                 # noqa: E402
import train_earth_v3 as M3                                # noqa: E402
import score_earth as S                                    # noqa: E402

log = S.log
NAMES = {"v3": "Atlas-Earth-10M-A (v3)", "control": "Control C", "v2": "Atlas-Earth-10M-H (v2)", "v1": "Atlas-Earth-10M (v1)"}


def extend_wx(el, files):
    """Append hourly weather files (values [stations, hours, >=5], ids, start) in order; each must start exactly where
    the data so far end. Standardised with v1's scalers; stations matched by id."""
    for f in files:
        z = np.load(f)
        start = np.datetime64(str(z["start"]), "h")
        want = np.datetime64(el.t0, "h") + np.timedelta64(int(el.Z.shape[1]), "h")
        assert start == want, f"{f}: starts {start}, data end {want}"
        pos = {str(i): k for k, i in enumerate(z["ids"])}
        rows = np.array([pos.get(str(i), -1) for i in el.ids])
        x = z["values"][:, :, :5]
        v = np.full((len(el.ids), x.shape[1], 5), np.nan, np.float32)
        v[rows >= 0] = x[rows[rows >= 0]].astype(np.float32)
        z_ = torch.from_numpy(((v - el.mu) / el.sd).astype(np.float16))
        el.Z = torch.cat([el.Z.cpu(), z_], 1)
        log(f"weather: + {x.shape[1]} h from {os.path.basename(f)} (start {start}; {int((rows >= 0).sum())}/{len(rows)} "
            f"stations matched); hours now {el.Z.shape[1]}")


def load_model(path, kind, E):
    ck = torch.load(path, map_location=T.DEV)
    if kind == "v1":
        views = T.make_views(ck["d"], ck["heads"], ck["enc_depth"], ck["dyn_depth"], ck["elements"])
    else:
        V.GUIDED = {"weather": 30 if kind == "v3" else 21, "ocean": 3, "uscrn": 4}
        views = V.make_views_v2(ck["d"], ck["heads"], ck["enc_depth"], ck["dyn_depth"], ck["elements"])
        if "guide" in ck:
            assert ck["guide"]["weather"] == V.GUIDED["weather"], (path, ck["guide"])
    T.set_bounds(views, E)
    views.load_state_dict(ck["sd"])
    log(f"{NAMES[kind]}: {path} step {ck['step']}, {T.n_unique(views):,} parameters")
    return views.to(T.DEV), ck


def main(a):
    t_start, t_end = np.datetime64(a.test_start, "h"), np.datetime64(a.test_end, "h")
    M3.configure("v3", g_end=np.datetime64(str(t_end)[:10], "D"))   # guidance days cover the test period
    E = T.load_elements(only="weather", quick=getattr(a, "quick", False)); el = E["weather"]
    extend_wx(el, a.extend)
    b0 = T.idx_of(el.t0, "h", str(t_start)); b1 = min(T.idx_of(el.t0, "h", str(t_end)), el.Z.shape[1])
    el.split["test"] = (b0, b1)
    paths = {"v3": a.v3, "control": a.control, "v2": a.v2, "v1": a.v1}
    paths = {k: p for k, p in paths.items() if p}
    assert a.primary in paths, f"primary {a.primary} has no checkpoint"
    models = {k: load_model(p, k, E) for k, p in paths.items()}
    el.to(T.DEV)
    guides = {}
    if "v3" in models:
        guides["v3"] = M3.GuideV3(el, "weather", a.nwp, a.guide)
    if "control" in models or "v2" in models:
        g = M3._GuideV2(el, "weather", a.nwp, a.guide)
        guides["control"] = guides["v2"] = g
    H = el.cfg["H"]; N = len(el.ids); C = el.cfg["C"]
    day0 = b0 + (24 - (b0 % 24)) % 24
    starts = np.arange(day0 + 1, b1 - H + 1, 24)
    assert len(starts), "no complete test window"
    last_input_time = np.datetime64(el.t0, "h") + (starts - 1)
    S_ = len(starts)
    log(f"test {last_input_time[0]} .. {last_input_time[-1]} ({S_} daily 00 UTC starts), {N} stations, primary {NAMES[a.primary]}")
    st_ids = [s["id"] for s in json.load(open(os.path.join(T.WX, "stations.json")))]
    months = sorted({str(t)[:7].replace("-", "") for t in last_input_time})
    comp, not_tested = {}, []
    for sysn in ("ifs", "gfs", "aifs"):
        fs = sorted({f for m in months for f in glob.glob(os.path.join(a.nwp, sysn, f"{sysn}_{m}*.npz")) +
                     glob.glob(os.path.join(a.guide, f"{sysn}_{m}*.npz"))})
        if fs:
            comp[sysn] = S.nwp_load(fs, st_ids, el, last_input_time, H)
        else:
            not_tested.append(f"weather: {sysn} archive for {months} not found")
    regs = S.regions("weather", el)
    store = {}
    chunk = N if N * S_ * H * C <= a.cells else max(1, int(a.cells // (S_ * H * C)))
    os.makedirs(a.out, exist_ok=True)
    for part, c0 in enumerate(range(0, N, chunk)):
        sites = np.arange(c0, min(N, c0 + chunk))
        fc = {k: S.atlas_forecast(views["weather"], el, starts, sites, guide=guides.get(k)) for k, (views, _) in models.items()}
        F, Y = fc[a.primary]
        np.savez_compressed(os.path.join(a.out, f"{a.primary}_weather_{part}.npz"), F=F.astype(np.float32),
                            ids=np.array([el.ids[i] for i in sites]), starts=np.array([str(t) for t in last_input_time]))
        opp = {"persistence": np.repeat(S.last_obs(el, starts, sites)[:, :, None], H, 2),
               "climatology": S.climatology(el, starts, sites)}
        raw = {k: S.nwp_expand(v, sites, S_, H) for k, v in comp.items()}
        raw.update({NAMES[k]: v[0] for k, v in fc.items() if k != a.primary})
        for k, v in raw.items():
            opp[k] = v; opp[k + " bc"] = S.bias_corrected(v, Y, 24)
        S.families("weather", el, F, Y, opp, H, "h", sites, regs, store)
        log(f"part {part}: stations {c0}..{sites[-1]}")
        del fc, F, Y, opp, raw
    results = S.finish_all(store)
    not_tested += ["weather: Atlas-WX Stage 2, FGN2, FourCastNet v2, Aurora 1.0 (no forecasts for the test period obtained)"]
    meta = dict(results=results, not_tested=not_tested, primary=NAMES[a.primary], checkpoints=paths,
                steps={k: int(c["step"]) for k, (_, c) in models.items()}, test=[str(last_input_time[0]), str(last_input_time[-1])],
                prereg="atlas/PREREG_EARTH_V3.md")
    json.dump(meta, open(os.path.join(a.out, "results.json"), "w"), indent=1)
    S.write_md(results, not_tested, os.path.join(a.out, "RESULTS.md"), NAMES[a.primary],
               f"{a.test_start[:10]} .. {a.test_end[:10]}", "atlas/PREREG_EARTH_V3.md")
    log("wrote", os.path.join(a.out, "RESULTS.md"))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for k in ("v3", "control", "v2", "v1"):
        ap.add_argument("--" + k)
    ap.add_argument("--primary", default="v3", choices=["v3", "control", "v2", "v1"])
    ap.add_argument("--nwp", required=True); ap.add_argument("--guide", required=True)
    ap.add_argument("--extend", nargs="+", required=True, help="hourly weather files after 2025, in time order")
    ap.add_argument("--test-start", default="2026-12-01T00"); ap.add_argument("--test-end", default="2027-03-01T00")
    ap.add_argument("--out", required=True); ap.add_argument("--cells", type=float, default=1.5e8)
    main(ap.parse_args())

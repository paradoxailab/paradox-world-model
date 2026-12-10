"""Atlas-Earth-10M-A test-period observations (atlas/PREREG_EARTH_V3.md §2, §7 step 4): GHCNh hourly weather for the
8,791 frozen stations, 2026-12-01T00 -> 2027-03-01T00 (2,160 h), QC exactly as fetch_ghcnh_all.py. Run only after
2027-02-28. Writes earth_out_v3/wx_v3.npz (values [stations, hours, 6], ids, start) and wx_v3.json, which carries
`last_hour_with_half_stations`, the scoring guard.

  python fetch_wx_v3.py --stations atlas/wx/live/stations.json --workers 32
"""
import argparse, json, os, sys, time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "wx"))
import fetch_ghcnh_all as G                                # noqa: E402

H0, H1 = np.datetime64("2026-12-01T00", "h"), np.datetime64("2027-03-01T00", "h")
NH = int((H1 - H0) / np.timedelta64(1, "h"))
OUT = "earth_out_v3"


def one(s, raw):
    x = np.full((NH, 6), np.nan, np.float32)
    for y in (2026, 2027):
        p = G.fetch(raw, s["id"], y)
        if not p:
            continue
        h, v, _ = G.hourly(p, y)
        t = np.datetime64(f"{y}-01-01T00", "h") + h.astype("timedelta64[h]")
        k = ((t - H0) / np.timedelta64(1, "h")).astype(np.int64)
        ok = (k >= 0) & (k < NH)
        x[k[ok]] = v[ok]
        try:
            os.remove(p)
        except OSError:
            pass
    x, _ = G.qc(x, np.arange(NH))
    return x


def main(a):
    st = json.load(open(a.stations))
    raw = "gh_raw_v3"; os.makedirs(raw, exist_ok=True); os.makedirs(OUT, exist_ok=True)
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(a.workers) as ex:
        X = np.stack(list(ex.map(lambda s: one(s, raw), st))).astype(np.float16)
    np.savez_compressed(os.path.join(OUT, "wx_v3.npz"), values=X, start=str(H0), vars=np.array(G.VARS),
                        ids=np.array([s["id"] for s in st]))
    have = np.isfinite(X[..., 0].astype(np.float32)); half = have.mean(0) >= 0.5
    s = dict(element="weather", stations=len(st), hours=NH, test_period="2026-12-01 .. 2027-02-28",
             t_present=float(have.mean()), stations_t_25pct=int((have.mean(1) >= 0.25).sum()),
             last_hour_with_half_stations=str(H0 + np.timedelta64(int(np.nonzero(half)[0].max()) if half.any() else 0, "h")),
             made_utc=time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), source="GHCNh by-year parquet (noaa-ghcnh-pds), QC as fetch_ghcnh_all")
    json.dump(s, open(os.path.join(OUT, "wx_v3.json"), "w"), indent=1)
    print(json.dumps(s), flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--stations", default="atlas/wx/live/stations.json"); ap.add_argument("--workers", type=int, default=32)
    main(ap.parse_args())

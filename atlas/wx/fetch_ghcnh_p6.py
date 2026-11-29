"""Atlas-WX Stage 2 (PREREG_WX addendum on P6): GHCNh's reported 6 h precipitation totals (`precipitation_6_hour`,
FM-12 SYNOP accumulations) for 2023-2025 at the 8,791 frozen stations. The Stage 1 data kept only GHCNh's hourly
`precipitation`, so 6 h totals could be formed only where a station reports every hour (mostly North American
automatic stations); most synoptic stations (India, Africa, much of Asia) report 6 h totals instead.

Per station and hour: the report nearest the top of the hour within 30 minutes, quality code empty or 0, 1, 4, 5, value
0-500 mm (the Stage 1 rules). P6 used in Stage 2 at hour v: the sum of the six hourly values v-5 .. v when all six
exist, otherwise this reported 6 h total ending at v (stage2.load_obs).

Output in --out: p6r_<YYYY>.npz (values [stations, hours] float16, mm, NaN missing; station order of stations.json)
and p6r_summary.json (reports kept and dropped).

  python -u fetch_ghcnh_p6.py --stations /content/drive/MyDrive/PWM-WX/isd/stations.json --raw /content/gh_raw \\
         --out /content/drive/MyDrive/PWM-WX/isd
"""
import argparse, json, os
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

import numpy as np

import fetch_ghcnh_all as G

OK = G.OK_CODES
COL = "precipitation_6_hour"


def p6_year(path, y):
    """-> hours [n] and values [n] (mm) of the reports kept, Counter of what was dropped."""
    import pandas as pd
    import pyarrow.parquet as pq
    c = Counter()
    try:
        have = set(pq.read_schema(path).names)
    except Exception:
        return np.zeros(0, np.int64), np.zeros(0, np.float32), c
    if COL not in have:
        c["no_column"] += 1
        return np.zeros(0, np.int64), np.zeros(0, np.float32), c
    cols = ["DATE", COL] + [x for x in (COL + "_Quality_Code",) if x in have]
    d = pd.read_parquet(path, columns=cols)
    t = pd.to_datetime(d["DATE"], format="ISO8601", errors="coerce")
    x = pd.to_numeric(d[COL], errors="coerce").values.astype(np.float32)
    ok = t.notna().values & np.isfinite(x)
    if COL + "_Quality_Code" in d:
        q = d[COL + "_Quality_Code"].fillna("").astype(str).str.strip().values
        bad = ok & ~np.isin(q, list(OK))
        c["dropped_quality"] += int(bad.sum()); ok &= ~bad
    oob = ok & ((x < 0) | (x > 500)); c["dropped_bounds"] += int(oob.sum()); ok &= ~oob
    t, x = t[ok], x[ok]
    mins = ((t.values.astype("datetime64[m]") - np.datetime64(f"{y}-01-01T00:00")) / np.timedelta64(1, "m")).astype(np.int64)
    h = np.floor((mins + 30) / 60).astype(np.int64); off = np.abs(mins - h * 60)
    n = int((np.datetime64(f"{y + 1}-01-01T00") - np.datetime64(f"{y}-01-01T00")) / np.timedelta64(1, "h"))
    keep = (h >= 0) & (h < n) & (off <= 30)
    h, off, x = h[keep], off[keep], x[keep]
    if len(h) == 0:
        return np.zeros(0, np.int64), np.zeros(0, np.float32), c
    order = np.lexsort((off, h))                                    # per hour: the report nearest the top of the hour
    h, x = h[order], x[order]
    first = np.r_[True, h[1:] != h[:-1]]
    c["kept"] += int(first.sum())
    return h[first], x[first], c


def main(a):
    st = json.load(open(a.stations)); ids = [s["id"] for s in st]
    os.makedirs(a.out, exist_ok=True)
    fs = os.path.join(a.out, "p6r_summary.json")
    summ = json.load(open(fs)) if os.path.exists(fs) else {}
    for y in range(a.y0, a.y1 + 1):
        f = os.path.join(a.out, f"p6r_{y}.npz")
        if os.path.exists(f):
            continue
        n = int((np.datetime64(f"{y + 1}-01-01T00") - np.datetime64(f"{y}-01-01T00")) / np.timedelta64(1, "h"))
        V = np.full((len(ids), n), np.nan, np.float16)
        tot = Counter()

        def one(i):
            p = G.fetch(a.raw, ids[i], y)
            if p is None:
                return i, None, Counter({"no_file": 1})
            try:
                h, x, c = p6_year(p, y)
            except Exception as e:                                  # an unreadable file counts, it does not stop the run
                return i, None, Counter({"error:" + type(e).__name__: 1})
            return i, (h, x), c

        with ThreadPoolExecutor(a.workers) as ex:
            for k, (i, hx, c) in enumerate(ex.map(one, range(len(ids)))):
                tot += c
                if hx is not None and len(hx[0]):
                    V[i, hx[0]] = hx[1]
                if (k + 1) % 1000 == 0:
                    print(f"{y}: {k + 1}/{len(ids)} stations", flush=True)
        np.savez_compressed(f, values=V)
        summ[str(y)] = dict(tot, stations_with_reports=int(np.isfinite(V.astype(np.float32)).any(1).sum()))
        print(f"{y}: {json.dumps(summ[str(y)])}", flush=True)
        json.dump(summ, open(os.path.join(a.out, "p6r_summary.json"), "w"), indent=1)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--stations", required=True); ap.add_argument("--raw", default="/content/gh_raw")
    ap.add_argument("--out", required=True); ap.add_argument("--y0", type=int, default=2023); ap.add_argument("--y1", type=int, default=2025)
    ap.add_argument("--workers", type=int, default=16)
    main(ap.parse_args())

"""Atlas-Earth-10M-H (atlas/PREREG_EARTH_V2.md §2, step 2): observations for the 2026 test period, for exactly the
sites frozen in release earth-data-v1 (no new qualification). Writes earth_out_2026/<name>.npz in the format of
fetch_earth.py with t0 = 2026-01-01 (hourly) / 2026-01-01 (daily) and data to 2026-11-30 inclusive, plus a .json
summary that lists, per variable, how many sites have >= 25% of the test period present (the test-entry rule).

  python fetch_earth_2026.py ocean --v1 earth-data-v1     (also: sealevel, rivers, uscrn, air, air-india, weather)
"""
import argparse, glob, gzip, io, json, os, sys, time

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fetch_earth as F

F.OUT = "earth_out_2026"
F.H0 = np.datetime64("2026-01-01T00", "h"); F.H1 = np.datetime64("2026-12-01T00", "h")
F.NH = int((F.H1 - F.H0) / np.timedelta64(1, "h"))
F.D0 = np.datetime64("2026-01-01", "D"); F.D1 = np.datetime64("2026-12-01", "D")
F.ND = int((F.D1 - F.D0) / np.timedelta64(1, "D"))
log, get, pmap = F.log, F.get, F.pmap
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov"]
MCODE = "123456789abc"


def v1(a, name):
    z = np.load(os.path.join(a.v1, f"{name}.npz"), allow_pickle=False)
    return {k: z[k] for k in ("ids", "lat", "lon", "elev", "names", "vars", "units")}


def save(name, m, x, step, dtype=np.float16, extra=None):
    t0 = F.H0 if step == "h" else F.D0
    ok25 = (np.isfinite(x).mean(1) >= 0.25) if len(x) else np.zeros((0, len(m["vars"])), bool)
    ex = dict(test_period="2026-01-01 .. 2026-11-30", sites_with_25pct={str(v): int(ok25[:, j].sum()) for j, v in enumerate(m["vars"])},
              **(extra or {}))
    F.save(name, list(m["ids"]), list(m["lat"]), list(m["lon"]), list(m["elev"]), list(m["names"]), t0, step,
           list(m["vars"]), list(m["units"]), x, dtype, extra=ex)


def ndbc_parse(text, V, x):
    t = text.splitlines()
    if not t:
        return
    head = t[0].lstrip("#").split()
    body = [l for l in t[1:] if l.strip() and not l.startswith("#")]
    if not body:
        return
    try:
        df = pd.read_csv(io.StringIO("\n".join(body)), sep=r"\s+", header=None, names=head, usecols=range(len(head)),
                         on_bad_lines="skip", na_values=["MM"])
    except Exception:
        return
    yk = "YYYY" if "YYYY" in df else ("YY" if "YY" in df else None)
    if yk is None:
        return
    yy = pd.to_numeric(df[yk], errors="coerce").fillna(0).astype(int).values; yy = np.where(yy < 100, yy + 1900, yy)
    hi = F.hour_index(yy, df["MM"].values, df["DD"].values, df["hh"].values, df["mm"].values if "mm" in df else 0)
    ok = (hi >= 0) & (hi < F.NH)
    for j, c in enumerate(V):
        if c not in df:
            continue
        v = pd.to_numeric(df[c], errors="coerce").values.astype(np.float32)
        v[(v >= 99) | (v < -50)] = np.nan
        mm = ok & np.isfinite(v) & ~np.isfinite(x[np.clip(hi, 0, F.NH - 1), j])
        x[hi[mm], j] = v[mm]


def ocean(a):
    m = v1(a, "ocean"); V = list(m["vars"])

    def one(s):
        x = np.full((F.NH, len(V)), np.nan, np.float32)
        for k, mon in enumerate(MON):                     # monthly files of the current year, then the 45-day file
            b = get(f"https://www.ndbc.noaa.gov/data/stdmet/{mon}/{s}{MCODE[k]}2026.txt.gz", binary=True)
            if b:
                try:
                    ndbc_parse(gzip.decompress(b).decode("utf-8", "replace"), V, x)
                except OSError:
                    pass
        t = get(f"https://www.ndbc.noaa.gov/data/realtime2/{s.upper()}.txt")
        if t:
            ndbc_parse(t, V, x)
        return x

    save("ocean", m, np.stack(pmap(one, list(m["ids"]), 16)), "h", extra=dict(source="NOAA NDBC stdmet monthly 2026 + realtime2"))


def sealevel(a):
    m = v1(a, "sealevel")

    def one(sid):
        i = int(str(sid).replace("uhslc", ""))
        x = np.full((F.NH, 1), np.nan, np.float32)
        t = get(f"https://uhslc.soest.hawaii.edu/data/csv/fast/hourly/h{i:03d}.csv")
        if not t:
            return x
        arr = np.array([[float(v) for v in l.split(",")[:5]] for l in t.splitlines() if l.count(",") >= 4])
        if len(arr):
            arr = arr[(arr[:, 0] == 2026) & (arr[:, 4] > -30000)]
            if len(arr):
                hi = F.hour_index(arr[:, 0].astype(int), arr[:, 1].astype(int), arr[:, 2].astype(int), arr[:, 3].astype(int))
                ok = (hi >= 0) & (hi < F.NH); x[hi[ok], 0] = arr[ok, 4]
        return x

    save("sealevel", m, np.stack(pmap(one, list(m["ids"]), 16)), "h", np.float32, extra=dict(source="UHSLC fast-delivery hourly"))


def rivers(a):
    m = v1(a, "rivers"); ids = [str(s) for s in m["ids"]]
    chunks = [ids[i:i + 40] for i in range(0, len(ids), 40)]

    def dv(ch):
        t = get(f"https://waterservices.usgs.gov/nwis/dv/?format=rdb&sites={','.join(ch)}&parameterCd=00060&statCd=00003"
                f"&startDT=2026-01-01&endDT=2026-11-30", timeout=600) or ""
        res, h, vc = {}, None, []
        for l in t.splitlines():
            if not l or l.startswith("#"):
                continue
            p = l.split("\t")
            if p[0] == "agency_cd":
                h = p; vc = [i for i, k in enumerate(h) if k.endswith("_00060_00003")]; continue
            if h is None or p[0].startswith("5s") or not vc:
                continue
            try:
                k = int((np.datetime64(p[2], "D") - F.D0) / np.timedelta64(1, "D")); v = float(p[vc[0]]) * 0.0283168
            except (ValueError, IndexError):
                continue
            if 0 <= k < F.ND and v >= 0:
                res.setdefault(p[1], np.full(F.ND, np.nan, np.float32))[k] = v
        return res

    allv = {}
    for r in pmap(dv, chunks, 6):
        allv.update(r)
    x = np.stack([allv.get(s, np.full(F.ND, np.nan, np.float32)) for s in ids])[..., None]
    save("rivers", m, x, "D", np.float32, extra=dict(source="USGS NWIS daily values (00060, daily mean)"))


def uscrn(a):
    m = v1(a, "uscrn")
    base = "https://www.ncei.noaa.gov/pub/data/uscrn/products/hourly02/"
    hd = (get(base + "headers.txt") or "").splitlines(); cols = hd[1].split() if len(hd) > 1 else []
    lst = get(base + "2026/") or ""
    import re
    files = {f.split("2026-")[1][:-4]: f for f in set(re.findall(r'(CRNH0203-2026-[\w.-]+\.txt)', lst))}
    want = list(m["vars"])

    def one(name):
        x = np.full((F.NH, len(want)), np.nan, np.float32)
        f = files.get(str(name))
        t = get(base + f"2026/{f}", timeout=300) if f else None
        if not t:
            return x
        df = pd.read_csv(io.StringIO(t), sep=r"\s+", header=None, names=cols, dtype=str, on_bad_lines="skip")
        d, hm = df["UTC_DATE"].str, df["UTC_TIME"].str.zfill(4).str
        hi = F.hour_index(pd.to_numeric(d[:4], errors="coerce").fillna(1).astype(int).values,
                          pd.to_numeric(d[4:6], errors="coerce").fillna(1).astype(int).values,
                          pd.to_numeric(d[6:8], errors="coerce").fillna(1).astype(int).values,
                          pd.to_numeric(hm[:2], errors="coerce").fillna(0).astype(int).values) - 1
        ok = (hi >= 0) & (hi < F.NH)
        for j, c in enumerate(want):
            if c in df:
                v = pd.to_numeric(df[c], errors="coerce").values.astype(np.float32); v[v <= -99] = np.nan
                mm = ok & np.isfinite(v); x[hi[mm], j] = v[mm]
        return x

    log("USCRN 2026 files:", len(files), "of", len(m["ids"]), "frozen stations")
    save("uscrn", m, np.stack(pmap(one, list(m["ids"]), 12)), "h", extra=dict(source="NOAA USCRN hourly02"))


def air(a, india=False):
    for f in sorted(glob.glob(os.path.join(a.v1, "air_in_*.npz" if india else "air_[0-9]*.npz"))):
        name = os.path.basename(f)[:-4]
        m = v1(a, name)
        xs = pmap(lambda sid: F.aq_series([(int(str(sid).replace("openaq", "")), [2026])]), list(m["ids"]), 48)
        save(name, m, np.stack(xs) if xs else np.zeros((0, F.NH, 3)), "h",
             extra=dict(source="OpenAQ archive (AWS open data), 2026, the frozen location ids", india=bool(india)))


def weather(a):
    sys.path.insert(0, os.path.join(HERE, "..", "wx"))
    import fetch_ghcnh_all as G
    G.Y0 = 2026
    st = json.load(open(a.stations))
    raw = "gh_raw_2026"; os.makedirs(raw, exist_ok=True)
    T = int((np.datetime64("2027-01-01T00") - np.datetime64("2026-01-01T00")) / np.timedelta64(1, "h"))

    def one(s):
        p = G.fetch(raw, s["id"], 2026)
        x = np.full((T, 6), np.nan, np.float32)
        if p:
            h, v, _ = G.hourly(p, 2026); x[h] = v
            x, _ = G.qc(x, np.arange(T))
        try:
            os.remove(p)
        except (OSError, TypeError):
            pass
        return x[:F.NH]

    X = np.stack(pmap(one, st, a.workers)).astype(np.float16)
    os.makedirs(F.OUT, exist_ok=True)
    np.savez_compressed(os.path.join(F.OUT, "wx_2026.npz"), values=X, start="2026-01-01T00", vars=np.array(G.VARS),
                        ids=np.array([s["id"] for s in st]))
    have = np.isfinite(X[..., 0].astype(np.float32))
    s = dict(element="weather", stations=len(st), hours=int(F.NH), test_period="2026-01-01 .. 2026-11-30",
             t_present=float(have.mean()), stations_t_25pct=int((have.mean(1) >= 0.25).sum()),
             last_hour_with_half_stations=str(F.H0 + np.timedelta64(int(np.nonzero(have.mean(0) >= 0.5)[0].max()) if (have.mean(0) >= 0.5).any() else 0, "h")),
             made_utc=time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), source="GHCNh by-year parquet (noaa-ghcnh-pds), QC as fetch_ghcnh_all")
    json.dump(s, open(os.path.join(F.OUT, "wx_2026.json"), "w"), indent=1)
    log("WX-2026", json.dumps(s))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["ocean", "sealevel", "rivers", "uscrn", "air", "air-india", "weather"])
    ap.add_argument("--v1", default="earth-data-v1"); ap.add_argument("--stations", default=os.path.join(HERE, "..", "wx", "live", "stations.json"))
    ap.add_argument("--workers", type=int, default=48)
    a = ap.parse_args()
    if a.what == "air":
        air(a)
    elif a.what == "air-india":
        air(a, india=True)
    else:
        {"ocean": ocean, "sealevel": sealevel, "rivers": rivers, "uscrn": uscrn, "weather": weather}[a.what](a)

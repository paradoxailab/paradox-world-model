"""Atlas-Earth-10M truth data (atlas/PREREG_EARTH.md §1, step 2): one fetcher per element, run on GitHub runners
(.github/workflows/earth-data.yml); each writes earth_out/<element>[_<shard>].npz plus a .json summary. No forecast is
looked at; site qualification uses the data alone (>= 50% of hours, or days, present in 2024 and in 2025).

Common file format (np.savez_compressed):
  ids [N] str, lat [N], lon [N], elev [N] (NaN if unknown), names [N] str
  t0  str, the first time (hourly elements: 2014-01-01T00; daily: 2014-01-01; monthly: 1950-01)
  step  "h" | "D" | "M"
  vars [V] str, units [V] str
  x   [N, T, V] float16 (float32 for rivers, sea level and the slow indices), NaN = missing

  python fetch_earth.py slow     | ocean | sealevel | rivers | uscrn
  python fetch_earth.py air-index                 # lists OpenAQ locations, picks India + a global training sample
  python fetch_earth.py air --shard K --shards 8  # downloads one shard of the picked locations
"""
import argparse, csv, gzip, io, json, math, os, re, sys, time, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd

OUT = "earth_out"
UA = {"User-Agent": "ParadoxAI-Lab research (contact.paradoxailab@gmail.com)"}
H0 = np.datetime64("2014-01-01T00", "h"); H1 = np.datetime64("2026-01-01T00", "h"); NH = int((H1 - H0) / np.timedelta64(1, "h"))
D0 = np.datetime64("2014-01-01", "D"); D1 = np.datetime64("2026-01-01", "D"); ND = int((D1 - D0) / np.timedelta64(1, "D"))
Q24 = (int((np.datetime64("2024-01-01T00", "h") - H0) / np.timedelta64(1, "h")),
       int((np.datetime64("2025-01-01T00", "h") - H0) / np.timedelta64(1, "h")))


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def get(url, tries=5, binary=False, timeout=120):
    err = None
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
                b = r.read()
                return b if binary else b.decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            err = e
            if e.code in (403, 404, 410):
                return None
            time.sleep((20 + 20 * k) if e.code in (429, 503) else (3 + 5 * k))
        except Exception as e:
            err = e; time.sleep(3 + 5 * k)
    log("  failed", url[:160], err)
    return None


def pmap(f, xs, workers=32):
    with ThreadPoolExecutor(workers) as ex:
        return list(ex.map(f, xs))


def qualifies_h(x):
    """x [T, V] hourly from H0: >= 50% of 2024 hours and of 2025 hours have at least one variable."""
    a, b = Q24
    any_ = np.isfinite(x).any(-1)
    return any_[a:b].mean() >= 0.5 and any_[b:].mean() >= 0.5


def save(name, ids, lat, lon, elev, names, t0, step, vars_, units, x, dtype=np.float16, extra=None):
    os.makedirs(OUT, exist_ok=True)
    np.savez_compressed(f"{OUT}/{name}.npz", ids=np.array(ids), lat=np.array(lat, np.float32), lon=np.array(lon, np.float32),
                        elev=np.array(elev, np.float32), names=np.array(names), t0=str(t0), step=step,
                        vars=np.array(vars_), units=np.array(units), x=np.asarray(x, dtype))
    s = dict(element=name, sites=len(ids), t0=str(t0), step=step, vars=list(vars_), units=list(units),
             shape=list(np.shape(x)), present=float(np.isfinite(x).mean()) if np.size(x) else 0.0,
             made_utc=time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), **(extra or {}))
    json.dump(s, open(f"{OUT}/{name}.json", "w"), indent=1)
    log("wrote", name, json.dumps({k: s[k] for k in ("sites", "shape", "present")}))


def hour_index(y, mo, d, h, mi=0):
    """Vectorised hour index from H0, rounding to the nearest hour; -1 where the date is invalid."""
    t = pd.to_datetime(pd.DataFrame(dict(year=np.asarray(y), month=np.asarray(mo), day=np.asarray(d), hour=np.asarray(h))),
                       errors="coerce")
    t = t + pd.to_timedelta(np.round(np.broadcast_to(np.asarray(mi, float), t.shape) / 60.0), unit="h")
    v = t.values.astype("datetime64[h]")
    out = ((v - H0) / np.timedelta64(1, "h"))
    return np.where(np.isnat(v), -1, np.nan_to_num(out, nan=-1)).astype(np.int64)


# ---------------------------------------------------------------- E8 slow indices (monthly) --------------------------
def psl_table(txt):
    """NOAA PSL format: first line 'y0 y1', then 'year v1..v12', missing <= -99."""
    out = {}
    for ln in txt.splitlines()[1:]:
        p = ln.split()
        if len(p) == 13 and p[0].isdigit() and 1800 < int(p[0]) < 2100:
            out.update({(int(p[0]), m + 1): float(v) for m, v in enumerate(p[1:]) if float(v) > -99})
    return out


def slow(a):
    S = {}
    srcs = {}
    t = get("https://psl.noaa.gov/data/correlation/nina34.anom.data")
    if t: S["nino34"] = psl_table(t); srcs["nino34"] = "NOAA PSL nina34.anom.data"
    for u in ("https://psl.noaa.gov/gcos_wgsp/Timeseries/Data/dmi.had.long.data", "https://psl.noaa.gov/data/correlation/dmi.data"):
        t = get(u)
        if t and psl_table(t):
            S["dmi"] = psl_table(t); srcs["dmi"] = u; break
    t = get("https://data.giss.nasa.gov/gistemp/tabledata_v4/GLB.Ts+dSST.csv")
    if t:
        g = {}
        for row in csv.reader(t.splitlines()[1:]):
            if row and row[0].isdigit():
                for m in range(12):
                    try:
                        g[(int(row[0]), m + 1)] = float(row[m + 1])
                    except (ValueError, IndexError):
                        pass
        S["gistemp"] = g; srcs["gistemp"] = "NASA GISTEMP v4 GLB.Ts+dSST.csv"
    t = get("https://gml.noaa.gov/webdata/ccgg/trends/co2/co2_mm_mlo.txt")
    if t:
        c = {}
        for ln in t.splitlines():
            p = ln.split()
            if ln.startswith("#") or len(p) < 4:
                continue
            if float(p[3]) > 0:
                c[(int(p[0]), int(p[1]))] = float(p[3])
        S["co2_mlo"] = c; srcs["co2_mlo"] = "NOAA GML co2_mm_mlo.txt"
    t = get("https://climate.rutgers.edu/snowcover/files/moncov.nhland.txt")
    if t:
        S["snow_nh"] = {(int(p[0]), int(p[1])): float(p[2]) / 1e6 for p in (l.split() for l in t.splitlines()) if len(p) >= 3
                        and p[0].isdigit()}
        srcs["snow_nh"] = "Rutgers Global Snow Lab moncov.nhland.txt (million km2)"
    for d in ("north/monthly/data/", "north/daily/data/"):                  # NSIDC Sea Ice Index (file names change)
        lst = get(f"https://noaadata.apps.nsidc.org/NOAA/G02135/{d}") or ""
        files = sorted(set(re.findall(r'href="([^"]+\.csv)"', lst)))
        log("NSIDC", d, files[:6])
        daily = [f for f in files if "extent_daily" in f and "climatology" not in f]
        if d.endswith("daily/data/") and daily:
            t = get(f"https://noaadata.apps.nsidc.org/NOAA/G02135/{d}{daily[0].split('/')[-1]}")
            if t:
                acc = {}
                for row in csv.reader(t.splitlines()[2:]):
                    try:
                        acc.setdefault((int(row[0]), int(row[1])), []).append(float(row[3]))
                    except (ValueError, IndexError):
                        pass
                S["seaice_arctic"] = {k: float(np.mean(v)) for k, v in acc.items() if len(v) >= 15}
                srcs["seaice_arctic"] = f"NSIDC G02135 {daily[0]} (monthly mean of daily extent, million km2)"
    # all-India monthly rainfall (IITM homogeneous series), from the IRI Data Library copy (netCDF 3)
    for u in ("https://iridl.ldeo.columbia.edu/SOURCES/.IITM/.All_India/.Rainfall/data.nc",
              "https://iridl.ldeo.columbia.edu/SOURCES/.IITM/.All_India/.v1871-2016/.Rainfall/data.nc"):
        b = get(u, binary=True, tries=3)
        if not b:
            continue
        try:
            from scipy.io import netcdf_file
            f = netcdf_file(io.BytesIO(b), mmap=False)
            tv = f.variables["T"]; units = tv.units.decode() if isinstance(tv.units, bytes) else tv.units
            var = [k for k in f.variables if k not in ("T",)][0]
            vals = np.asarray(f.variables[var].data, float).ravel(); tm = np.asarray(tv.data, float)
            assert "months since 1960-01-01" in units, units
            r = {}
            for t_, v in zip(tm, vals):
                k = int(np.floor(t_ + 1e-6)); y, m = 1960 + k // 12, k % 12 + 1
                if np.isfinite(v) and v > -900:
                    r[(y, m)] = float(v)
            if r:
                vu = f.variables[var].units
                S["india_rain"] = r; srcs["india_rain"] = f"{u} ({var}, {vu.decode() if isinstance(vu, bytes) else vu}; last month {max(r)})"
                break
        except Exception as e:
            log("IITM rainfall parse failed:", u, e)
    names = sorted(S)
    T = (2025 - 1950 + 1) * 12
    x = np.full((len(names), T, 1), np.nan, np.float32)
    for i, n in enumerate(names):
        for (y, m), v in S[n].items():
            k = (y - 1950) * 12 + m - 1
            if 0 <= k < T:
                x[i, k, 0] = v
    log("slow indices:", {n: int(np.isfinite(x[i]).sum()) for i, n in enumerate(names)})
    missing = [n for n in ("nino34", "dmi", "india_rain", "gistemp", "co2_mlo", "seaice_arctic", "snow_nh") if n not in S]
    save("slow", names, [np.nan] * len(names), [np.nan] * len(names), [np.nan] * len(names), names, "1950-01", "M",
         ["value"], ["index units"], x, np.float32, dict(sources=srcs, not_found=missing))


# ---------------------------------------------------------------- E3 ocean (NDBC) --------------------------------------
def ndbc_meta():
    t = get("https://www.ndbc.noaa.gov/data/stations/station_table.txt") or ""
    meta = {}
    for ln in t.splitlines():
        if ln.startswith("#"):
            continue
        p = [s.strip() for s in ln.split("|")]
        if len(p) < 7:
            continue
        m = re.match(r"([\d.]+)\s*([NS])\s+([\d.]+)\s*([EW])", p[6])
        if m:
            la = float(m.group(1)) * (1 if m.group(2) == "N" else -1); lo = float(m.group(3)) * (1 if m.group(4) == "E" else -1)
            meta[p[0].lower()] = (la, lo, p[4])
    return meta


def ocean(a):
    meta = ndbc_meta()
    lst = get("https://www.ndbc.noaa.gov/data/historical/stdmet/") or ""
    files = set(re.findall(r'href="(\w+h(\d{4})\.txt\.gz)"', lst))
    by = {}
    for f, y in files:
        if 2014 <= int(y) <= 2025:
            by.setdefault(f.split("h")[0].lower(), []).append(f)
    cand = sorted(s for s, fs in by.items() if any("h2024" in f for f in fs) and any("h2025" in f for f in fs) and s in meta)
    log("NDBC stations with 2024 and 2025 files:", len(cand), "of", len(by))
    V = ["WVHT", "DPD", "WTMP"]

    def one(s):
        x = np.full((NH, 3), np.nan, np.float32)
        for f in sorted(by[s]):
            b = get(f"https://www.ndbc.noaa.gov/data/historical/stdmet/{f}", binary=True)
            if not b:
                continue
            try:
                t = gzip.decompress(b).decode("utf-8", "replace").splitlines()
            except OSError:
                continue
            head = t[0].lstrip("#").split()
            body = [l for l in t[1:] if l.strip() and not l.startswith("#")]
            if not body:
                continue
            try:
                df = pd.read_csv(io.StringIO("\n".join(body)), sep=r"\s+", header=None, names=head, usecols=range(len(head)),
                                 on_bad_lines="skip")
            except Exception:
                continue
            yk = "YYYY" if "YYYY" in df else "YY"
            yy = df[yk].astype(int).values; yy = np.where(yy < 100, yy + 1900, yy)
            hi = hour_index(yy, df["MM"].values, df["DD"].values, df["hh"].values, df["mm"].values if "mm" in df else 0)
            ok = (hi >= 0) & (hi < NH)
            for j, c in enumerate(V):
                if c not in df:
                    continue
                v = pd.to_numeric(df[c], errors="coerce").values.astype(np.float32)
                v[(v >= 99) | (v < -50)] = np.nan
                m = ok & np.isfinite(v)
                x[hi[m], j] = v[m]
        return s, x

    got = [(s, x) for s, x in pmap(one, cand, 16) if qualifies_h(x)]
    log("qualifying buoys:", len(got))
    ids = [s for s, _ in got]
    save("ocean", ids, [meta[s][0] for s in ids], [meta[s][1] for s in ids], [0.0] * len(ids), [meta[s][2] for s in ids],
         H0, "h", V, ["m", "s", "degC"], np.stack([x for _, x in got]) if got else np.zeros((0, NH, 3)),
         extra=dict(source="NOAA NDBC historical stdmet", indian_ocean=int(sum(1 for s in ids if 30 <= meta[s][1] <= 100 and -15 <= meta[s][0] <= 30))))


# ---------------------------------------------------------------- E4 sea level (UHSLC fast delivery) -----------------
def sealevel(a):
    meta = {}
    t = get("https://uhslc.soest.hawaii.edu/erddap/tabledap/global_hourly_fast.csv?uhslc_id,station_name,latitude,longitude&distinct()")
    if t:
        for row in list(csv.reader(t.splitlines()))[2:]:
            try:
                meta[int(row[0])] = (row[1], float(row[2]), float(row[3]))
            except (ValueError, IndexError):
                pass
    log("UHSLC stations with metadata:", len(meta))
    lst = get("https://uhslc.soest.hawaii.edu/data/csv/fast/hourly/") or ""
    ids = sorted(int(m) for m in set(re.findall(r'h(\d{3})\.csv', lst)) if int(m) in meta)

    def one(i):
        t = get(f"https://uhslc.soest.hawaii.edu/data/csv/fast/hourly/h{i:03d}.csv")
        x = np.full((NH, 1), np.nan, np.float32)
        if not t:
            return i, x
        arr = np.array([[float(v) for v in l.split(",")[:5]] for l in t.splitlines() if l.count(",") >= 4])
        if not len(arr):
            return i, x
        keep = (arr[:, 0] >= 2014) & (arr[:, 0] <= 2025) & (arr[:, 4] > -30000)
        arr = arr[keep]
        if len(arr):
            hi = hour_index(arr[:, 0].astype(int), arr[:, 1].astype(int), arr[:, 2].astype(int), arr[:, 3].astype(int))
            ok = (hi >= 0) & (hi < NH); x[hi[ok], 0] = arr[ok, 4]
        return i, x

    got = [(i, x) for i, x in pmap(one, ids, 16) if qualifies_h(x)]
    log("qualifying gauges:", len(got))
    k = [i for i, _ in got]
    save("sealevel", [f"uhslc{i:03d}" for i in k], [meta[i][1] for i in k], [meta[i][2] for i in k], [0.0] * len(k),
         [meta[i][0] for i in k], H0, "h", ["level"], ["mm (station datum)"],
         np.stack([x for _, x in got]) if got else np.zeros((0, NH, 1)), np.float32,
         extra=dict(source="UHSLC fast-delivery hourly", india=int(sum(1 for i in k if 6 <= meta[i][1] <= 24 and 68 <= meta[i][2] <= 93))))


# ---------------------------------------------------------------- E5 rivers (USGS daily values) ---------------------
STATES = ("AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR "
          "PA RI SC SD TN TX UT VT VA WA WV WI WY PR").split()


def rivers(a):
    sites = {}

    def st(s):
        t = get(f"https://waterservices.usgs.gov/nwis/site/?format=rdb&stateCd={s}&parameterCd=00060&siteType=ST"
                f"&hasDataTypeCd=dv&siteStatus=active", timeout=300) or ""
        rows = [l.split("\t") for l in t.splitlines() if l and not l.startswith("#")]
        if len(rows) < 3:
            return {}
        h = rows[0]; c = {k: h.index(k) for k in ("site_no", "station_nm", "dec_lat_va", "dec_long_va", "alt_va") if k in h}
        out = {}
        for r in rows[2:]:
            try:
                out[r[c["site_no"]]] = (r[c["station_nm"]], float(r[c["dec_lat_va"]]), float(r[c["dec_long_va"]]),
                                        float(r[c["alt_va"]]) * 0.3048 if r[c["alt_va"]].strip() else np.nan)
            except (ValueError, KeyError, IndexError):
                pass
        return out

    for d in pmap(st, STATES, 8):
        sites.update(d)
    ids = sorted(sites); log("USGS active discharge sites:", len(ids))
    chunks = [ids[i:i + 40] for i in range(0, len(ids), 40)]

    def dv(ch):
        t = get(f"https://waterservices.usgs.gov/nwis/dv/?format=rdb&sites={','.join(ch)}&parameterCd=00060&statCd=00003"
                f"&startDT=2014-01-01&endDT=2025-12-31", timeout=600) or ""
        res, h = {}, None
        for l in t.splitlines():
            if l.startswith("#") or not l:
                h = None if l.startswith("#") else h
                continue
            p = l.split("\t")
            if p[0] == "agency_cd":
                h = p; vc = [i for i, k in enumerate(h) if k.endswith("_00060_00003")]; continue
            if h is None or p[0].startswith("5s") or not vc:
                continue
            try:
                k = int((np.datetime64(p[2], "D") - D0) / np.timedelta64(1, "D"))
                v = float(p[vc[0]]) * 0.0283168                                    # ft3/s -> m3/s
            except (ValueError, IndexError):
                continue
            if 0 <= k < ND and v >= 0:
                res.setdefault(p[1], np.full(ND, np.nan, np.float32))[k] = v
        return res

    allv = {}
    for k, r in enumerate(pmap(dv, chunks, 6)):
        allv.update(r)
    a24 = int((np.datetime64("2024-01-01") - D0) / np.timedelta64(1, "D")); a25 = a24 + 366
    keep = [s for s in sorted(allv) if np.isfinite(allv[s][a24:a25]).mean() >= 0.5 and np.isfinite(allv[s][a25:]).mean() >= 0.5]
    log("qualifying river gauges:", len(keep))
    save("rivers", keep, [sites[s][1] for s in keep], [sites[s][2] for s in keep], [sites[s][3] for s in keep],
         [sites[s][0] for s in keep], D0, "D", ["Q"], ["m3/s"],
         np.stack([allv[s] for s in keep])[..., None] if keep else np.zeros((0, ND, 1)), np.float32,
         extra=dict(source="USGS NWIS daily values (00060, daily mean)"))


# ---------------------------------------------------------------- E6, E7 sunlight and soil (USCRN) -----------------
def uscrn(a):
    base = "https://www.ncei.noaa.gov/pub/data/uscrn/products/hourly02/"
    hd = (get(base + "headers.txt") or "").splitlines()
    cols = hd[1].split() if len(hd) > 1 else []
    log("USCRN columns:", cols[:40])
    want = ["SOLARAD", "SOIL_MOISTURE_5", "SOIL_MOISTURE_10", "SOIL_TEMP_5", "SOIL_TEMP_10", "T_HR_AVG", "P_CALC"]
    ci = {c: cols.index(c) for c in want + ["UTC_DATE", "UTC_TIME", "LATITUDE", "LONGITUDE"] if c in cols}
    files = {}
    for y in range(2014, 2026):
        for f in set(re.findall(r'(CRNH0203-%d-[\w.-]+\.txt)' % y, get(base + f"{y}/") or "")):
            files.setdefault(f.split(f"{y}-")[1][:-4], []).append((y, f))
    log("USCRN stations:", len(files))

    def one(name):
        x = np.full((NH, len(want)), np.nan, np.float32); la = lo = np.nan
        for y, f in sorted(files[name]):
            t = get(base + f"{y}/{f}", timeout=300)
            if not t:
                continue
            df = pd.read_csv(io.StringIO(t), sep=r"\s+", header=None, names=cols, dtype=str, on_bad_lines="skip")
            d, hm = df["UTC_DATE"].str, df["UTC_TIME"].str.zfill(4).str
            hi = hour_index(pd.to_numeric(d[:4], errors="coerce").fillna(1).astype(int).values,
                            pd.to_numeric(d[4:6], errors="coerce").fillna(1).astype(int).values,
                            pd.to_numeric(d[6:8], errors="coerce").fillna(1).astype(int).values,
                            pd.to_numeric(hm[:2], errors="coerce").fillna(0).astype(int).values) - 1   # hour-end label
            ok = (hi >= 0) & (hi < NH)
            if ok.any():
                la = float(pd.to_numeric(df["LATITUDE"], errors="coerce").median())
                lo = float(pd.to_numeric(df["LONGITUDE"], errors="coerce").median())
            for j, c in enumerate(want):
                if c not in df:
                    continue
                v = pd.to_numeric(df[c], errors="coerce").values.astype(np.float32)
                v[v <= -99] = np.nan
                m = ok & np.isfinite(v)
                x[hi[m], j] = v[m]
        return name, la, lo, x

    got = [g for g in pmap(one, sorted(files), 12) if qualifies_h(g[3])]
    log("qualifying USCRN stations:", len(got))
    save("uscrn", [g[0] for g in got], [g[1] for g in got], [g[2] for g in got], [np.nan] * len(got), [g[0] for g in got],
         H0, "h", want, ["W/m2", "m3/m3", "m3/m3", "degC", "degC", "degC", "mm"],
         np.stack([g[3] for g in got]) if got else np.zeros((0, NH, len(want))),
         extra=dict(source="NOAA USCRN hourly02"))


# ---------------------------------------------------------------- E2 air (OpenAQ archive) ---------------------------
AQB = "https://openaq-data-archive.s3.amazonaws.com"


def s3_list(prefix, delimiter=None, max_pages=10000):
    keys, prefixes, tok = [], [], None
    for _ in range(max_pages):
        u = f"{AQB}/?list-type=2&prefix={prefix}" + (f"&delimiter={delimiter}" if delimiter else "")
        if tok:
            u += "&continuation-token=" + urllib.request.quote(tok, safe="")
        t = get(u) or ""
        keys += re.findall(r"<Key>([^<]+)</Key>", t); prefixes += re.findall(r"<Prefix>([^<]+/)</Prefix>", t)
        m = re.search(r"<NextContinuationToken>([^<]+)</NextContinuationToken>", t)
        if not m:
            break
        tok = m.group(1)
    return keys, [p for p in prefixes if p != prefix]


def aq_rows(key):
    b = get(f"{AQB}/{key}", binary=True)
    if not b:
        return []
    try:
        return list(csv.DictReader(io.StringIO(gzip.decompress(b).decode("utf-8", "replace"))))
    except (OSError, csv.Error):
        return []


def air_index(a):
    _, locs = s3_list("records/csv.gz/", "/")
    ids = sorted({int(m.group(1)) for m in (re.search(r"locationid=(\d+)", p) for p in locs) if m})
    log("OpenAQ archive locations:", len(ids))

    def probe(i):                                            # needs 2024 and 2025 data; reads one 2025 file for lat/lon
        k25, _ = s3_list(f"records/csv.gz/locationid={i}/year=2025/", max_pages=1)
        if len(k25) < 180:
            return None
        k24, _ = s3_list(f"records/csv.gz/locationid={i}/year=2024/", max_pages=1)
        if len(k24) < 180:
            return None
        rows = aq_rows(k25[len(k25) // 2])
        par = {r.get("parameter") for r in rows}
        if not rows or not par & {"pm25", "no2", "o3"}:
            return None
        r = rows[0]
        return dict(id=i, name=r.get("location", ""), lat=float(r["lat"]), lon=float(r["lon"]), params=sorted(par & {"pm25", "no2", "o3"}))

    cand = [c for c in pmap(probe, ids, 64) if c]
    log("locations with >= 180 days in 2024 and 2025 and PM2.5/NO2/O3:", len(cand))
    import subprocess
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "reverse_geocoder"], check=False)
    import reverse_geocoder as rg
    cc = [r["cc"] for r in rg.search([(c["lat"], c["lon"]) for c in cand], mode=1)] if cand else []
    for c, k in zip(cand, cc):
        c["cc"] = k
    india = [c for c in cand if c["cc"] == "IN"]
    rest = [c for c in cand if c["cc"] != "IN"]
    rng = np.random.default_rng(800)
    sample = [rest[i] for i in sorted(rng.choice(len(rest), min(800, len(rest)), replace=False))] if rest else []
    pick = india + sample
    os.makedirs(OUT, exist_ok=True)
    json.dump(dict(india=len(india), global_sample=len(sample), candidates=len(cand), rule="India: every qualifying "
                   "location (reverse_geocoder country IN); elsewhere: 800 drawn with seed 800", sites=pick),
              open(f"{OUT}/air_sites.json", "w"), indent=0)
    log("picked: India", len(india), "+ global sample", len(sample))


P_AQ = ["pm25", "no2", "o3"]
CONV = {("no2", "ppm"): 1880.0, ("no2", "ppb"): 1.88, ("o3", "ppm"): 1960.0, ("o3", "ppb"): 1.96}


def aq_series(parts):
    """parts: [(location id, [years])] -> hourly [NH, 3] (PM2.5, NO2, O3 in ug/m3), the mean where parts overlap."""
    n = np.zeros((NH, 3), np.float32); acc = np.zeros((NH, 3), np.float64)
    for loc, years in parts:
        keys = []
        for y in years:
            k, _ = s3_list(f"records/csv.gz/locationid={loc}/year={y}/")
            keys += k
        for key in keys:
            for r in aq_rows(key):
                p = r.get("parameter")
                if p not in P_AQ:
                    continue
                try:
                    v = float(r["value"]) * CONV.get((p, (r.get("units") or "").lower().replace("µ", "u")), 1.0)
                    tt = np.datetime64(r["datetime"][:19], "s")                    # local time; offset follows
                    off = r["datetime"][19:]
                    if off and off != "Z":
                        sg = 1 if off[0] == "+" else -1
                        tt -= sg * (np.timedelta64(int(off[1:3]), "h") + np.timedelta64(int(off[4:6] or 0), "m"))
                except (ValueError, KeyError, TypeError):
                    continue
                k = int((tt.astype("datetime64[h]") - H0) / np.timedelta64(1, "h")) - 1   # end-labelled hours
                j = P_AQ.index(p)
                if 0 <= k < NH and -1 < v < 5000:
                    acc[k, j] += v; n[k, j] += 1
    x = np.full((NH, 3), np.nan, np.float32); ok = n > 0; x[ok] = (acc[ok] / n[ok]).astype(np.float32)
    return x


def air(a):
    S = json.load(open(f"{OUT}/air_sites.json"))["sites"]
    mine = [s for s in S if s["cc"] != "IN"][a.shard::a.shards]           # India comes from air-india (old + new ids)
    got = pmap(lambda s: (s, aq_series([(s["id"], range(2022, 2026))])), mine, 48)
    save(f"air_{a.shard}", [f"openaq{s['id']}" for s, _ in got], [s["lat"] for s, _ in got], [s["lon"] for s, _ in got],
         [np.nan] * len(got), [f"{s['name']} ({s['cc']})" for s, _ in got], H0, "h", P_AQ, ["ug/m3"] * 3,
         np.stack([x for _, x in got]) if got else np.zeros((0, NH, 3)),
         extra=dict(source="OpenAQ archive (AWS open data)", shard=a.shard, shards=a.shards, india=0))


def air_india_index(a):
    """India's monitors appear in the archive under new location ids from 2025 and under older ids before. Every
    location's years and position are read; each Indian location with 2025 data is joined with the older Indian
    locations within 1 km (2018-2024)."""
    _, locs = s3_list("records/csv.gz/", "/")
    ids = sorted({int(m.group(1)) for m in (re.search(r"locationid=(\d+)", p) for p in locs) if m})

    def where(i):
        _, yp = s3_list(f"records/csv.gz/locationid={i}/", "/", max_pages=1)
        years = sorted(int(m.group(1)) for m in (re.search(r"year=(\d{4})", p) for p in yp) if m)
        if not years or years[-1] < 2018:
            return None
        k, _ = s3_list(f"records/csv.gz/locationid={i}/year={years[-1]}/", max_pages=1)
        rows = aq_rows(k[-1]) if k else []
        try:
            return dict(id=i, years=years, lat=float(rows[0]["lat"]), lon=float(rows[0]["lon"]), name=rows[0].get("location", ""))
        except (IndexError, KeyError, ValueError):
            return None

    L_ = [w for w in pmap(where, ids, 64) if w]
    import subprocess
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "reverse_geocoder"], check=False)
    import reverse_geocoder as rg
    cc = [r["cc"] for r in rg.search([(w["lat"], w["lon"]) for w in L_], mode=1)]
    ind = [w for w, c in zip(L_, cc) if c == "IN"]
    new = [w for w in ind if 2025 in w["years"]]
    old = [w for w in ind if 2025 not in w["years"]]
    log(f"locations since 2018: {len(L_)}; India {len(ind)} (with 2025 data {len(new)}, older ids {len(old)})")
    km = lambda p, q: 6371 * math.hypot(math.radians(q["lat"] - p["lat"]),
                                        math.radians(q["lon"] - p["lon"]) * math.cos(math.radians(p["lat"])))
    sites = []
    for w in new:
        near = [o for o in old if km(w, o) <= 1.0]
        sites.append(dict(id=w["id"], name=w["name"], lat=w["lat"], lon=w["lon"],
                          parts=[[w["id"], [y for y in w["years"] if y >= 2018]]] +
                                [[o["id"], [y for y in o["years"] if 2018 <= y <= 2024]] for o in near]))
    os.makedirs(OUT, exist_ok=True)
    json.dump(dict(rule="Indian location with 2025 data + every older Indian location within 1 km (2018-2024); "
                        "qualification (>= 50% of hours in 2024 and in 2025) applied after download",
                   n=len(sites), joined=sum(1 for s in sites if len(s["parts"]) > 1), sites=sites),
              open(f"{OUT}/air_india_sites.json", "w"), indent=0)
    log(f"India sites: {len(sites)}, of which {sum(1 for s in sites if len(s['parts']) > 1)} joined with older ids")


def air_india(a):
    S = json.load(open(f"{OUT}/air_india_sites.json"))["sites"][a.shard::a.shards]
    b = Q24[1]                                               # India: >= 50% of 2025 hours (addendum 2)
    got = [(s, x) for s, x in pmap(lambda s: (s, aq_series(s["parts"])), S, 48) if np.isfinite(x[b:]).any(-1).mean() >= 0.5]
    log(f"qualifying Indian air sites in shard {a.shard}: {len(got)} of {len(S)}")
    save(f"air_in_{a.shard}", [f"openaq{s['id']}" for s, _ in got], [s["lat"] for s, _ in got], [s["lon"] for s, _ in got],
         [np.nan] * len(got), [f"{s['name']} (IN)" for s, _ in got], H0, "h", P_AQ, ["ug/m3"] * 3,
         np.stack([x for _, x in got]) if got else np.zeros((0, NH, 3)),
         extra=dict(source="OpenAQ archive (AWS open data), Indian monitors, new and older location ids joined",
                    shard=a.shard, shards=a.shards, india=len(got), parts={s["id"]: s["parts"] for s, _ in got}))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["slow", "ocean", "sealevel", "rivers", "uscrn", "air-index", "air", "air-india-index", "air-india"])
    ap.add_argument("--shard", type=int, default=0); ap.add_argument("--shards", type=int, default=1)
    a = ap.parse_args()
    {"slow": slow, "ocean": ocean, "sealevel": sealevel, "rivers": rivers, "uscrn": uscrn, "air-index": air_index, "air": air,
     "air-india-index": air_india_index, "air-india": air_india}[a.what](a)

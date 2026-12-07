"""Atlas-Earth-10M opponents for the 2025 test (atlas/PREREG_EARTH.md §4, step 4): forecasts as issued, read at the
frozen sites of each element. Fetched after training starts and before the single scoring run; no Atlas-Earth
forecast is looked at. Each output records its source, runs and leads; an opponent not obtained is "not tested".

  gfswave  NOAA GFS-Wave 0.25 deg (AWS), 00 UTC runs of 2025, leads 0-72 h every 3 h: HTSGW (m), PERPW (s), at the buoys
  gfsland  NOAA GFS 0.25 deg (AWS), 00 UTC runs of 2025: DSWRF (W/m2, turned into 3-hour means), leads 3-72 h; SOILW and
           TSOIL 0-10 cm, leads 24-240 h every 24 h; at the USCRN stations
  om-cams  CAMS global through Open-Meteo's air-quality archive (PM2.5, NO2, O3), 2025, at the Indian air monitors
  om-wam   ECMWF WAM through Open-Meteo's marine archive (wave height, wave period, SST), 2025, at the buoys
           (the Open-Meteo archives hold one continuous series per site, not every run and lead: scored as day-1
           opponents and labelled so)

  python opponents_earth.py gfswave --month 2025-03 --sites ocean.npz
  python opponents_earth.py gfsland --month 2025-03 --sites uscrn.npz
  python opponents_earth.py om-cams --sites air_in_0.npz air_in_1.npz ...
  python opponents_earth.py om-wam --sites ocean.npz
Writes opp_out/<name>.npz and .json.
"""
import argparse, datetime as dt, json, os, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "wx"))
import fetch_nwp_runs as N                                   # noqa: E402  (HTTP ranges, bilinear interpolation, GRIB decode)

OUT = "opp_out"
UA = {"User-Agent": "ParadoxAI-Lab research (contact.paradoxailab@gmail.com)"}
GFSB = "https://noaa-gfs-bdp-pds.s3.amazonaws.com"


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def sites(paths):
    ids, lat, lon = [], [], []
    for p in paths:
        d = np.load(p)
        ids += list(d["ids"]); lat += list(d["lat"]); lon += list(d["lon"])
    return np.array(ids), np.array(lat, float), np.array(lon, float)


def idx_ranges(idx_text, keys):
    """GFS .idx lines -> {key: [(start, end, line), ...]} for the wanted 'VAR:level' keys."""
    lines = idx_text.strip().splitlines()
    offs = [int(l.split(":")[1]) for l in lines]
    out = {}
    for i, l in enumerate(lines):
        p = l.split(":")
        k = f"{p[3]}:{p[4]}"
        if k in keys:
            out.setdefault(k, []).append((offs[i], offs[i + 1] - 1 if i + 1 < len(offs) else "", l))
    return out


def decode_masked(buf, interp):
    """As fetch_nwp_runs.decode, but grid points flagged missing (land for waves, sea for soil) are left out of the
    bilinear weights instead of entering as the GRIB missing value."""
    import eccodes
    h = eccodes.codes_new_from_message(buf)
    try:
        nx, ny = eccodes.codes_get(h, "Ni"), eccodes.codes_get(h, "Nj")
        la0, lo0 = eccodes.codes_get(h, "latitudeOfFirstGridPointInDegrees"), eccodes.codes_get(h, "longitudeOfFirstGridPointInDegrees")
        la1 = eccodes.codes_get(h, "latitudeOfLastGridPointInDegrees")
        dlat = (la1 - la0) / (ny - 1); dlon = 360.0 / nx
        if interp.key != (nx, ny, la0, lo0, dlat, dlon):
            interp.build(nx, ny, la0, lo0, dlat, dlon)
        v = eccodes.codes_get_values(h).reshape(ny, nx).astype(np.float64)
        if eccodes.codes_get(h, "bitmapPresent"):
            v[v == eccodes.codes_get(h, "missingValue")] = np.nan
        (y0, x0, x1), (wy, wx) = interp.i, interp.w
        pts = [(v[y0, x0], (1 - wy) * (1 - wx)), (v[y0, x1], (1 - wy) * wx), (v[y0 + 1, x0], wy * (1 - wx)), (v[y0 + 1, x1], wy * wx)]
        num = sum(np.where(np.isfinite(g), g * w, 0) for g, w in pts); den = sum(np.where(np.isfinite(g), w, 0) for g, w in pts)
        return np.where(den > 1e-9, num / np.maximum(den, 1e-9), np.nan)
    finally:
        eccodes.codes_release(h)


def field(url, rng, interp):
    buf = N.http(url, rng)
    if not buf:
        return None
    try:
        return decode_masked(buf, interp)
    except Exception:
        return None


def runs_of(month):
    d0 = dt.date.fromisoformat(month + "-01")
    d1 = (d0.replace(day=28) + dt.timedelta(days=4)).replace(day=1)
    return [d0 + dt.timedelta(days=k) for k in range((d1 - d0).days)]


def save(name, ids, values, runs, steps, vars_, units, meta):
    os.makedirs(OUT, exist_ok=True)
    np.savez_compressed(f"{OUT}/{name}.npz", ids=np.array(ids), values=np.asarray(values, np.float32), runs=np.array(runs),
                        steps=np.array(steps), vars=np.array(vars_), units=np.array(units))
    v = np.asarray(values)
    meta = dict(name=name, shape=list(v.shape), present=float(np.isfinite(v).mean()) if v.size else 0.0,
                made_utc=time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), **meta)
    json.dump(meta, open(f"{OUT}/{name}.json", "w"), indent=1)
    log("wrote", name, json.dumps({k: meta[k] for k in ("shape", "present")}))


# ---------------------------------------------------------------- GFS-Wave at the buoys -----------------------------
def gfswave(a):
    ids, lat, lon = sites(a.sites)
    steps = list(range(0, 73, 3)); runs = runs_of(a.month)
    keys = {"HTSGW:surface": 0, "PERPW:surface": 1}

    def one(job):
        r, s = job
        interp = N.Interp(lat, lon)
        d = r.strftime("%Y%m%d")
        base = f"{GFSB}/gfs.{d}/00/wave/gridded/gfswave.t00z.global.0p25.f{s:03d}.grib2"
        out = np.full((len(ids), 2), np.nan, np.float32)
        it = N.http(base + ".idx")
        if not it:
            return job, out
        for k, rs in idx_ranges(it.decode(), keys).items():
            f = field(base, rs[0][:2], interp)
            if f is not None:
                out[:, keys[k]] = f
        return job, out

    jobs = [(r, s) for r in runs for s in steps]
    V = np.full((len(runs), len(steps), len(ids), 2), np.nan, np.float32)
    with ThreadPoolExecutor(16) as ex:
        for (r, s), out in ex.map(one, jobs):
            V[runs.index(r), steps.index(s)] = out
    save(f"gfswave_{a.month}", ids, V, [f"{r}T00" for r in runs], steps, ["WVHT", "DPD"], ["m", "s"],
         dict(source="NOAA GFS-Wave global 0.25 deg, s3://noaa-gfs-bdp-pds/gfs.<date>/00/wave/gridded", element="ocean"))


# ---------------------------------------------------------------- GFS radiation and soil at USCRN -------------------
def gfsland(a):
    ids, lat, lon = sites(a.sites)
    runs = runs_of(a.month)
    rsteps = list(range(3, 73, 3)); ssteps = list(range(24, 241, 24))

    def one(job):
        r, s = job
        interp = N.Interp(lat, lon)
        d = r.strftime("%Y%m%d")
        base = f"{GFSB}/gfs.{d}/00/atmos/gfs.t00z.pgrb2.0p25.f{s:03d}"
        out = np.full((len(ids), 3), np.nan, np.float32)                  # DSWRF average, SOILW, TSOIL
        it = N.http(base + ".idx")
        if not it:
            return job, out
        rr = idx_ranges(it.decode(), {"DSWRF:surface", "SOILW:0-0.1 m below ground", "TSOIL:0-0.1 m below ground"})
        if s in rsteps:
            ave = [x for x in rr.get("DSWRF:surface", []) if "ave" in x[2]]
            if ave:
                f = field(base, ave[0][:2], interp)
                if f is not None:
                    out[:, 0] = f
        if s in ssteps:
            for j, k in ((1, "SOILW:0-0.1 m below ground"), (2, "TSOIL:0-0.1 m below ground")):
                if rr.get(k):
                    f = field(base, rr[k][0][:2], interp)
                    if f is not None:
                        out[:, j] = f - (273.15 if j == 2 else 0.0)
        return job, out

    steps = sorted(set(rsteps) | set(ssteps))
    jobs = [(r, s) for r in runs for s in steps]
    A = np.full((len(runs), len(steps), len(ids), 3), np.nan, np.float32)
    with ThreadPoolExecutor(16) as ex:
        for (r, s), out in ex.map(one, jobs):
            A[runs.index(r), steps.index(s)] = out
    # GFS DSWRF averages run from the last 6-hourly boundary: f(6m+3) = mean over (6m, 6m+3], f(6m+6) = mean over
    # (6m, 6m+6]; the 3-hour mean of the second half is 2 * f(6m+6) - f(6m+3)
    G = np.full((len(runs), len(rsteps), len(ids)), np.nan, np.float32)
    for i, s in enumerate(rsteps):
        k = steps.index(s)
        if s % 6 == 3:
            G[:, i] = A[:, k, :, 0]
        else:
            G[:, i] = np.maximum(2 * A[:, k, :, 0] - A[:, steps.index(s - 3), :, 0], 0)
    save(f"gfsrad_{a.month}", ids, G[..., None], [f"{r}T00" for r in runs], rsteps, ["SOLARAD"], ["W/m2 (3-hour mean ending at the lead)"],
         dict(source="NOAA GFS 0.25 deg DSWRF surface averages, s3://noaa-gfs-bdp-pds", element="uscrn"))
    S = np.stack([A[:, steps.index(s), :, 1:] for s in ssteps], 1)
    save(f"gfssoil_{a.month}", ids, S, [f"{r}T00" for r in runs], ssteps, ["SOIL_MOISTURE_10cm_layer", "SOIL_TEMP_10cm_layer"],
         ["m3/m3 (0-10 cm layer)", "degC (0-10 cm layer)"], dict(source="NOAA GFS 0.25 deg SOILW/TSOIL 0-0.1 m", element="uscrn"))


# ---------------------------------------------------------------- Open-Meteo archives (CAMS, WAM) -------------------
def om_get(url, tries=6):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180) as r:
                return json.loads(r.read())
        except Exception as e:
            log("  open-meteo", str(e)[:120], "retry"); time.sleep(30 + 30 * k)
    return None


def om_series(base, params, ids, lat, lon, varmap, batch=20, year=2025, end=None):
    H0 = np.datetime64(f"{year}-01-01T00", "h")
    end = end or f"{year}-12-31"
    NH = int((np.datetime64(end, "h") + np.timedelta64(24, "h") - H0) / np.timedelta64(1, "h"))
    V = np.full((len(ids), NH, len(varmap)), np.nan, np.float32)
    for i in range(0, len(ids), batch):
        q = dict(params, latitude=",".join(f"{x:.4f}" for x in lat[i:i + batch]),
                 longitude=",".join(f"{x:.4f}" for x in lon[i:i + batch]), start_date=f"{year}-01-01", end_date=end,
                 hourly=",".join(varmap), timezone="GMT")
        js = om_get(base + "?" + urllib.parse.urlencode(q))
        if js is None:
            continue
        js = js if isinstance(js, list) else [js]
        for j, r in enumerate(js):
            h = r.get("hourly") or {}
            t = np.array(h.get("time", []), "datetime64[h]")
            k = ((t - H0) / np.timedelta64(1, "h")).astype(int)
            ok = (k >= 0) & (k < NH)
            for c, v in enumerate(varmap):
                vals = np.array([np.nan if x is None else x for x in h.get(v, [None] * len(t))], np.float32)
                V[i + j, k[ok], c] = vals[ok]
        log(f"  {i + len(js)}/{len(ids)} sites")
        time.sleep(4)
    return V


def om_cams(a):
    ids, lat, lon = sites(a.sites)
    V = om_series("https://air-quality-api.open-meteo.com/v1/air-quality", dict(domains="cams_global"), ids, lat, lon,
                  ["pm2_5", "nitrogen_dioxide", "ozone"], year=a.year, end=a.end)
    save(f"cams_{a.year}", ids, V, [f"{a.year}-01-01T00"], list(range(V.shape[1])), ["pm25", "no2", "o3"], ["ug/m3"] * 3,
         dict(source="CAMS global via Open-Meteo air-quality archive (domains=cams_global)", element="air",
              lead="one continuous series per site as archived by Open-Meteo; scored as a day-1 opponent"))


def om_wam(a):
    ids, lat, lon = sites(a.sites)
    V = om_series("https://marine-api.open-meteo.com/v1/marine", dict(models="ecmwf_wam025"), ids, lat, lon,
                  ["wave_height", "wave_period", "sea_surface_temperature"], year=a.year, end=a.end)
    save(f"wam_{a.year}", ids, V, [f"{a.year}-01-01T00"], list(range(V.shape[1])), ["WVHT", "DPD", "WTMP"], ["m", "s", "degC"],
         dict(source="ECMWF WAM 0.25 deg via Open-Meteo marine archive (models=ecmwf_wam025)", element="ocean",
              lead="one continuous series per site as archived by Open-Meteo; scored as a day-1 opponent"))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["gfswave", "gfsland", "om-cams", "om-wam"])
    ap.add_argument("--month"); ap.add_argument("--sites", nargs="+", required=True)
    ap.add_argument("--year", type=int, default=2025); ap.add_argument("--end", default=None, help="last day, e.g. 2026-11-30")
    a = ap.parse_args()
    {"gfswave": gfswave, "gfsland": gfsland, "om-cams": om_cams, "om-wam": om_wam}[a.what](a)

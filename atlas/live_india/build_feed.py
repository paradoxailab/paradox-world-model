"""India city live board (atlas/PREREG_INDIA_LIVE.md). Runs on GitHub Actions (.github/workflows/india-live.yml).

Each run:
  1. extracts the 43 cities from every new Atlas-WX live forecast on the release `wx-live` (issue time = commit time of
     its manifest on the branch `wx-live-log`) into state/forecasts/<tag>.json.gz;
  2. adds real-time METAR (Iowa Environmental Mesonet) for the 43 stations to state/obs/metar_<YYYYMM>.json;
  3. adds OpenAQ hourly PM2.5 from reference monitors near each city and one CAMS PM2.5 forecast fetch (Open-Meteo);
  4. scores everything by the registered rules and writes site/india_live.json for paradoxailab.com/live.

A failing source never stops the others; the feed's `status` says what worked. No key is printed.
  python build_feed.py --state <india-live checkout> --wxlog <wx-live-log clone with history>
  python build_feed.py --selftest
"""
import argparse, datetime as dt, gzip, io, csv, json, os, re, subprocess, sys, time, urllib.parse, urllib.request
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CITIES = os.path.join(HERE, "cities.json")
REPO = os.environ.get("GITHUB_REPOSITORY", "paradoxailab/paradox-world-model")
IEM = "https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py"
OPENAQ = "https://api.openaq.org/v3"
CAMS = "https://air-quality-api.open-meteo.com/v1/air-quality"
UA = {"User-Agent": "ParadoxAI-Lab live board (contact.paradoxailab@gmail.com)"}
FIRST = np.datetime64("2026-12-03T00", "h")                      # first live forecast (PREREG_WX live addendum)
SYSTEMS = ["ifs", "gfs", "aifs"]
VARS = ["T", "Td", "WS"]
A_COL = {"T": 0, "Td": 1, "WD": 2, "WS": 3, "SLP": 4, "P6": 5}    # Atlas median columns
N_COL = {"T": 0, "Td": 1, "WS": 2, "WD": 3}                        # stored NWP columns (fetch order T, Td, WS, WD, SLP, P)
KEEP_LEAD, KEEP_STEP = 60, 72                                     # archive: enough for day 2 after a late issue
IST = np.timedelta64(330, "m")
STATUS = {}


# ---------------------------------------------------------------- helpers
def now_utc():
    return np.datetime64(dt.datetime.now(dt.timezone.utc).replace(tzinfo=None), "m")


def minutes(t):
    return int(np.datetime64(t, "m").astype(np.int64))


def hkey(t):
    return str(np.datetime64(t, "h"))                             # '2026-12-12T05'


def get(url, headers=None, tries=4, timeout=120, raw=False):
    err = None
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={**UA, **(headers or {})}), timeout=timeout) as r:
                b = r.read()
                return b if raw else b.decode("utf-8", "replace")
        except Exception as e:
            err = e
            time.sleep((20 + 20 * k) if "429" in str(e) else (3 + 5 * k))
    raise RuntimeError(re.sub(r"(key|token)=[^&\s]+", r"\1=***", str(err)))


def jload(path, default):
    if not os.path.exists(path):
        return default
    op = gzip.open if path.endswith(".gz") else open
    with op(path, "rt") as f:
        return json.load(f)


def jsave(path, obj, gz=False):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    op = gzip.open if gz else open
    with op(path, "wt") as f:
        json.dump(obj, f, separators=(",", ":"))


def r1(a, d=1):
    """float array -> list with None for missing, rounded."""
    a = np.asarray(a, np.float64)
    return [None if not np.isfinite(x) else round(float(x), d) for x in a]


def arr(lst):
    return np.array([np.nan if x is None else x for x in lst], np.float64)


# ---------------------------------------------------------------- 1. forecasts
def release_assets(token):
    h = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"} if token else {}
    j = json.loads(get(f"https://api.github.com/repos/{REPO}/releases/tags/wx-live", h))
    return {a["name"]: a["id"] for a in j["assets"] if re.fullmatch(r"forecast_\d{8}T\d{2}\.npz", a["name"])}


def download_asset(aid, token, path):
    h = {"Accept": "application/octet-stream"}
    if token:
        h["Authorization"] = f"Bearer {token}"
    with open(path, "wb") as f:
        f.write(get(f"https://api.github.com/repos/{REPO}/releases/assets/{aid}", h, raw=True, timeout=600))


def issue_time(wxlog, tag):
    """Commit time (UTC) of the first commit that added manifests/manifest_<tag>.json on wx-live-log."""
    out = subprocess.run(["git", "-C", wxlog, "log", "--diff-filter=A", "--format=%cI", "--",
                          f"manifests/manifest_{tag}.json"], capture_output=True, text=True).stdout.split()
    if not out:
        return None, None
    t = dt.datetime.fromisoformat(out[-1]).astimezone(dt.timezone.utc).replace(tzinfo=None)
    man = json.load(open(os.path.join(wxlog, "manifests", f"manifest_{tag}.json")))
    return np.datetime64(t, "m"), man


def extract(npz, cities, keep_all=False):
    z = np.load(npz)
    meta = json.loads(str(z["meta"]))
    ids = {s: i for i, s in enumerate(z["stations"].tolist())}
    leads, steps = z["leads"].astype(int), z["steps"].astype(int)
    la = leads <= KEEP_LEAD if not keep_all else np.ones(len(leads), bool)
    sa = steps <= KEEP_STEP if not keep_all else np.ones(len(steps), bool)
    out = dict(start=meta["start"], run=meta["run"], leads=leads[la].tolist(), steps=steps[sa].tolist(), cities={})
    vars_a = VARS + (["WD", "P6"] if keep_all else [])
    for c in cities:
        i = ids[c["station"]]
        med = z["median"][i].astype(np.float32)
        d = {"atlas": {v: r1(med[la, A_COL[v]], 2) for v in vars_a}}
        if keep_all:
            d["atlas"]["P6q90"] = r1(z["p6_q90"][i][la].astype(np.float32), 2)
        for k, s in enumerate(SYSTEMS):
            d[s] = {v: r1(z["nwp"][k, sa, i, N_COL[v]].astype(np.float32), 2) for v in VARS}
        out["cities"][c["icao"]] = d
    return out


def update_forecasts(state, wxlog, cities, token, tmp):
    fdir = os.path.join(state, "forecasts")
    os.makedirs(fdir, exist_ok=True)
    have = {f.split(".")[0] for f in os.listdir(fdir)}
    assets = release_assets(token)
    tags = sorted(n[9:20] for n in assets)
    new, latest = 0, None
    for tag in tags:
        issue, man = issue_time(wxlog, tag)
        if issue is None:
            continue                                               # not committed (yet): never scored
        latest = tag
        if tag in have:
            continue
        p = os.path.join(tmp, f"forecast_{tag}.npz")
        download_asset(assets[f"forecast_{tag}.npz"], token, p)
        import hashlib
        h = hashlib.sha256(open(p, "rb").read()).hexdigest()
        if h != man.get("sha256"):
            STATUS.setdefault("warnings", []).append(f"{tag}: SHA-256 differs from its manifest, skipped")
            os.remove(p); continue
        d = extract(p, cities)
        d.update(issue=str(issue), sha256=h, model_sha256=man.get("model_sha256"))
        jsave(os.path.join(fdir, f"{tag}.json.gz"), d, gz=True)
        if True:                                                   # sorted order: the newest written last wins
            full = extract(p, cities, keep_all=True)
            full.update(issue=str(issue), sha256=h, model_sha256=man.get("model_sha256"), tag=tag)
            jsave(os.path.join(state, "latest_forecast.json.gz"), full, gz=True)
        os.remove(p); new += 1
    return new, latest


# ---------------------------------------------------------------- 2. METAR
def parse_metar(text, obs):
    """IEM CSV -> obs[icao][hour] = [T, Td, WS] (nearest report to the top of the hour within 30 min)."""
    best = {}
    for r in csv.DictReader(io.StringIO(text)):
        sid = r.get("station")
        try:
            tm = np.datetime64(r["valid"].replace(" ", "T"), "m")
        except (ValueError, KeyError, TypeError):
            continue
        h = (tm + np.timedelta64(30, "m")).astype("datetime64[h]")
        off = abs(int((tm - h.astype("datetime64[m]")) / np.timedelta64(1, "m")))
        if off > 30:
            continue
        def num(x):
            try:
                return float(x) if x not in ("", "M", None) else np.nan
            except ValueError:
                return np.nan
        T, Td, ff = (num(r.get("tmpf")) - 32) / 1.8, (num(r.get("dwpf")) - 32) / 1.8, num(r.get("sknt")) * 0.514444
        T = T if -40 <= T <= 55 else np.nan
        Td = Td if (-50 <= Td <= 40 and not (np.isfinite(T) and Td > T + 0.5)) else np.nan
        ff = ff if 0 <= ff <= 60 else np.nan
        k = (sid, hkey(h))
        for j, v in enumerate((T, Td, ff)):
            if np.isfinite(v) and off < best.get(k + (j,), (99,))[0]:
                best[k + (j,)] = (off, v)
    n = 0
    for (sid, hk, j), (off, v) in best.items():
        rec = obs.setdefault(sid, {}).setdefault(hk, [None, None, None])
        rec[j] = round(v, 2); n += 1
    return n


def obs_load(state, months):
    obs = {}
    for m in months:
        for sid, d in jload(os.path.join(state, "obs", f"metar_{m}.json"), {}).items():
            obs.setdefault(sid, {}).update(d)
    return obs


def obs_save(state, obs):
    by = {}
    for sid, d in obs.items():
        for hk, v in d.items():
            by.setdefault(hk[:7].replace("-", ""), {}).setdefault(sid, {})[hk] = v
    for m, d in by.items():
        jsave(os.path.join(state, "obs", f"metar_{m}.json"), d)


def months_between(a, b):
    m, out = np.datetime64(a, "M"), []
    while m <= np.datetime64(b, "M"):
        out.append(str(m).replace("-", "")); m += 1
    return out


def update_metar(state, cities, obs):
    now = now_utc()
    have = [max(d) for d in obs.values() if d]
    t0 = (np.datetime64(min(have), "m") - np.timedelta64(6, "h")) if len(have) == len(cities) else FIRST - np.timedelta64(2, "D")
    t0 = max(t0, now - np.timedelta64(20, "D"))
    f = lambda t: str(np.datetime64(t, "m")) + "Z"
    q = (f"{IEM}?" + "&".join(f"station={c['icao']}" for c in cities)
         + f"&data=tmpf&data=dwpf&data=sknt&tz=Etc/UTC&format=onlycomma&latlon=no&missing=empty"
         f"&report_type=3&report_type=4&sts={f(t0 - np.timedelta64(30, 'm'))}&ets={f(now)}")
    return parse_metar(get(q, timeout=300), obs)


# ---------------------------------------------------------------- 3. air quality
def openaq_json(path, key):
    return json.loads(get(OPENAQ + path, {"X-API-Key": key}, tries=3, timeout=60))


def update_monitors(state, cities, key):
    p = os.path.join(state, "aq", "monitors.json")
    mon = jload(p, {})
    found = sum(len(v) for k, v in mon.items() if k != "_made")
    if found and (np.datetime64(mon.get("_made", "2000-01-01T00:00"), "m") > now_utc() - np.timedelta64(7, "D")):
        return mon
    recent = now_utc() - np.timedelta64(7, "D")
    out = {"_made": str(now_utc())}
    for c in cities:
        try:
            res, page = [], 1
            while page <= 3:                                       # same query as the Delhi live log (works there)
                r = openaq_json(f"/locations?coordinates={c['lat']},{c['lon']}&radius=20000&limit=100&page={page}", key)["results"]
                res += r; page += 1
                if len(r) < 100:
                    break
                time.sleep(1.1)
            raw = STATUS.setdefault("openaq_locations_raw", {}); raw[c["city"]] = len(res)
        except Exception as e:
            STATUS.setdefault("warnings", []).append(f"OpenAQ locations {c['city']}: {str(e)[:120]}")
            out[c["city"]] = mon.get(c["city"], []); continue
        if c["city"] == "Delhi":                                   # one raw record kept, to see the live shape
            jsave(os.path.join(state, "aq", "locations_sample.json"), res[:2])
        keep, why = [], {}
        for L in res:
            dl = L.get("datetime_last", L.get("datetimeLast"))
            last = dl.get("utc") if isinstance(dl, dict) else dl
            mon_flag = L.get("is_monitor", L.get("isMonitor"))
            try:
                fresh = bool(last) and np.datetime64(str(last)[:16], "m") >= recent
            except ValueError:
                fresh = False
            if mon_flag is False or not fresh:
                why["not monitor" if mon_flag is False else "not reporting in 7 days"] = why.get(
                    "not monitor" if mon_flag is False else "not reporting in 7 days", 0) + 1
                continue
            for s in L.get("sensors", []):
                pn = s.get("parameter", {}) or {}
                if pn.get("name") == "pm25" or pn.get("id") == 2:
                    keep.append(dict(sensor=s["id"], location=L["id"], name=L.get("name"),
                                     provider=(L.get("provider") or {}).get("name"), km=round((L.get("distance") or 0) / 1000, 1)))
                    break
        out[c["city"]] = sorted(keep, key=lambda x: x["km"])[:6]
        STATUS.setdefault("openaq_dropped", {})[c["city"]] = why
        time.sleep(1.1)
    jsave(p, out)
    return out


def update_aq_obs(state, cities, mon, key, aq):
    now = now_utc()
    n = 0
    for c in cities:
        for m in mon.get(c["city"], []):
            sid = str(m["sensor"])
            have = aq.setdefault(c["city"], {}).setdefault(sid, {})
            t0 = (np.datetime64(max(have), "h") - np.timedelta64(6, "h")) if have else FIRST - np.timedelta64(3, "D")
            t0 = max(t0, (now - np.timedelta64(20, "D")).astype("datetime64[h]"))
            try:
                q = urllib.parse.urlencode(dict(datetime_from=str(t0) + ":00:00Z", datetime_to=str(now) + ":00Z", limit=1000))
                res = openaq_json(f"/sensors/{sid}/hours?{q}", key)["results"]
            except Exception as e:
                STATUS.setdefault("warnings", []).append(f"OpenAQ hours {c['city']}/{sid}: {str(e)[:100]}")
                continue
            for r in res:
                try:
                    t = r["period"]["datetimeFrom"]["utc"][:13]
                    v = float(r["value"])
                except (KeyError, TypeError, ValueError):
                    continue
                if 0 <= v <= 1000:
                    have[t] = round(v, 1); n += 1
            time.sleep(1.1)
    return n


def fetch_cams(state, cities):
    q = dict(latitude=",".join(str(c["lat"]) for c in cities), longitude=",".join(str(c["lon"]) for c in cities),
             hourly="pm2_5", timezone="GMT", past_days=1, forecast_days=4, domains="cams_global")
    j = json.loads(get(CAMS + "?" + urllib.parse.urlencode(q), timeout=120))
    j = j if isinstance(j, list) else [j]
    now = now_utc()
    d = {"fetched": str(now), "cities": {}}
    for c, r in zip(cities, j):
        h = r["hourly"]
        d["cities"][c["city"]] = {"t0": h["time"][0][:13], "pm25": r1(arr(h["pm2_5"]), 1)}
    jsave(os.path.join(state, "aq", "cams", str(now)[:13].replace("-", "").replace(":", "") + ".json.gz"), d, gz=True)
    return d


# ---------------------------------------------------------------- 4. scoring
def boot(days, a, b, n=2000, seed=0):
    """Bootstrap over issue days: 95% interval of mean(a) - mean(b)."""
    u, inv = np.unique(days, return_inverse=True)
    if len(u) < 3:
        return None, None
    sa, sb, cnt = np.bincount(inv, a), np.bincount(inv, b), np.bincount(inv)
    rng = np.random.default_rng(seed)
    k = rng.integers(0, len(u), (n, len(u)))
    d = sa[k].sum(1) / cnt[k].sum(1) - sb[k].sum(1) / cnt[k].sum(1)
    return float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))


def verdict(lo, hi):
    if lo is None:
        return "too few days"
    return "Atlas-WX lower" if hi < 0 else ("opponent lower" if lo > 0 else "too close to call")


def weather_pairs(state, cities, obs):
    """-> list of rows (issue_day, city, var, day, opp, |atlas err|, |opp err|, valid hour)."""
    fdir = os.path.join(state, "forecasts")
    tags = sorted(f.split(".")[0] for f in os.listdir(fdir)) if os.path.isdir(fdir) else []
    rows, ifs_err = [], {}                                         # ifs_err[(icao, hour-of-day)] = [(valid, err)]
    F = [jload(os.path.join(fdir, f"{t}.json.gz"), None) for t in tags]
    # IFS errors at every stored step (for the trailing bias), from every forecast
    for f in F:
        run = np.datetime64(f["run"], "h")
        for c in cities:
            o = obs.get(c["icao"], {})
            for j, v in enumerate(VARS):
                x = arr(f["cities"][c["icao"]]["ifs"][v])
                for s, xv in zip(f["steps"], x):
                    t = run + np.timedelta64(s, "h"); ov = o.get(hkey(t), [None] * 3)[j]
                    if np.isfinite(xv) and ov is not None:
                        ifs_err.setdefault((c["icao"], v, int(str(t)[11:13])), []).append((minutes(t), xv - ov))
    B = {}                                                         # sorted times + cumulative sums for fast windows
    for k, lst in ifs_err.items():
        lst.sort(); tm = np.array([x[0] for x in lst]); er = np.array([x[1] for x in lst])
        B[k] = (tm, np.r_[0, np.cumsum(er)])
    for f in F:
        issue = np.datetime64(f["issue"], "m"); start = np.datetime64(f["start"], "h"); run = np.datetime64(f["run"], "h")
        iday = str((issue + IST).astype("datetime64[D]"))
        for c in cities:
            cd = f["cities"][c["icao"]]; o = obs.get(c["icao"], {})
            for j, v in enumerate(VARS):
                A = {start + np.timedelta64(l, "h"): x for l, x in zip(f["leads"], arr(cd["atlas"][v]))}
                N = {s: {run + np.timedelta64(st, "h"): x for st, x in zip(f["steps"], arr(cd[s][v]))} for s in SYSTEMS}
                for t, a in A.items():
                    if not np.isfinite(a):
                        continue
                    lead_min = (t.astype("datetime64[m]") - issue) / np.timedelta64(1, "m")
                    if not (0 < lead_min <= 48 * 60):
                        continue
                    day = 1 if lead_min <= 24 * 60 else 2
                    ov = o.get(hkey(t), [None] * 3)[j]
                    if ov is None:
                        continue
                    ea = abs(a - ov)
                    for s in SYSTEMS:
                        x = N[s].get(t, np.nan)
                        if np.isfinite(x):
                            rows.append((iday, c["city"], v, day, s, ea, abs(x - ov), hkey(t)))
                    x = N["ifs"].get(t, np.nan)
                    if np.isfinite(x):                                 # bias-corrected IFS
                        bk = B.get((c["icao"], v, int(str(t)[11:13])))
                        if bk is not None:
                            i0, i1 = np.searchsorted(bk[0], [minutes(issue) - 30 * 1440, minutes(issue)], side="left")
                            if i1 - i0 >= 10:
                                bias = (bk[1][i1] - bk[1][i0]) / (i1 - i0)
                                rows.append((iday, c["city"], v, day, "ifs_bc", ea, abs(x - bias - ov), hkey(t)))
                    p = o.get(hkey(t - np.timedelta64(24, "h")), [None] * 3)[j]
                    if p is not None and np.isfinite(x):
                        rows.append((iday, c["city"], v, day, "persistence", ea, abs(p - ov), hkey(t)))
    return rows, len(F)


OPP_NAMES = {"ifs": "ECMWF IFS (raw)", "ifs_bc": "ECMWF IFS, bias-corrected", "gfs": "NOAA GFS (raw)",
             "aifs": "ECMWF AIFS (raw)", "persistence": "Persistence (same hour yesterday)"}


def summarise(rows, since_day):
    out = []
    R = [r for r in rows if r[0] >= since_day]
    for v in VARS:
        for day in (1, 2):
            for o in OPP_NAMES:
                sel = [r for r in R if r[2] == v and r[3] == day and r[4] == o]
                if not sel:
                    out.append(dict(var=v, day=day, opp=o, n=0)); continue
                d = np.array([r[0] for r in sel]); a = np.array([r[5] for r in sel]); b = np.array([r[6] for r in sel])
                lo, hi = boot(d, a, b)
                out.append(dict(var=v, day=day, opp=o, n=len(sel), days=int(len(np.unique(d))), atlas=round(float(a.mean()), 3),
                                other=round(float(b.mean()), 3), diff=round(float(a.mean() - b.mean()), 3),
                                lo=None if lo is None else round(lo, 3), hi=None if hi is None else round(hi, 3),
                                verdict=verdict(lo, hi)))
    return out


def per_city(rows, since_day):
    out = {}
    for r in rows:
        if r[0] < since_day or r[2] != "T" or r[3] != 1:
            continue
        d = out.setdefault(r[1], {}).setdefault(r[4], [0, 0.0, 0.0])
        d[0] += 1; d[1] += r[5]; d[2] += r[6]
    return {c: {o: dict(n=v[0], atlas=round(v[1] / v[0], 2), other=round(v[2] / v[0], 2)) for o, v in d.items()}
            for c, d in out.items()}


def trend(rows):
    out = {}
    for r in rows:
        if r[2] != "T" or r[3] != 1:
            continue
        d = out.setdefault(r[0], {}).setdefault(r[4], [0, 0.0, 0.0])
        d[0] += 1; d[1] += r[5]; d[2] += r[6]
    days = sorted(out)
    return dict(days=days, series={o: dict(atlas=[round(out[d][o][1] / out[d][o][0], 3) if o in out[d] else None for d in days],
                                           other=[round(out[d][o][2] / out[d][o][0], 3) if o in out[d] else None for d in days])
                                   for o in OPP_NAMES})


def city_hourly(aq_city):
    """{sensor: {hour: v}} -> {hour: city mean}"""
    acc = {}
    for d in aq_city.values():
        for h, v in d.items():
            acc.setdefault(h, []).append(v)
    return {h: float(np.mean(v)) for h, v in acc.items()}


def ist_day(hk):
    return str((np.datetime64(hk, "m") + IST).astype("datetime64[D]"))


def atlas_issues(state):
    """[(commit time UTC, file)] of Atlas PM2.5 forecasts, from aq/atlas/issued.json (commit times of their files on
    india-live); a file with no recorded commit time is not counted as issued (PREREG_INDIA_LIVE addendum 1)."""
    adir = os.path.join(state, "aq", "atlas")
    idx = jload(os.path.join(adir, "issued.json"), {})
    out = []
    for f, t in idx.items():
        if os.path.exists(os.path.join(adir, f)):
            out.append((np.datetime64(t[:16], "m"), f))
    return sorted(out)


def atlas_day(state, A, city, D):
    """Mean of the last Atlas issue before 00:00 IST on D (within 24 h) over D's hours, or NaN."""
    midnight = np.datetime64(D + "T00:00", "m") - IST
    cand = [(t, f) for t, f in A if midnight - np.timedelta64(24, "h") <= t < midnight]
    if not cand:
        return np.nan
    cd = jload(os.path.join(state, "aq", "atlas", cand[-1][1]), {}).get("cities", {}).get(city)
    if not cd:
        return np.nan
    t0 = np.datetime64(cd.get("t0") or jload(os.path.join(state, "aq", "atlas", cand[-1][1]), {})["t0"], "h")
    x = arr(cd["pm25"])
    v = [x[k] for k in range(len(x)) if ist_day(hkey(t0 + np.timedelta64(k, "h"))) == D and np.isfinite(x[k])]
    return float(np.mean(v)) if len(v) >= 18 else np.nan


def aq_scores(state, cities, aq):
    A = atlas_issues(state)
    cdir = os.path.join(state, "aq", "cams")
    fetches = sorted(f for f in os.listdir(cdir)) if os.path.isdir(cdir) else []
    F = [(np.datetime64(f[:4] + "-" + f[4:6] + "-" + f[6:8] + "T" + f[9:11], "h"), f) for f in fetches]
    rows = []
    for c in cities:
        hourly = city_hourly(aq.get(c["city"], {}))
        days = {}
        for h, v in hourly.items():
            days.setdefault(ist_day(h), []).append(v)
        obs_day = {d: float(np.mean(v)) for d, v in days.items() if len(v) >= 18}
        for D, ov in obs_day.items():
            midnight = np.datetime64(D + "T00:00", "m") - IST                      # 00:00 IST on D, in UTC
            cand = [(t, f) for t, f in F if t.astype("datetime64[m]") < midnight and t.astype("datetime64[m]") >= midnight - np.timedelta64(24, "h")]
            if not cand:
                continue
            t, f = cand[-1]
            cd = jload(os.path.join(cdir, f), {})["cities"].get(c["city"])
            if not cd:
                continue
            t0 = np.datetime64(cd["t0"], "h"); x = arr(cd["pm25"])
            fc = [x[k] for k in range(len(x)) if ist_day(hkey(t0 + np.timedelta64(k, "h"))) == D and np.isfinite(x[k])]
            if len(fc) < 18:
                continue
            past = sorted((h, v) for h, v in hourly.items() if np.datetime64(h, "h") < t)[-24:]
            pers = float(np.mean([v for _, v in past])) if len(past) >= 12 else np.nan
            rows.append((D, c["city"], ov, float(np.mean(fc)), pers, atlas_day(state, A, c["city"], D)))
    return rows


def aq_summary(rows, since_day):
    R = [r for r in rows if r[0] >= since_day]
    out = {}
    if not R:
        return dict(n=0)
    d = np.array([r[0] for r in R]); o = np.array([r[2] for r in R]); c = np.array([r[3] for r in R]); p = np.array([r[4] for r in R])
    out["n"] = len(R); out["days"] = int(len(np.unique(d)))
    out["cams_mae"] = round(float(np.abs(c - o).mean()), 1)
    k = np.isfinite(p)
    if k.any():
        out["persistence_mae"] = round(float(np.abs(p[k] - o[k]).mean()), 1)
        lo, hi = boot(d[k], np.abs(c[k] - o[k]), np.abs(p[k] - o[k]))
        out["cams_minus_persistence"] = round(float(np.abs(c[k] - o[k]).mean() - np.abs(p[k] - o[k]).mean()), 1)
        out["lo"], out["hi"] = (None if lo is None else round(lo, 1)), (None if hi is None else round(hi, 1))
        out["verdict"] = ("too few days" if lo is None else "CAMS lower" if hi < 0 else "persistence lower" if lo > 0
                          else "too close to call")
    at = np.array([r[5] if len(r) > 5 else np.nan for r in R])
    ka = np.isfinite(at)
    out["atlas_n"] = int(ka.sum())
    if ka.any():                                                     # Atlas on its own city-days, paired (addendum 1)
        out["atlas_days"] = int(len(np.unique(d[ka])))
        out["atlas_mae"] = round(float(np.abs(at[ka] - o[ka]).mean()), 1)
        for name, other in (("cams", c), ("persistence", p)):
            kk = ka & np.isfinite(other)
            if not kk.any():
                continue
            ea, eo = np.abs(at[kk] - o[kk]), np.abs(other[kk] - o[kk])
            lo2, hi2 = boot(d[kk], ea, eo)
            out[f"atlas_vs_{name}"] = dict(n=int(kk.sum()), atlas=round(float(ea.mean()), 1), other=round(float(eo.mean()), 1),
                                           diff=round(float(ea.mean() - eo.mean()), 1),
                                           lo=None if lo2 is None else round(lo2, 1), hi=None if hi2 is None else round(hi2, 1),
                                           verdict="too few days" if lo2 is None else "Atlas lower" if hi2 < 0 else
                                           f"{'CAMS' if name == 'cams' else 'persistence'} lower" if lo2 > 0 else "too close to call")
    return out


# ---------------------------------------------------------------- 5. the page feed
def build_site(state, cities, obs, aq, rows, nfc, aqrows, cams_latest):
    now = now_utc()
    today = str((now + IST).astype("datetime64[D]"))
    last30 = str((now + IST).astype("datetime64[D]") - np.timedelta64(29, "D"))
    lf = jload(os.path.join(state, "latest_forecast.json.gz"), None)
    W = dict(n_forecasts=nfc, first_issue=None, latest=None, cities=[])
    if lf:
        W["latest"] = dict(tag=lf["tag"], start=lf["start"], run=lf["run"], issue=lf["issue"], sha256=lf["sha256"],
                           model_sha256=lf["model_sha256"])
        start, run = np.datetime64(lf["start"], "h"), np.datetime64(lf["run"], "h")
        li = [k for k, l in enumerate(lf["leads"]) if l <= 72]
        si = [k for k, s in enumerate(lf["steps"]) if 0 <= (run + np.timedelta64(s, "h") - start) / np.timedelta64(1, "h") <= 72]
    pc_all, pc_30 = per_city(rows, "0000"), per_city(rows, last30)
    for c in cities:
        e = dict(city=c["city"], state=c["state"], station=c["station_name"], icao=c["icao"], lat=c["lat"], lon=c["lon"])
        if lf:
            cd = lf["cities"][c["icao"]]
            e["fc"] = dict(leads=[lf["leads"][k] for k in li], **{v: [cd["atlas"][v][k] for k in li] for v in ["T", "Td", "WS", "WD", "P6", "P6q90"]},
                           nwp_off=[int((run + np.timedelta64(lf["steps"][k], "h") - start) / np.timedelta64(1, "h")) for k in si],
                           **{s: [cd[s]["T"][k] for k in si] for s in SYSTEMS})
        o = obs.get(c["icao"], {})
        hrs = [hkey(now.astype("datetime64[h]") - np.timedelta64(k, "h")) for k in range(72, -1, -1)]
        e["obs"] = dict(t0=hrs[0], T=[o.get(h, [None] * 3)[0] for h in hrs], Td=[o.get(h, [None] * 3)[1] for h in hrs],
                        WS=[o.get(h, [None] * 3)[2] for h in hrs])
        e["score_30d"], e["score_all"] = pc_30.get(c["city"], {}), pc_all.get(c["city"], {})
        W["cities"].append(e)
    W["board_30d"], W["board_all"], W["trend"] = summarise(rows, last30), summarise(rows, "0000"), trend(rows)
    W["window_30d_from"] = last30
    fdir = os.path.join(state, "forecasts")
    if os.path.isdir(fdir) and os.listdir(fdir):
        W["first_issue"] = jload(os.path.join(fdir, sorted(os.listdir(fdir))[0]), {}).get("issue")
    AI = atlas_issues(state)
    atlas_latest = jload(os.path.join(state, "aq", "atlas", AI[-1][1]), None) if AI else None
    A = dict(cities=[], board_30d=aq_summary(aqrows, last30), board_all=aq_summary(aqrows, "0000"),
             atlas=(dict(model="Atlas-Earth-10M (v1)", sha256=atlas_latest.get("model_sha256"), issued=atlas_latest.get("issued_utc"),
                         committed=str(AI[-1][0]) + "Z", first_committed=str(AI[0][0]) + "Z", forecasts=len(AI),
                         monitors=atlas_latest.get("monitors"), inputs_present=atlas_latest.get("inputs_present"))
                    if atlas_latest else "not running yet: Atlas PM2.5 joins this board from its first forecast "
                                         "(PREREG_INDIA_LIVE.md addendum 1)"))
    mon = jload(os.path.join(state, "aq", "monitors.json"), {})
    for c in cities:
        hourly = city_hourly(aq.get(c["city"], {}))
        hrs = [hkey(now.astype("datetime64[h]") - np.timedelta64(k, "h")) for k in range(72, -1, -1)]
        e = dict(city=c["city"], monitors=[dict(name=m["name"], km=m["km"], provider=m.get("provider")) for m in mon.get(c["city"], [])],
                 obs=dict(t0=hrs[0], pm25=r1([hourly.get(h, np.nan) for h in hrs], 1)))
        if cams_latest and c["city"] in cams_latest["cities"]:
            cc = cams_latest["cities"][c["city"]]
            e["cams"] = dict(fetched=cams_latest["fetched"], t0=cc["t0"], pm25=cc["pm25"])
        if atlas_latest and c["city"] in atlas_latest["cities"]:
            ac = atlas_latest["cities"][c["city"]]
            e["atlas"] = dict(issued=atlas_latest.get("issued_utc"), t0=ac.get("t0") or atlas_latest.get("t0"), pm25=ac["pm25"],
                              p10=ac.get("p10"), p90=ac.get("p90"), monitors=len(ac.get("sites", [])))
        days = [r for r in aqrows if r[1] == c["city"]][-14:]
        e["daily"] = [dict(day=r[0], obs=round(r[2], 1), cams=round(r[3], 1), persistence=None if not np.isfinite(r[4]) else round(r[4], 1),
                           atlas=None if len(r) < 6 or not np.isfinite(r[5]) else round(r[5], 1)) for r in days]
        A["cities"].append(e)
    feed = dict(generated_utc=str(now) + "Z", prereg=f"https://github.com/{REPO}/blob/main/atlas/PREREG_INDIA_LIVE.md",
                data=f"https://github.com/{REPO}/tree/india-live", status=STATUS, weather=W, air=A,
                opponents=OPP_NAMES)
    jsave(os.path.join(state, "site", "india_live.json"), feed)
    return feed


def run(a):
    cities = json.load(open(CITIES))
    state, tmp = a.state, a.tmp or os.path.join(a.state, "..", "tmp_wx")
    os.makedirs(tmp, exist_ok=True)
    now = now_utc()
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    try:
        new, latest = update_forecasts(state, a.wxlog, cities, token, tmp)
        STATUS["forecasts"] = dict(ok=True, new=new, latest=latest)
    except Exception as e:
        STATUS["forecasts"] = dict(ok=False, error=str(e)[:300])
    months = months_between(FIRST - np.timedelta64(3, "D"), now)
    obs = obs_load(state, months)
    if not a.no_fetch:
        try:
            STATUS["metar"] = dict(ok=True, values=update_metar(state, cities, obs))
            obs_save(state, obs)
        except Exception as e:
            STATUS["metar"] = dict(ok=False, error=str(e)[:300])
    aqp = os.path.join(state, "aq", "obs.json.gz")
    aq = jload(aqp, {})
    key = os.environ.get("OPENAQ_API_KEY", "")
    if not a.no_fetch and key:
        try:
            mon = update_monitors(state, cities, key)
            STATUS["openaq"] = dict(ok=True, values=update_aq_obs(state, cities, mon, key, aq),
                                    cities_with_monitors=sum(1 for c in cities if mon.get(c["city"])))
            jsave(aqp, aq, gz=True)
        except Exception as e:
            STATUS["openaq"] = dict(ok=False, error=str(e)[:300])
    elif not key:
        STATUS["openaq"] = dict(ok=False, error="OPENAQ_API_KEY not set")
    cams_latest = None
    if not a.no_fetch:
        try:
            cams_latest = fetch_cams(state, cities); STATUS["cams"] = dict(ok=True)
        except Exception as e:
            STATUS["cams"] = dict(ok=False, error=str(e)[:300])
    if cams_latest is None:
        cdir = os.path.join(state, "aq", "cams")
        if os.path.isdir(cdir) and os.listdir(cdir):
            cams_latest = jload(os.path.join(cdir, sorted(os.listdir(cdir))[-1]), None)
    rows, nfc = weather_pairs(state, cities, obs)
    aqrows = aq_scores(state, cities, aq)
    feed = build_site(state, cities, obs, aq, rows, nfc, aqrows, cams_latest)
    print(json.dumps(STATUS), flush=True)
    print(f"forecasts {nfc}, weather pairs {len(rows)}, aq days {len(aqrows)}, feed {os.path.getsize(os.path.join(state, 'site', 'india_live.json')) // 1024} KB")
    return feed


def selftest(a):
    """Offline: synthetic forecast file and METAR for 3 cities, checks extraction, pairing, issue rule and the feed."""
    import tempfile, shutil
    global CITIES
    d = tempfile.mkdtemp()
    cities = json.load(open(CITIES))[:3]
    CITIES = os.path.join(d, "c.json"); json.dump(cities, open(CITIES, "w"))
    st = os.path.join(d, "state"); os.makedirs(os.path.join(st, "forecasts"))
    rng = np.random.default_rng(0)
    truth = lambda t: 15 + 8 * np.sin((t.astype("datetime64[h]").astype(int) % 24) / 24 * 2 * np.pi)
    obs = {}
    for k in range(10):
        start = FIRST + np.timedelta64(12 * k, "h"); run = start - np.timedelta64(12, "h")
        leads = np.r_[np.arange(1, 49), np.arange(51, 169, 3)]; steps = np.arange(0, 157, 3)
        A = np.array([[truth(start + np.timedelta64(int(l), "h")) + rng.normal(0, 1) for l in leads] for _ in cities])
        N = np.array([[truth(run + np.timedelta64(int(s), "h")) + 2 + rng.normal(0, 1) for s in steps] for _ in cities])
        f = dict(start=str(start), run=str(run), leads=leads[leads <= KEEP_LEAD].tolist(), steps=steps[steps <= KEEP_STEP].tolist(),
                 issue=str(start.astype("datetime64[m]") + np.timedelta64(300, "m")), cities={})
        for i, c in enumerate(cities):
            av = r1(A[i][leads <= KEEP_LEAD], 2); nv = r1(N[i][steps <= KEEP_STEP], 2)
            f["cities"][c["icao"]] = dict(atlas={"T": av, "Td": av, "WS": av}, **{s: {"T": nv, "Td": nv, "WS": nv} for s in SYSTEMS})
        jsave(os.path.join(st, "forecasts", str(start).replace("-", "")[:11] + ".json.gz"), f, gz=True)
    lines = ["station,valid,tmpf,dwpf,sknt"]
    for c in cities:
        t = FIRST - np.timedelta64(2, "D")
        while t < FIRST + np.timedelta64(8, "D"):
            v = truth(t); lines.append(f"{c['icao']},{str(t.astype('datetime64[m]')).replace('T', ' ')},{v * 1.8 + 32:.2f},{v * 1.8 + 32:.2f},2")
            t += np.timedelta64(1, "h")
    n = parse_metar("\n".join(lines), obs)
    rows, nfc = weather_pairs(st, cities, obs)
    assert nfc == 10 and rows, (nfc, len(rows))
    assert all(r[3] in (1, 2) for r in rows)
    S = summarise(rows, "0000")
    t1 = [s for s in S if s["var"] == "T" and s["day"] == 1 and s["opp"] == "ifs"][0]
    assert t1["atlas"] < t1["other"] and t1["verdict"] == "Atlas-WX lower", t1
    bc = [s for s in S if s["var"] == "T" and s["day"] == 1 and s["opp"] == "ifs_bc"][0]
    assert bc["n"] > 0 and bc["other"] < t1["other"], bc                # bias correction removes the +2 bias
    feed = build_site(st, cities, obs, {}, rows, nfc, [], None)
    json.dumps(feed)
    print(f"selftest OK: metar values {n}, pairs {len(rows)}; day-1 T vs IFS {t1['atlas']} vs {t1['other']}; "
          f"vs bias-corrected IFS {bc['atlas']} vs {bc['other']} ({bc['verdict']})")
    shutil.rmtree(d)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--state"); ap.add_argument("--wxlog"); ap.add_argument("--tmp", default="")
    ap.add_argument("--no-fetch", action="store_true", help="no METAR / OpenAQ / CAMS requests (forecasts still update)")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    selftest(a) if a.selftest else run(a)

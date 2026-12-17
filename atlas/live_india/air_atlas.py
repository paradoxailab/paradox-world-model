"""Daily Atlas PM2.5 forecast for India Live (atlas/PREREG_INDIA_LIVE.md, addendum 1).

Atlas-Earth-10M (v1, frozen, SHA-256 checked) forecasts the next 72 hours of PM2.5, NO2 and O3 at each of its Indian
training monitors within 20 km of an India Live city, from the last 72 hours at that monitor and its 7 nearest training
monitors, fetched live from the OpenAQ API. City forecast = hourly mean of those monitors' medians.

  python air_atlas.py --state <india-live checkout> --ckpt earth10m_best.pt     # needs OPENAQ_API_KEY
  python air_atlas.py --selftest                                               # synthetic checkpoint and data
"""
import argparse, datetime as dt, gzip, hashlib, json, math, os, sys, time, urllib.parse

import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "earth"))
sys.path.insert(0, HERE)
import train_earth as T                                         # noqa: E402  (model code, ELEMENTS, neighbours, geometry)
import build_feed as BF                                         # noqa: E402  (fetch helpers, cities, jsave)

V1_SHA = "4eab8ad2ea8d444fbe5ceb8ac34e03021c0de4ee6c4edb18d32145fb9161839b"
SITES = os.path.join(HERE, "air_sites_v1.json")
RADIUS_KM = 20.0
P_AQ = ["pm25", "no2", "o3"]
CONV = {("no2", "ppm"): 1880.0, ("no2", "ppb"): 1.88, ("o3", "ppm"): 1960.0, ("o3", "ppb"): 1.96}   # as in training
H2000 = np.datetime64("2000-01-01T00", "h")
STATUS = {}


def km(a, b, c, d):
    return 6371 * math.hypot(math.radians(c - a), math.radians(d - b) * math.cos(math.radians(a)))


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def load_model(path, check=True):
    if check:
        s = sha256(path)
        if s != V1_SHA:
            sys.exit(f"checkpoint SHA-256 {s} is not the registered {V1_SHA}; nothing issued")
    ck = torch.load(path, map_location="cpu", weights_only=False)
    names = ck["elements"]
    views = T.make_views(ck["d"], ck["heads"], ck["enc_depth"], ck["dyn_depth"], names)
    sc = ck["scalers"]["air"]
    mu = np.array(sc["mu"], np.float32).reshape(1, 1, -1); sd = np.array(sc["sd"], np.float32).reshape(1, 1, -1)

    class _E:                                                    # what set_bounds reads
        pass
    e = _E(); e.mu, e.sd = mu, sd
    T.set_bounds(views, {"air": e})
    views.load_state_dict(ck["sd"]); views.eval()
    return views["air"], mu[0, 0], sd[0, 0], dict(step=int(ck.get("step", -1)), elements=names)


def plan_sites(cities):
    S = json.load(open(SITES))
    lat, lon, ids, nin = np.array(S["lat"], float), np.array(S["lon"], float), S["ids"], S["india"]
    nb = T.neighbours(lat, lon, T.ELEMENTS["air"]["k"])
    centres, city_sites = [], {}
    for c in cities:
        near = [i for i in range(nin) if km(c["lat"], c["lon"], lat[i], lon[i]) <= RADIUS_KM]
        if near:
            city_sites[c["city"]] = near
            centres += near
    centres = sorted(set(centres))
    need = sorted({int(j) for i in centres for j in nb[i]})
    return dict(lat=lat, lon=lon, ids=ids, nb=nb, centres=centres, need=need, city_sites=city_sites)


# ---------------------------------------------------------------- OpenAQ
def sensors_for(state, locids, key):
    p = os.path.join(state, "aq", "atlas_sensors.json")
    cache = BF.jload(p, {})
    fresh = cache.get("_made") and np.datetime64(cache["_made"], "m") > BF.now_utc() - np.timedelta64(7, "D")
    out = {"_made": cache.get("_made") if fresh else str(BF.now_utc())}
    for loc in locids:
        if fresh and loc in cache:
            out[loc] = cache[loc]; continue
        try:
            res = BF.openaq_json(f"/locations/{loc}", key)["results"]
        except Exception as e:
            out[loc] = cache.get(loc, {}); STATUS.setdefault("warnings", []).append(f"location {loc}: {str(e)[:80]}")
            time.sleep(1.1); continue
        m = {}
        for s in (res[0].get("sensors", []) if res else []):
            pn = (s.get("parameter") or {})
            if pn.get("name") in P_AQ and pn.get("name") not in m:
                m[pn["name"]] = [s["id"], (pn.get("units") or "").lower().replace("µ", "u")]
        out[loc] = m
        time.sleep(1.1)
    BF.jsave(p, out)
    return out


def fetch_window(sens, locids, first, last, key, getter=None):
    """-> X [len(locids), L, 3] raw ug/m3 over hours first..last (labelled by start), NaN missing."""
    L = int((last - first) / np.timedelta64(1, "h")) + 1
    X = np.full((len(locids), L, 3), np.nan, np.float32)
    get = getter or (lambda sid: BF.openaq_json(f"/sensors/{sid}/hours?" + urllib.parse.urlencode(dict(
        datetime_from=str(first) + ":00:00Z", datetime_to=str(last + np.timedelta64(1, "h")) + ":00:00Z", limit=500)), key)["results"])
    calls = 0
    for i, loc in enumerate(locids):
        for j, p in enumerate(P_AQ):
            s = sens.get(loc, {}).get(p)
            if not s:
                continue
            try:
                res = get(s[0]); calls += 1
            except Exception as e:
                STATUS.setdefault("warnings", []).append(f"sensor {s[0]}: {str(e)[:80]}"); continue
            f = CONV.get((p, s[1]), 1.0)
            for r in res:
                try:
                    h = np.datetime64(r["period"]["datetimeFrom"]["utc"][:13], "h")
                    v = float(r["value"]) * f
                except (KeyError, TypeError, ValueError):
                    continue
                k = int((h - first) / np.timedelta64(1, "h"))
                if 0 <= k < L and -1 < v < 5000:
                    X[i, k, j] = v
            if getter is None:
                time.sleep(1.1)
    STATUS["sensor_calls"] = calls
    return X


# ---------------------------------------------------------------- forecast
def tfeat(hours):
    h = ((hours - H2000) / np.timedelta64(1, "h")).astype(np.float64)
    hod = 2 * np.pi * (h % 24) / 24; doy = 2 * np.pi * ((h / 24.0) % 365.2425) / 365.2425
    return np.stack([np.sin(hod), np.cos(hod), np.sin(doy), np.cos(doy)], -1).astype(np.float32)


def forecast(view, mu, sd, P, Xneed, first):
    cfg = T.ELEMENTS["air"]; L, H, C = cfg["L"], cfg["H"], cfg["C"]
    row = {g: k for k, g in enumerate(P["need"])}
    nb = P["nb"][P["centres"]]                                   # [n, k] global indices
    idx = np.vectorize(row.get)(nb)
    Z = (Xneed - mu) / sd                                        # [need, L, C]
    yc = Z[idx]; mc = np.isfinite(yc).astype(np.float32); yc = np.nan_to_num(yc) * mc
    hrs = first + np.arange(L + H).astype("timedelta64[h]")
    tf = tfeat(hrs)
    n, k = nb.shape
    uc = np.broadcast_to(tf[:L], (n, k, L, 4)).copy(); uf = np.broadcast_to(tf[L:], (n, k, H, 4)).copy()
    geo = T.geometry(P["lat"], P["lon"], nb)
    la, lo = P["lat"][nb], P["lon"][nb]
    static = np.stack([la / 90, np.sin(np.radians(lo)), np.cos(np.radians(lo)), np.zeros_like(la)], -1).astype(np.float32)
    with torch.no_grad():
        q, _, _ = view(torch.from_numpy(yc.astype(np.float32)), torch.from_numpy(mc), torch.from_numpy(uc), torch.from_numpy(uf),
                       torch.from_numpy(geo), None, torch.from_numpy(static))
    q = q[:, 0].float().numpy()                                  # [n, H, C, 3]
    return q * sd[None, None, :, None] + mu[None, None, :, None], mc[:, 0].mean((1, 2))   # raw units; centre input coverage


def run(a):
    cities = json.load(open(BF.CITIES))
    P = plan_sites(cities)
    now = BF.now_utc()
    last = now.astype("datetime64[h]") - np.timedelta64(1, "h")
    L, H = T.ELEMENTS["air"]["L"], T.ELEMENTS["air"]["H"]
    first = last - np.timedelta64(L - 1, "h")
    view, mu, sd, meta = load_model(a.ckpt, check=not a.no_check)
    locids = [P["ids"][g].replace("openaq", "") for g in P["need"]]
    if a.selftest_data is not None:
        Xneed = a.selftest_data(len(locids), L)
    else:
        key = os.environ.get("OPENAQ_API_KEY", "")
        if not key:
            sys.exit("OPENAQ_API_KEY not set; nothing issued")
        sens = sensors_for(a.state, locids, key)
        Xneed = fetch_window(sens, locids, first, last, key)
    Q, cover = forecast(view, mu, sd, P, Xneed, first)
    t0 = last + np.timedelta64(1, "h")
    pos = {g: k for k, g in enumerate(P["centres"])}
    sites = {P["ids"][g]: dict(pm25=BF.r1(Q[k, :, 0, 1], 1), p10=BF.r1(Q[k, :, 0, 0], 1), p90=BF.r1(Q[k, :, 0, 2], 1),
                               input_cover=round(float(cover[k]), 3)) for g, k in pos.items()}
    cityf = {}
    for c, gs in P["city_sites"].items():
        ks = [pos[g] for g in gs]
        cityf[c] = dict(sites=[P["ids"][g] for g in gs], pm25=BF.r1(np.nanmean(Q[ks, :, 0, 1], 0), 1),
                        p10=BF.r1(np.nanmean(Q[ks, :, 0, 0], 0), 1), p90=BF.r1(np.nanmean(Q[ks, :, 0, 2], 0), 1))
    present = float(np.isfinite(Xneed).mean())
    out = dict(issued_utc=str(now) + "Z", last_input=str(last), t0=str(t0), model="Atlas-Earth-10M (v1)", model_sha256=V1_SHA,
               step=meta["step"], monitors=len(P["centres"]), input_monitors=len(P["need"]), inputs_present=round(present, 3),
               cities=cityf, sites=sites, status=STATUS, prereg="atlas/PREREG_INDIA_LIVE.md addendum 1")
    name = str(now)[:13].replace("-", "").replace(":", "")
    BF.jsave(os.path.join(a.state, "aq", "atlas", name + ".json.gz"), out, gz=True)
    print(json.dumps(dict(issued=out["issued_utc"], last_input=out["last_input"], monitors=out["monitors"],
                          inputs_present=out["inputs_present"], cities=len(cityf), status=STATUS))[:900], flush=True)
    if present < 0.05:
        print("warning: almost no inputs were found; the forecast is mostly the model's prior", flush=True)
    return out


def selftest(_):
    """A randomly initialised model of the v1 shape, saved as a checkpoint, and synthetic inputs: checks loading,
    window building, shapes, units and the city means. No network."""
    import tempfile
    d = tempfile.mkdtemp()
    names = list(T.ELEMENTS)
    views, dd = T.sized_views(names)
    mu, sd = [60.0, 30.0, 40.0], [55.0, 25.0, 30.0]
    ck = dict(sd=views.state_dict(), step=0, elements=names, d=dd, heads=8, enc_depth=4, dyn_depth=4,
              scalers={"air": dict(mu=[[mu]], sd=[[sd]], t0="2014-01-01T00")})
    p = os.path.join(d, "ck.pt"); torch.save(ck, p)

    class A:
        pass
    a = A(); a.ckpt, a.no_check, a.state = p, True, d
    rng = np.random.default_rng(0)
    a.selftest_data = lambda n, L: np.where(rng.random((n, L, 3)) < 0.8, rng.gamma(2, 30, (n, L, 3)), np.nan).astype(np.float32)
    out = run(a)
    c = out["cities"]["Delhi"]
    assert len(c["pm25"]) == T.ELEMENTS["air"]["H"] and all(v is not None for v in c["pm25"])
    assert min(v for v in c["pm25"]) >= -1e-3, "lower bound 0 not applied"
    assert out["monitors"] == 194 and out["input_monitors"] == 328, (out["monitors"], out["input_monitors"])
    # the sensor fetch maps hours by period start and converts ppb
    sens = {"1": {"pm25": [11, "ug/m3"], "no2": [12, "ppb"]}}
    first = np.datetime64("2026-12-17T00", "h")
    fake = lambda sid: [dict(period=dict(datetimeFrom=dict(utc="2026-12-17T05:00:00Z")), value=10.0)]
    X = fetch_window(sens, ["1"], first, first + np.timedelta64(71, "h"), "", getter=fake)
    assert X[0, 5, 0] == 10.0 and abs(X[0, 5, 1] - 18.8) < 1e-4 and np.isnan(X[0, 4, 0]), X[0, 3:7]
    print(f"selftest OK: d={dd}, {out['monitors']} monitors from {out['input_monitors']} inputs, Delhi day-ahead "
          f"{c['pm25'][:3]}..., {len(out['cities'])} cities")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--state"); ap.add_argument("--ckpt"); ap.add_argument("--no-check", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args(); a.selftest_data = None
    selftest(a) if a.selftest else run(a)

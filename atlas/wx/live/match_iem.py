"""Match the 8,791 frozen Atlas-WX stations to real-time METAR stations of the Iowa Environmental Mesonet (IEM) ASOS
archive. Run once, before the first live forecast; the result (live/iem_match.json) is committed and frozen.

Rules, in order:
  1. ICAO-coded GHCNh IDs (third letter I, e.g. AEI0000OMAA -> OMAA): the IEM station with that ID, if within 10 km;
  2. WMO-coded IDs (third letter M, last five digits = WMO number): the IEM station with that WMO (synop) number,
     if within 10 km;
  3. every other station, or one not matched above: the nearest active IEM station within 3 km whose elevation differs
     by at most 50 m (when both elevations are known).
Only stations with no archive end date (still reporting) are used.

  python atlas/wx/live/match_iem.py --out probe_out/iem_match.json
"""
import argparse, json, math, os, time, urllib.request
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
IEM = "https://mesonet.agron.iastate.edu"
UA = {"User-Agent": "ParadoxAI-Lab research (contact.paradoxailab@gmail.com)"}


def get(url, tries=4):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
                return json.loads(r.read())
        except Exception as e:
            err = e; time.sleep(3 + 5 * k)
    raise RuntimeError(f"{url}: {err}")


def rows(table):
    """pandas orient='table' JSON -> list of dicts."""
    return table["data"] if isinstance(table, dict) and "data" in table else table


def km(a, b, c, d):
    p = math.pi / 180
    h = math.sin((c - a) * p / 2) ** 2 + math.cos(a * p) * math.cos(c * p) * math.sin((d - b) * p / 2) ** 2
    return 12742 * math.asin(math.sqrt(min(1.0, h)))


def iem_stations():
    nets = [r["id"] for r in rows(get(f"{IEM}/api/1/networks.json")) if str(r.get("id", "")).endswith("ASOS")]
    print("IEM ASOS networks:", len(nets), flush=True)
    out = {}
    for i, n in enumerate(nets):
        g = get(f"{IEM}/geojson/network/{n}.geojson")
        meta = {r["id"]: r for r in rows(get(f"{IEM}/api/1/network/{n}.json"))}
        if i == 0:
            print("geojson properties:", sorted(g["features"][0]["properties"]) if g["features"] else None)
            print("api fields:", sorted(next(iter(meta.values()))) if meta else None, flush=True)
        for f in g["features"]:
            p, sid = f["properties"], f["id"]
            if p.get("archive_end"):
                continue
            lon, lat = f["geometry"]["coordinates"][:2]
            syn = meta.get(sid, {}).get("synop")
            out[sid] = dict(id=sid, net=n, lat=float(lat), lon=float(lon), elev=p.get("elevation"),
                            synop=int(syn) if syn not in (None, "") and float(syn) == float(syn) else None)
        time.sleep(0.3)
        if i % 25 == 0:
            print(f"network {i}/{len(nets)}: {len(out)} active stations", flush=True)
    return out


def match(stations, iem):
    by_syn = {}
    for s in iem.values():
        if s["synop"]:
            by_syn.setdefault(s["synop"], []).append(s)
    cells = {}
    for s in iem.values():
        cells.setdefault((int(s["lat"]), int(s["lon"])), []).append(s)
    res, how = {}, Counter()
    for st in stations:
        sid, la, lo, el = st["id"], st["lat"], st["lon"], st.get("elev")
        pick = None
        if sid[2] == "I" and sid[-4:] in iem and km(la, lo, iem[sid[-4:]]["lat"], iem[sid[-4:]]["lon"]) <= 10:
            pick, h = iem[sid[-4:]], "icao"
        elif sid[2] == "M" and sid[-5:].isdigit():
            c = [s for s in by_syn.get(int(sid[-5:]), []) if km(la, lo, s["lat"], s["lon"]) <= 10]
            if c:
                pick, h = min(c, key=lambda s: km(la, lo, s["lat"], s["lon"])), "wmo"
        if pick is None:
            near = [s for a in (-1, 0, 1) for b in (-1, 0, 1) for s in cells.get((int(la) + a, int(lo) + b), [])]
            near = [s for s in near if km(la, lo, s["lat"], s["lon"]) <= 3
                    and (el is None or s["elev"] is None or abs(float(el) - float(s["elev"])) <= 50)]
            if near:
                pick, h = min(near, key=lambda s: km(la, lo, s["lat"], s["lon"])), "near"
        if pick is None:
            how["none"] += 1
            continue
        how[h] += 1
        res[sid] = dict(iem=pick["id"], net=pick["net"], how=h, km=round(km(la, lo, pick["lat"], pick["lon"]), 2),
                        iem_elev=pick["elev"])
    return res, how


def main(a):
    stations = json.load(open(os.path.join(HERE, "stations.json")))
    iem = iem_stations()
    print("active IEM ASOS stations:", len(iem), flush=True)
    res, how = match(stations, iem)
    print("matched", len(res), "of", len(stations), dict(how), flush=True)
    by_type = Counter(s["id"][2] for s in stations); hit = Counter(k[2] for k in res)
    for t, n in by_type.most_common():
        print(f"  ID type {t}: {hit[t]}/{n}", flush=True)
    dup = Counter(v["iem"] for v in res.values()); print("IEM stations used twice or more:", sum(1 for v in dup.values() if v > 1))
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    json.dump(dict(rules=__doc__.split("Rules, in order:")[1].split("python")[0].strip(), source=IEM,
                   made_utc=time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), n=len(res), how=dict(how), match=res),
              open(a.out, "w"), indent=0, sort_keys=True)
    print("wrote", a.out)
    import base64, gzip                                    # the file in the log too (artifacts are not always reachable)
    b = base64.b64encode(gzip.compress(open(a.out, "rb").read(), 9)).decode()
    print("BEGIN_B64"); print("\n".join(b[i:i + 200] for i in range(0, len(b), 200))); print("END_B64")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default="probe_out/iem_match.json")
    main(ap.parse_args())

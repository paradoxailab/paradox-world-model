"""Development probe (no publishing): which real-time observation sources answer from GitHub Actions, and what they
return. Prints the HTTP status, size and the first lines of each response."""
import datetime as dt
import urllib.request

UA = {"User-Agent": "ParadoxAI-Lab research (contact.paradoxailab@gmail.com)"}
now = dt.datetime.now(dt.timezone.utc).replace(minute=0, second=0, microsecond=0)
t0 = now - dt.timedelta(hours=6)
f = lambda t: t.strftime("%Y-%m-%dT%H:%MZ")
o = lambda t: t.strftime("%Y%m%d%H%M")

URLS = [
    # IEM ASOS/METAR archive: a few international and US stations, last 6 h
    "https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py?station=OMAA&station=VIDP&station=EGLL&station=DSM"
    "&station=KDSM&data=tmpf&data=dwpf&data=drct&data=sknt&data=mslp&data=alti&data=p01m&tz=Etc/UTC"
    f"&format=onlycomma&latlon=yes&elev=yes&missing=empty&trace=0.0001&report_type=3&report_type=4&sts={f(t0)}&ets={f(now)}",
    # IEM station lists
    "https://mesonet.agron.iastate.edu/api/1/networks.json",
    "https://mesonet.agron.iastate.edu/geojson/network/IN__ASOS.geojson",
    "https://mesonet.agron.iastate.edu/geojson/network.py?network=IN__ASOS",
    "https://mesonet.agron.iastate.edu/api/1/network/IN__ASOS.json",
    # IEM: a whole network in one request
    "https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py?network=IN__ASOS&data=tmpf&tz=Etc/UTC&format=onlycomma"
    f"&latlon=yes&missing=empty&report_type=3&report_type=4&sts={f(t0)}&ets={f(now)}",
    # Ogimet SYNOP (WMO block 42 = India), last 6 h
    f"https://www.ogimet.com/cgi-bin/getsynop?block=42&begin={o(t0)}&end={o(now)}",
    # aviationweather.gov current METARs (global cache)
    "https://aviationweather.gov/data/cache/metars.cache.csv.gz",
    "https://aviationweather.gov/api/data/metar?ids=OMAA,VIDP&format=json&hours=6",
    # NWS synop bulletins
    "https://tgftp.nws.noaa.gov/SL.us008001/DF.an/DC.sfsyn/",
]

for u in URLS:
    print("=" * 100, "\n" + u, flush=True)
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90) as r:
            b = r.read()
        print("status", r.status, "bytes", len(b))
        if u.endswith(".gz"):
            import gzip
            b = gzip.decompress(b); print("decompressed", len(b))
        txt = b.decode("utf-8", "replace").splitlines()
        print("lines", len(txt)); print("\n".join(x[:220] for x in txt[:12]))
    except Exception as e:
        print("ERROR", type(e).__name__, str(e)[:300])

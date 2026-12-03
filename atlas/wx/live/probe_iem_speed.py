"""Development probe (publishes nothing): how fast IEM's asos.py answers from a GitHub runner, and whether one request can
carry many stations from different networks (station= repeated, no network=). The second live run spent ~60 s per
network request, mostly waiting out 429 answers."""
import json, os, time, urllib.request, urllib.error
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
IEM = "https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py"
UA = {"User-Agent": "ParadoxAI-Lab research (contact.paradoxailab@gmail.com)"}
M = json.load(open(os.path.join(HERE, "iem_match.json")))["match"]
ids = sorted({m["iem"] for m in M.values()})
nets = Counter(m["net"] for m in M.values())
print("IEM stations", len(ids), "networks", len(nets))
t1 = time.gmtime(time.time() - 3600); t0 = time.gmtime(time.time() - 100 * 3600)
f = lambda t: time.strftime("%Y-%m-%dT%H:%MZ", t)


def req(stations, label, net=None):
    q = (f"{IEM}?" + "&".join(f"station={s}" for s in stations) + (f"&network={net}" if net else "")
         + "&data=tmpf&data=dwpf&data=drct&data=sknt&data=mslp&data=alti&data=p01m&tz=Etc/UTC&format=onlycomma"
         f"&latlon=no&missing=empty&trace=0.0001&report_type=3&report_type=4&sts={f(t0)}&ets={f(t1)}")
    t = time.time()
    try:
        with urllib.request.urlopen(urllib.request.Request(q, headers=UA), timeout=300) as r:
            body = r.read().decode("utf-8", "replace"); code = r.status; hdr = dict(r.headers)
    except urllib.error.HTTPError as e:
        body, code, hdr = e.read().decode("utf-8", "replace")[:300], e.code, dict(e.headers)
    except Exception as e:
        body, code, hdr = str(e), -1, {}
    lines = body.splitlines()
    got = Counter(l.split(",")[0] for l in lines[1:]) if code == 200 else {}
    print(f"{label}: {len(stations)} asked, HTTP {code}, {time.time() - t:.1f}s, {len(body) / 1e6:.2f} MB, "
          f"{max(len(lines) - 1, 0)} rows, {len(got)} stations back, url {len(q)} chars", flush=True)
    if code != 200:
        print("   body:", body[:300].replace("\n", " "), "| Retry-After:", hdr.get("Retry-After"), flush=True)
    return code


for n in (20, 100, 300):
    sample = ids[:: max(1, len(ids) // n)][:n]
    req(sample, f"mixed {n} stations, no network")
    time.sleep(5)
big = max(nets, key=nets.get)
req([], f"network {big} (whole network, as the live run did)", net=big)
for k in range(6):                                          # back-to-back: when do 429s start?
    c = req(ids[k * 50:(k + 1) * 50], f"burst {k}")

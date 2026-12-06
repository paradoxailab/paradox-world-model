"""Compact view of the Atlas-Earth-10M run and its single 2025 scoring (reads only files the run wrote; changes nothing).
Colab:  !cd /content/pwm && git pull -q && python3 atlas/earth/show_results.py"""
import json, os, re, sys
from collections import Counter, defaultdict

OUT = os.environ.get("ATLAS_OUT", "/content/drive/MyDrive/PWM-EARTH/runs")
ABBR = {"WIN": "W", "TIE": "T", "LOSS": "L", "n/a": "-"}

log = os.path.join(OUT, "earth10m.log")
if os.path.exists(log):
    lines = open(log).read().splitlines()
    for k in ("parameters", "done: best"):
        hit = [l for l in lines if k in l]
        if hit: print(hit[-1][:160])
    val = [l for l in lines if "VAL step" in l]
    if val: print("last", val[-1][:200])
res = os.path.join(OUT, "score_2025", "results.json")
if not os.path.exists(res):
    print("no score_2025/results.json yet")
    sl = os.path.join(OUT, "score_2025.log")
    if os.path.exists(sl): print("\n".join(open(sl).read().splitlines()[-15:]))
    sys.exit()
R = json.load(open(res))
rs = R["results"]
print(f"scored checkpoint step {R['step']}; {len(rs)} family x opponent cells")
c = Counter(r["verdict"].split()[0] for r in rs)
print("TOTAL  W", c["WIN"], " T", c["TIE"], " L", c["LOSS"], " n/a", c["n/a"])
fam = defaultdict(list)
for r in rs:
    fam[(r["element"], r["variable"], r["region"], r["band"])].append(r)
for k in sorted(fam):
    cells = " ".join(f"{r['opponent'][:10]}:{ABBR.get(r['verdict'].split()[0], '?')}{r['mean_diff']:+.2g}" for r in fam[k])
    print("|".join(k), cells)
print("NOT TESTED:", "; ".join(R["not_tested"]))

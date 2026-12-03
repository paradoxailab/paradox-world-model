"""Development probe (publishes nothing): how many OpenAQ archive locations are in India, and how many days each has in
2023, 2024 and 2025 (the air-index rule, >= 180 days in 2024 and 2025, kept only 3)."""
import os, re, subprocess, sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fetch_earth as F

subprocess.run([sys.executable, "-m", "pip", "install", "-q", "reverse_geocoder"], check=False)
import reverse_geocoder as rg

_, locs = F.s3_list("records/csv.gz/", "/")
ids = sorted({int(m.group(1)) for m in (re.search(r"locationid=(\d+)", p) for p in locs) if m})
F.log("locations", len(ids))


def one(i):
    k, _ = F.s3_list(f"records/csv.gz/locationid={i}/year=2025/", max_pages=1)
    if not k:
        return None
    rows = F.aq_rows(k[-1])
    if not rows:
        return None
    try:
        return i, float(rows[0]["lat"]), float(rows[0]["lon"]), len(k), sorted({r.get("parameter") for r in rows}), rows[0].get("location", "")
    except (KeyError, ValueError):
        return None


got = [g for g in F.pmap(one, ids, 64) if g]
F.log("locations with any 2025 file:", len(got))
cc = [r["cc"] for r in rg.search([(g[1], g[2]) for g in got], mode=1)]
ind = [g for g, c in zip(got, cc) if c == "IN"]
F.log("in India:", len(ind), "| countries:", Counter(cc).most_common(12))
for g in ind:
    k24, _ = F.s3_list(f"records/csv.gz/locationid={g[0]}/year=2024/", max_pages=1)
    k23, _ = F.s3_list(f"records/csv.gz/locationid={g[0]}/year=2023/", max_pages=1)
    print(f"  {g[0]:>8} {g[5][:40]:40s} {g[1]:7.3f} {g[2]:7.3f} days 2023 {len(k23):3d} 2024 {len(k24):3d} 2025 {g[3]:3d} {g[4]}", flush=True)
d = Counter(min(g[3] // 60, 6) * 60 for g in ind)
F.log("India locations by 2025 days (bins of 60):", sorted(d.items()))

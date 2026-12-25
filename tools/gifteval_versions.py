"""Find which version of the Kaggle notebook anupam16singh/gifteval-kaggle produced the results in GIFT-Eval PR #293.
For each version: fetch only all_results.csv and train_log.jsonl, then compare every configuration's MASE with the PR file.
  python3 tools/gifteval_versions.py [--max 15] [--dir /content/followup/csv]
"""
import argparse, csv, glob, io, json, os, subprocess, time, urllib.request

PR = "https://raw.githubusercontent.com/paradoxailab/gift-eval/main/results/Atlas-TS/all_results.csv"
K = "eval_metrics/MASE[0.5]"


def rows(text):
    return {r["dataset"]: float(r[K]) for r in csv.DictReader(io.StringIO(text))}


ap = argparse.ArgumentParser(); ap.add_argument("--max", type=int, default=15); ap.add_argument("--dir", default="/content/followup/csv")
a = ap.parse_args()
pr = rows(urllib.request.urlopen(PR).read().decode())
print(f"PR file: {len(pr)} configurations", flush=True)
out = {}
for v in range(1, a.max + 1):
    d = f"{a.dir}/v{v}"; os.makedirs(d, exist_ok=True)
    for attempt in range(6):
        r = subprocess.run(["kaggle", "kernels", "output", f"anupam16singh/gifteval-kaggle/{v}", "-p", d, "-q",
                            "--file-pattern", r".*(all_results\.csv|train_log\.jsonl)$"], capture_output=True, text=True)
        msg = (r.stdout + r.stderr).strip()
        if "rate limit" in msg.lower():
            time.sleep(30 * (attempt + 1)); continue
        break
    f = glob.glob(f"{d}/**/all_results.csv", recursive=True)
    if not f:
        print(f"v{v}: no results file ({msg[-120:]})", flush=True); out[v] = None
        if "not found" in msg.lower() or "404" in msg:
            break
        time.sleep(10); continue
    got = rows(open(f[0]).read())
    common = sorted(set(got) & set(pr))
    same = [c for c in common if abs(got[c] - pr[c]) < 1e-9]
    out[v] = dict(n=len(got), common=len(common), identical=len(same), path=f[0])
    print(f"v{v}: {len(got)} configs, {len(same)}/{len(common)} identical to the PR", flush=True)
    time.sleep(10)
json.dump(out, open(f"{a.dir}/versions.json", "w"), indent=1)
cover = {}
for v, o in out.items():
    if o:
        got = rows(open(o["path"]).read())
        for c, x in got.items():
            if c in pr and abs(x - pr[c]) < 1e-9:
                cover.setdefault(c, v)
print(f"PR configurations found identically in some version: {len(cover)}/{len(pr)}", flush=True)
print("missing:", sorted(set(pr) - set(cover)), flush=True)
print("by version:", {v: sum(1 for c in cover.values() if c == v) for v in sorted(set(cover.values()))}, flush=True)

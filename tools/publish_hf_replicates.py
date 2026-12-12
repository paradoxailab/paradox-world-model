"""Publish the Atlas-Earth v3 seed replicates (PREREG_EARTH_V3 addendum 6) to PARADOXAIlabs/atlas-earth-10m-a.

Run in Colab after `tools/kaggle_setup_v3.py fetch` has put each Kaggle notebook's output in
<dir>/seed<N>/ (runs/ and val_india_s<N>/). For every finished seed it uploads, under replicates/seed<N>/:
the selected checkpoints of v3 and Control C, their validation histories and logs, and the India check; then it
checks each checkpoint's SHA-256 on Hugging Face. It also writes <dir>/summary.json (SHA-256, selected step and
validation of every run) and copies the small files to <dir>/small/seed<N>/ so they can be committed to GitHub.
HF_TOKEN comes from the environment (Colab secret) and is never printed.

  python3 tools/publish_hf_replicates.py --dir /content/drive/MyDrive/PWM-EARTH/runs-replicates [--dry-run]
"""
import argparse, glob, hashlib, json, os, re, shutil, sys, tempfile

RID = "PARADOXAIlabs/atlas-earth-10m-a"


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def plan(d):
    files, summary = {}, {}
    for sd in sorted(glob.glob(os.path.join(d, "seed*"))):
        seed = re.search(r"seed(\d+)$", sd)
        if not seed:
            continue
        seed = seed.group(1)
        runs = os.path.join(sd, "runs")
        for kind, tag in (("v3", f"earth10mA_s{seed}"), ("control", f"earth10mC_s{seed}")):
            best, hist = os.path.join(runs, f"{tag}_best.pt"), os.path.join(runs, f"{tag}_hist.json")
            if not (os.path.exists(best) and os.path.exists(hist)):
                print(f"seed {seed} {kind}: not finished, skipped", flush=True); continue
            h = json.load(open(hist)); b = min(h, key=lambda r: r["mean"])
            summary[f"{tag}"] = dict(seed=int(seed), model=kind, sha256=sha(best), bytes=os.path.getsize(best),
                                     selected_step=b["step"], validation=b)
            for f in (best, hist, os.path.join(runs, f"{tag}.log")):
                if os.path.exists(f):
                    files[f"replicates/seed{seed}/{os.path.basename(f)}"] = f
        vi = os.path.join(sd, f"val_india_s{seed}", "val_india_v3.json")
        if os.path.exists(vi):
            files[f"replicates/seed{seed}/val_india_v3.json"] = vi
    return files, summary


def main(a):
    files, summary = plan(a.dir)
    for dst, src in files.items():
        print(f"{dst:52s} {os.path.getsize(src):>14,} B", flush=True)
    json.dump(summary, open(os.path.join(a.dir, "summary.json"), "w"), indent=1)
    for dst, src in files.items():                         # small files for the GitHub record
        if not dst.endswith(".pt"):
            out = os.path.join(a.dir, "small", dst.split("/")[1]); os.makedirs(out, exist_ok=True)
            shutil.copy(src, os.path.join(out, os.path.basename(dst)))
    print(json.dumps({k: (v["sha256"], v["selected_step"], round(v["validation"]["mean"], 5)) for k, v in summary.items()}, indent=1))
    if a.dry_run or not files:
        print("DRY RUN" if a.dry_run else "nothing finished yet"); return
    if not os.environ.get("HF_TOKEN"):
        sys.exit("HF_TOKEN is not set")
    from huggingface_hub import HfApi, CommitOperationAdd
    api = HfApi()
    sums = {dst: sha(src) for dst, src in files.items()}
    sp = os.path.join(tempfile.mkdtemp(), "SHA256SUMS")
    open(sp, "w").write("".join(f"{s}  {f}\n" for f, s in sorted(sums.items())))
    ops = [CommitOperationAdd(dst, src) for dst, src in files.items()]
    ops.append(CommitOperationAdd("replicates/SHA256SUMS", sp))
    seeds = sorted({d.split("/")[1] for d in files})
    api.create_commit(RID, ops, commit_message=f"Seed replicates ({', '.join(seeds)}) of v3 and Control C, PREREG_EARTH_V3 addendum 6")
    info = api.model_info(RID, files_metadata=True)
    got = {s.rfilename: (getattr(s.lfs, "sha256", None) if s.lfs is not None and not isinstance(s.lfs, dict)
                         else (s.lfs or {}).get("sha256")) for s in info.siblings}
    bad = [f for f in sums if f.endswith(".pt") and got.get(f) != sums[f]]
    print("VERIFIED: every replicate checkpoint matches its SHA-256 on Hugging Face" if not bad else f"MISMATCH: {bad}")
    assert not bad
    print(f"PUBLISHED https://huggingface.co/{RID}/tree/main/replicates")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default="/content/drive/MyDrive/PWM-EARTH/runs-replicates")
    ap.add_argument("--dry-run", action="store_true")
    main(ap.parse_args())

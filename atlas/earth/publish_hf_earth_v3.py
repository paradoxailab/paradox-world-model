"""Publish Atlas-Earth-10M-A (v3) and Control C to Hugging Face (PARADOXAIlabs/atlas-earth-10m-a), before their test.

Uploads the selected checkpoints (earth10mA_best.pt; control/earth10mC_best.pt) and validation histories from the run
folder, the training record, logs and figure from atlas/earth/results_v3/, the model card
(atlas/earth/hf_card_v3/README.md) and SHA256SUMS; then checks both checkpoints' SHA-256 against Hugging Face.
Publishing before the test freezes them in public (PREREG_EARTH_V3 addendum 5); it changes nothing in the test.

Token: read from the HF_TOKEN environment variable (Colab: Secrets panel, key HF_TOKEN). It is never printed or written.

  python atlas/earth/publish_hf_earth_v3.py --runs /content/drive/MyDrive/PWM-EARTH/runs [--dry-run]
"""
import argparse, glob, hashlib, os, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORG, RID = "PARADOXAIlabs", "PARADOXAIlabs/atlas-earth-10m-a"


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def plan(runs):
    files, missing = {}, []
    for dst, src in (("earth10mA_best.pt", "earth10mA_best.pt"), ("earth10mA_hist.json", "earth10mA_hist.json"),
                     ("control/earth10mC_best.pt", "earth10mC_best.pt"), ("control/earth10mC_hist.json", "earth10mC_hist.json")):
        p = os.path.join(runs, src)
        (files.__setitem__(dst, p) if os.path.exists(p) else missing.append(p))
    res = os.path.join(HERE, "results_v3")
    for p in sorted(glob.glob(os.path.join(res, "*"))):
        if os.path.isfile(p) and not p.endswith("_hist.json"):
            files[f"results/{os.path.basename(p)}"] = p
    for p in sorted(glob.glob(os.path.join(res, "figs", "*.png"))) + sorted(glob.glob(os.path.join(res, "val_india", "*.png"))):
        files[f"figs/{os.path.basename(p)}"] = p
    for p in sorted(glob.glob(os.path.join(res, "val_india", "*"))):
        if os.path.isfile(p) and not p.endswith(".png"):
            files[f"val_india/{os.path.basename(p)}"] = p
    return files, missing


def main(a):
    files, missing = plan(a.runs)
    for dst, src in files.items():
        print(f"{dst:44s} {os.path.getsize(src):>14,} B", flush=True)
    if missing:
        sys.exit("missing (nothing uploaded):\n  " + "\n  ".join(missing))
    card = os.path.join(HERE, "hf_card_v3", "README.md")
    if a.dry_run:
        print(f"DRY RUN: {len(files)} files + README.md + SHA256SUMS would go to {RID}")
        return
    if not os.environ.get("HF_TOKEN"):
        sys.exit("HF_TOKEN is not set (Colab: Secrets panel -> HF_TOKEN, notebook access on)")
    from huggingface_hub import HfApi, CommitOperationAdd
    api = HfApi()
    who = api.whoami()
    orgs = {o.get("name") for o in who.get("orgs", [])}
    assert ORG in orgs or who["name"] == ORG, f"token of '{who['name']}' cannot write to {ORG}"
    print("Hugging Face account:", who["name"], "| writing to", RID, flush=True)
    sums = {dst: sha(src) for dst, src in files.items()}
    sp = os.path.join(tempfile.mkdtemp(), "SHA256SUMS")
    open(sp, "w").write("".join(f"{s}  {f}\n" for f, s in sorted(sums.items())))
    api.create_repo(RID, repo_type="model", exist_ok=True)
    ops = [CommitOperationAdd("README.md", card), CommitOperationAdd("SHA256SUMS", sp)]
    ops += [CommitOperationAdd(dst, src) for dst, src in files.items()]
    api.create_commit(RID, ops, commit_message=os.environ.get("HF_MSG", "Atlas-Earth-10M-A (v3) and Control C: selected checkpoints, published before their test (Dec 2026 - Feb 2027)"))
    info = api.model_info(RID, files_metadata=True)
    got = {}
    for s in info.siblings:
        lfs = s.lfs
        got[s.rfilename] = getattr(lfs, "sha256", None) if lfs is not None and not isinstance(lfs, dict) else (lfs or {}).get("sha256")
    bad = [f for f in sums if f.endswith(".pt") and got.get(f) != sums[f]]
    print("VERIFIED: both checkpoints match their SHA-256 on Hugging Face" if not bad else f"MISMATCH: {bad}", flush=True)
    assert not bad
    for f in sorted(sums):
        if f.endswith(".pt"):
            print(f"sha256 {sums[f]}  {f}", flush=True)
    print(f"PUBLISHED https://huggingface.co/{RID}", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", default="/content/drive/MyDrive/PWM-EARTH/runs")
    ap.add_argument("--dry-run", action="store_true")
    main(ap.parse_args())

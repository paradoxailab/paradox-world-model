"""Publish Atlas-WX to Hugging Face (PARADOXAIlabs/atlas-wx) and refresh the organization card.

Uploads the five Stage 1 checkpoints and the Stage 2 model tested on 2025 (best validation weights only: {"sd", "cfg"}),
their result JSON and training logs, the 2025 test results (from atlas/wx/results/ in this repository), the model card
(atlas/wx/hf_card/README.md) and SHA256SUMS; then checks every uploaded checkpoint's SHA-256 against what Hugging Face
reports.

Token: read from the HF_TOKEN environment variable (Colab: Secrets panel, key HF_TOKEN). It is never printed or written.

  python atlas/wx/publish_hf_wx.py --runs /content/drive/MyDrive/PWM-WX/runs [--stage2 .../PWM-WX/stage2] [--dry-run]
"""
import argparse, hashlib, os, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
ORG, RID = "PARADOXAIlabs", "PARADOXAIlabs/atlas-wx"
TAGS = ["wx_s1_10m", "wx_s1_30m", "wx_s1_100m", "wx_s1_185m", "wx_s1_250m"]
SEED = 600


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def plan(runs, stage2):
    files, missing = {}, []
    for t in TAGS:
        for src, dst in ((f"{t}_s{SEED}.pt", f"stage1/{t}_s{SEED}.pt"), (f"{t}_s{SEED}.json", f"stage1/{t}_s{SEED}.json"),
                         (f"log_{t}.txt", f"stage1/log_{t}.txt")):
            p = os.path.join(runs, src)
            if os.path.exists(p):
                files[dst] = p
            elif src.endswith(".pt"):
                missing.append(p)
    if stage2:
        for src, dst in (("wx_s2_s700.pt", "stage2/wx_s2_s700.pt"), ("wx_s2_s700.json", "stage2/wx_s2_s700.json"),
                         ("log_train.txt", "stage2/log_train.txt")):
            p = os.path.join(stage2, src)
            if os.path.exists(p):
                files[dst] = p
            elif src.endswith(".pt"):
                missing.append(p)
        res = os.path.join(HERE, "results")
        for src in ("TEST_2025.md", "TEST_2025_families.csv", "TEST_2025_predictions.json", "STAGE1.md"):
            p = os.path.join(res, src)
            if os.path.exists(p):
                files[f"results/{src}"] = p
    return files, missing


def main(a):
    files, missing = plan(a.runs, a.stage2)
    for dst, src in files.items():
        print(f"{dst:34s} {os.path.getsize(src):>14,} B", flush=True)
    if missing:
        sys.exit("missing checkpoints (nothing uploaded):\n  " + "\n  ".join(missing))
    card = os.path.join(HERE, "hf_card", "README.md")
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
    api.create_commit(RID, ops, commit_message="Atlas-WX: Stage 1 (five sizes, 10M selected) and Stage 2 with the 2025 test results")
    info = api.model_info(RID, files_metadata=True)
    got = {}
    for s in info.siblings:
        lfs = s.lfs
        got[s.rfilename] = getattr(lfs, "sha256", None) if lfs is not None and not isinstance(lfs, dict) else (lfs or {}).get("sha256")
    bad = [f for f in sums if f.endswith(".pt") and got.get(f) != sums[f]]
    print("VERIFIED: every checkpoint matches its SHA-256 on Hugging Face" if not bad else f"MISMATCH: {bad}", flush=True)
    assert not bad
    if not a.no_org_card:                                  # organization card: adds Atlas-WX and the all-models table
        api.upload_file(path_or_fileobj=os.path.join(REPO, "tools/hf_org/org_card.md"), path_in_repo="README.md",
                        repo_id=f"{ORG}/README", repo_type="space", commit_message="Org card: Atlas-WX, all models table")
        print("organization card updated", flush=True)
    print(f"PUBLISHED https://huggingface.co/{RID}", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", default="/content/drive/MyDrive/PWM-WX/runs")
    ap.add_argument("--stage2", default="/content/drive/MyDrive/PWM-WX/stage2", help="'' to skip Stage 2")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--no-org-card", action="store_true")
    main(ap.parse_args())

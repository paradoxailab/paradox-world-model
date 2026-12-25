"""GIFT-Eval PR #293 follow-up (maintainer reproduction question, Dec 2026). Run in Colab with Drive mounted.

Credentials come only from Colab secrets, read into the environment and never printed or written to disk:
KAGGLE_API_TOKEN (or KAGGLE_USERNAME + KAGGLE_KEY) and HF_TOKEN.

  python3 tools/gifteval_followup.py fetch     # submitted run's output (anupam16singh/gifteval-kaggle) -> Drive
  python3 tools/gifteval_followup.py publish   # weights + training log -> huggingface.co/PARADOXAIlabs/atlas-ts-gifteval
  python3 tools/gifteval_followup.py push      # Kaggle GPU (T4) notebook: weights check + 3 independent reruns
  python3 tools/gifteval_followup.py status
  python3 tools/gifteval_followup.py collect   # rerun output -> Drive, prints the summary as JSON

Nothing here changes the submitted numbers: the reruns use the same code, settings and seeds as the submission and
only measure how much an identical rerun moves.
"""
import argparse, csv, glob, hashlib, json, os, shutil, subprocess, sys, tempfile, time

SRC = "anupam16singh/gifteval-kaggle"
SRC_VERSION = 2          # the notebook version whose all_results.csv is identical to the PR (tools/gifteval_versions.py)
DRIVE = os.environ.get("FOLLOWUP_DIR", "/content/drive/MyDrive/atlas_ts_gifteval/followup")
RID = "PARADOXAIlabs/atlas-ts-gifteval"
SLUG = "atlas-ts-gifteval-rerun"
CONFIGS = ["bizitobs_application/10S/medium", "bizitobs_application/10S/long",
           "bizitobs_service/10S/medium", "bizitobs_service/10S/long"]
REPS = 3


def kaggle(*args, check=True):
    r = subprocess.run(["kaggle", *args], capture_output=True, text=True)
    out = (r.stdout + r.stderr).strip()
    print(out[-2000:], flush=True)
    if check and r.returncode:
        sys.exit(f"kaggle {' '.join(args[:2])} failed")
    return out


def user():
    if not (os.environ.get("KAGGLE_API_TOKEN") or (os.environ.get("KAGGLE_USERNAME") and os.environ.get("KAGGLE_KEY"))):
        sys.exit("set the Colab secret KAGGLE_API_TOKEN (Secrets panel, notebook access on)")
    u = os.environ.get("KAGGLE_USERNAME")
    if not u:
        r = subprocess.run(["kaggle", "kernels", "list", "--mine", "--csv", "--page-size", "5"], capture_output=True, text=True)
        refs = [l.split(",")[0] for l in r.stdout.splitlines()[1:] if "/" in l.split(",")[0]]
        u = refs[0].split("/")[0] if refs else "aditya16kumar"
        os.environ["KAGGLE_USERNAME"] = u
    return u


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def sub_dir():
    hits = glob.glob(f"{DRIVE}/submitted/**/Atlas-TS/all_results.csv", recursive=True)
    if not hits:
        sys.exit("run fetch first")
    return os.path.dirname(hits[0])


def fetch(a):
    user(); d = f"{DRIVE}/submitted"; os.makedirs(d, exist_ok=True)
    for attempt in range(8):
        out = kaggle("kernels", "output", f"{SRC}/{SRC_VERSION}", "-p", d, "-o", "--file-pattern", r".*Atlas-TS.*", check=False)
        if "rate limit" not in out.lower():
            break
        time.sleep(60)
    s = sub_dir()
    w = sorted(glob.glob(f"{s}/weights/*.pt"))
    print(json.dumps(dict(dir=s, weights=len(w), files=sorted(os.listdir(s)),
                          logs=[os.path.relpath(p, d) for p in glob.glob(f"{d}/**/*.log", recursive=True)])), flush=True)


def card(s, shas):
    rows = list(csv.DictReader(open(f"{s}/all_results.csv")))
    return f"""---
license: apache-2.0
tags: [time-series, forecasting, gift-eval]
---
# Atlas-TS on GIFT-Eval: weights of the submitted run

These are the exact weights behind the Atlas-TS results submitted to the GIFT-Eval leaderboard
([SalesforceAIResearch/gift-eval#293](https://github.com/SalesforceAIResearch/gift-eval/pull/293)): one file per
configuration ({len(shas)} files, {len(rows)} configurations in `all_results.csv`), each holding the three seed models
whose quantiles are averaged. Every model was trained from scratch on that configuration's own training split only.

* `weights/<config>.pt`: `{{config, cfg, freq, code_commit, state_dicts[3]}}`
* `train_log.jsonl`: per configuration, the two context lengths tried, the holdout loss of each, the one chosen, and
  for every seed its best holdout loss, steps run and seconds
* `all_results.csv`, `config.json`: the files in the pull request
* `SHA256SUMS`

Reproduce the reported numbers from these weights, without retraining:
```
git clone https://github.com/paradoxailab/paradox-world-model && cd paradox-world-model/gift-eval
python eval_from_weights.py --weights <downloaded weights dir> --configs bizitobs_application/10S/medium
```
Retraining from scratch is not bit-for-bit deterministic on GPU (no deterministic mode was set, and early stopping and
the context-length choice can amplify small numeric differences), so a retrained model can score differently; see the
pull request for the measured rerun spread.

Code, notebook and pre-registration: https://github.com/paradoxailab/paradox-world-model/tree/main/gift-eval
"""


def publish(a):
    from huggingface_hub import HfApi
    tok = os.environ.get("HF_TOKEN")
    if not tok:
        sys.exit("set the Colab secret HF_TOKEN")
    s = sub_dir(); api = HfApi(token=tok)
    w = sorted(glob.glob(f"{s}/weights/*.pt"))
    assert w, "no weights in the submitted output"
    shas = {f"weights/{os.path.basename(p)}": sha(p) for p in w}
    for f in ("all_results.csv", "config.json", "train_log.jsonl"):
        if os.path.exists(f"{s}/{f}"):
            shas[f] = sha(f"{s}/{f}")
    st = tempfile.mkdtemp()
    open(f"{st}/README.md", "w").write(card(s, [k for k in shas if k.startswith("weights/")]))
    open(f"{st}/SHA256SUMS", "w").write("".join(f"{v}  {k}\n" for k, v in sorted(shas.items())))
    api.create_repo(RID, repo_type="model", exist_ok=True, private=False)
    api.upload_folder(repo_id=RID, folder_path=s, allow_patterns=["weights/*.pt", "all_results.csv", "config.json", "train_log.jsonl"],
                      commit_message="Weights and training log of the submitted GIFT-Eval run")
    api.upload_folder(repo_id=RID, folder_path=st, commit_message="Model card and SHA256SUMS")
    remote = {f.path: (f.lfs.sha256 if f.lfs else None) for f in api.list_repo_tree(RID, recursive=True, expand=True) if hasattr(f, "lfs")}
    bad = [k for k, v in shas.items() if k.endswith(".pt") and remote.get(k) != v]
    # small files for GitHub: the training log rows of the configurations asked about
    small = f"{DRIVE}/small"; os.makedirs(small, exist_ok=True)
    keep = [json.loads(l) for l in open(f"{s}/train_log.jsonl") if json.loads(l)["config"].startswith("bizitobs")] \
        if os.path.exists(f"{s}/train_log.jsonl") else []
    json.dump(keep, open(f"{small}/train_log_bizitobs.json", "w"), indent=1, default=float)
    shutil.copy(f"{st}/SHA256SUMS", f"{small}/SHA256SUMS")
    print(json.dumps(dict(repo=f"https://huggingface.co/{RID}", weights=len(w), sha_mismatch=bad, train_log_rows=keep)), flush=True)


RUN = r'''
import glob, json, os, subprocess, sys
sh = lambda c: (print("$", c, flush=True), subprocess.run(c, shell=True, check=True))
sh("nvidia-smi --query-gpu=name,driver_version --format=csv")
sh("cd /tmp && git clone -q https://github.com/SalesforceAIResearch/gift-eval.git")
sh("pip install -q --no-deps -e /tmp/gift-eval && pip install -q gluonts==0.17.0 python-dotenv toolz orjson")   # as in the submitted run
sh("cd /tmp && git clone -q https://github.com/paradoxailab/paradox-world-model.git")
from huggingface_hub import snapshot_download
snapshot_download("Salesforce/GiftEval", repo_type="dataset", local_dir="/tmp/gift_data",
                  allow_patterns=["bizitobs_application/*", "bizitobs_service/*"])
print(sorted(os.listdir("/tmp/gift_data")), flush=True)
os.environ["GIFT_EVAL"] = "/tmp/gift_data"
import torch; print("torch", torch.__version__, "cuda", torch.version.cuda, flush=True)
G = "/tmp/paradox-world-model/gift-eval"; W = "/kaggle/working"
CONFIGS = __CONFIGS__
wd = [p for p in glob.glob("/kaggle/input/**/Atlas-TS/weights", recursive=True)]
print("submitted weights:", wd, flush=True)
if wd:
    sh(f"cd {G} && python eval_from_weights.py --weights {wd[0]} --configs {' '.join(CONFIGS)} --out {W}/from_weights.csv")
for r in range(1, __REPS__ + 1):
    sh(f"cd {G} && python run_gifteval.py --mode test --configs {' '.join(CONFIGS)} --out {W}/rerun{r} 2>&1 | grep -v '^    seed'")
    sh(f"rm -rf {W}/rerun{r}/weights")
json.dump(dict(torch=torch.__version__, cuda=torch.version.cuda, gpu=torch.cuda.get_device_name(0)), open(f"{W}/env.json", "w"))
'''


def push(a):
    u = user(); d = tempfile.mkdtemp()
    open(f"{d}/run.py", "w").write(RUN.replace("__CONFIGS__", repr(CONFIGS)).replace("__REPS__", str(REPS)))
    json.dump({"id": f"{u}/{SLUG}", "title": SLUG, "code_file": "run.py", "language": "python", "kernel_type": "script",
               "is_private": False, "enable_gpu": True, "enable_internet": True, "machine_shape": "NvidiaTeslaT4",
               "kernel_sources": [SRC], "dataset_sources": [], "competition_sources": []},
              open(f"{d}/kernel-metadata.json", "w"))
    kaggle("kernels", "push", "-p", d)


def status(a):
    kaggle("kernels", "status", f"{user()}/{SLUG}", check=False)


def collect(a):
    import statistics as S
    d = f"{DRIVE}/rerun"; os.makedirs(d, exist_ok=True)
    kaggle("kernels", "output", f"{user()}/{SLUG}", "-p", d)
    sub = {r["dataset"]: r for r in csv.DictReader(open(f"{sub_dir()}/all_results.csv"))}
    rd = lambda p: {r["dataset"]: r for r in csv.DictReader(open(p))} if os.path.exists(p) else {}
    fw = rd(f"{d}/from_weights.csv")
    reruns = [rd(p) for p in sorted(glob.glob(f"{d}/rerun*/all_results.csv"))]
    logs = {}
    for i, p in enumerate(sorted(glob.glob(f"{d}/rerun*/train_log.jsonl")), 1):
        for l in open(p):
            j = json.loads(l); logs.setdefault(j["config"], []).append(
                dict(rerun=i, context=j["context_chosen"], holdout=j["holdout"], steps=[s["steps_run"] for s in j["seeds"]]))
    out = {}
    for c in CONFIGS:
        m = [float(r[c]["eval_metrics/MASE[0.5]"]) for r in reruns if c in r]
        out[c] = dict(submitted=float(sub[c]["eval_metrics/MASE[0.5]"]) if c in sub else None,
                      from_weights=float(fw[c]["eval_metrics/MASE[0.5]"]) if c in fw else None,
                      reruns=[round(x, 4) for x in m], spread=round(max(m) - min(m), 4) if m else None,
                      sd=round(S.stdev(m), 4) if len(m) > 1 else None, rerun_logs=logs.get(c, []))
    env = json.load(open(f"{d}/env.json")) if os.path.exists(f"{d}/env.json") else {}
    small = f"{DRIVE}/small"; os.makedirs(small, exist_ok=True)
    json.dump(dict(env=env, configs=out), open(f"{small}/rerun_summary.json", "w"), indent=1)
    print(json.dumps(dict(env=env, configs=out)), flush=True)


def card_upload(a):
    """Publish gift-eval/HF_CARD.md (all 97 results) as the model card, with the parameter range from the training log."""
    from huggingface_hub import HfApi
    s = sub_dir()
    ps = [x["params"] for l in open(f"{s}/train_log.jsonl") for x in json.loads(l)["seeds"]]
    rng = f"{min(ps) / 1e6:.2f}M–{max(ps) / 1e6:.2f}M"
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    text = open(os.path.join(here, "gift-eval", "HF_CARD.md")).read().replace("__PARAMS__", rng)
    st = tempfile.mkdtemp(); open(f"{st}/README.md", "w").write(text)
    HfApi(token=os.environ["HF_TOKEN"]).upload_file(path_or_fileobj=f"{st}/README.md", path_in_repo="README.md", repo_id=RID,
                                                     commit_message="Model card: results on all 97 GIFT-Eval configurations")
    print(json.dumps(dict(params=rng, card=f"https://huggingface.co/{RID}")), flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["fetch", "publish", "push", "status", "collect", "card_upload"])
    a = ap.parse_args(); globals()[a.cmd](a)

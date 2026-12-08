"""Publish (1) the Atlas-Earth weather-only control as PARADOXAIlabs/atlas-earth-10m-weather-only and (2) the
Atlas-Earth data releases mirrored as the dataset PARADOXAIlabs/atlas-earth-data (files downloaded from the GitHub
releases, SHA-256 checked against GitHub's digests, uploaded unchanged). Token from HF_TOKEN, never printed.

  python tools/publish_hf_more.py --runs /content/drive/MyDrive/PWM-EARTH/runs [--only control|data]
"""
import argparse, hashlib, json, os, shutil, sys, tempfile, time, urllib.request

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARDS = os.path.join(HERE, "atlas", "earth", "hf_cards_more")
TAGS = ("earth-data-v1", "earth-data-v2", "earth-opponents-v1", "earth-guidance-v2")
LOCAL = {"earth-data-v1": ("/content/earth-data-v1",), "earth-data-v2": ("/content/earth-data-v2",),
         "earth-opponents-v1": ("/content/earth-guide",), "earth-guidance-v2": ("/content/earth-guide",)}


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def control(api, runs):
    rid = "PARADOXAIlabs/atlas-earth-10m-weather-only"
    files = {"wxonly10m_best.pt": os.path.join(runs, "wxonly10m_best.pt"),
             "wxonly10m_hist.json": os.path.join(runs, "wxonly10m_hist.json"),
             "train_wxonly10m.log": os.path.join(HERE, "atlas", "earth", "results", "train_wxonly10m.log")}
    files = {k: v for k, v in files.items() if os.path.exists(v)}
    assert "wxonly10m_best.pt" in files, "wxonly10m_best.pt not found"
    sums = {k: sha(v) for k, v in files.items()}
    sp = os.path.join(tempfile.mkdtemp(), "SHA256SUMS"); open(sp, "w").write("".join(f"{s}  {k}\n" for k, s in sorted(sums.items())))
    from huggingface_hub import CommitOperationAdd
    api.create_repo(rid, repo_type="model", exist_ok=True)
    ops = [CommitOperationAdd("README.md", os.path.join(CARDS, "control_README.md")), CommitOperationAdd("SHA256SUMS", sp)]
    ops += [CommitOperationAdd(k, v) for k, v in files.items()]
    api.create_commit(rid, ops, commit_message="Atlas-Earth weather-only control (E-10): checkpoint, history, log")
    info = api.model_info(rid, files_metadata=True)
    got = {s.rfilename: getattr(s.lfs, "sha256", None) if s.lfs is not None and not isinstance(s.lfs, dict) else (s.lfs or {}).get("sha256")
           for s in info.siblings}
    assert got.get("wxonly10m_best.pt") == sums["wxonly10m_best.pt"], "checkpoint SHA mismatch"
    print(f"VERIFIED + PUBLISHED https://huggingface.co/{rid}  ({len(files)} files)", flush=True)


def data(api):
    rid = "PARADOXAIlabs/atlas-earth-data"
    root = "/content/hf-earth-data"
    for tag in TAGS:
        d = os.path.join(root, tag); os.makedirs(d, exist_ok=True)
        rel = json.load(urllib.request.urlopen(f"https://api.github.com/repos/paradoxailab/paradox-world-model/releases/tags/{tag}"))
        for a in rel["assets"]:
            f = os.path.join(d, a["name"]); want = (a.get("digest") or "").replace("sha256:", "")
            local = [os.path.join(x, a["name"]) for x in LOCAL.get(tag, ())]
            for c in local:                                     # same release already on this runtime (SHA checked below)
                if not (os.path.exists(f) and os.path.getsize(f) == a["size"]) and os.path.exists(c) and os.path.getsize(c) == a["size"]:
                    shutil.copy(c, f)
            for attempt in range(6):
                if os.path.exists(f) and os.path.getsize(f) == a["size"]:
                    break
                try:
                    urllib.request.urlretrieve(a["browser_download_url"], f)
                except Exception as e:
                    print("retry", a["name"], type(e).__name__, flush=True); time.sleep(10 * (attempt + 1))
            if want:
                assert sha(f) == want, (tag, a["name"])
        print(f"{tag}: {len(rel['assets'])} files ok", flush=True)
    sums = []
    for tag in TAGS:
        for n in sorted(os.listdir(os.path.join(root, tag))):
            sums.append(f"{sha(os.path.join(root, tag, n))}  {tag}/{n}\n")
    open(os.path.join(root, "SHA256SUMS"), "w").write("".join(sums))
    shutil.copy(os.path.join(CARDS, "data_README.md"), os.path.join(root, "README.md"))
    api.create_repo(rid, repo_type="dataset", exist_ok=True)
    api.upload_folder(repo_id=rid, repo_type="dataset", folder_path=root,
                      commit_message="Atlas-Earth data: earth-data-v1, earth-data-v2, earth-opponents-v1, earth-guidance-v2 (mirrors of the GitHub releases)")
    print(f"PUBLISHED https://huggingface.co/datasets/{rid}  ({len(sums)} files)", flush=True)


def main(a):
    if not os.environ.get("HF_TOKEN"):
        sys.exit("HF_TOKEN is not set")
    from huggingface_hub import HfApi
    api = HfApi()
    if a.only in (None, "control"):
        control(api, a.runs)
    if a.only in (None, "data"):
        data(api)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--runs", required=True); ap.add_argument("--only", choices=["control", "data"])
    main(ap.parse_args())

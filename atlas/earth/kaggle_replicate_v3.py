"""Seed replicate of Atlas-Earth v3 and Control C on a Kaggle GPU notebook (PREREG_EARTH_V3 addendum 6).

Runs inside a Kaggle kernel (internet on, GPU on) with the private dataset made by tools/kaggle_setup_v3.py attached.
That dataset is flat and holds: wx_2014.npz … wx_2025.npz and stations.json (the 2014–2025 weather), the issued
IFS/GFS/AIFS archive files (ifs_YYYYMM.npz …), earth10m_best.pt (v1) and earth10mH_best.pt (v2).

For one seed it:
  1. downloads the GitHub releases (SHA-256 checked) and checks v1's SHA-256;
  2. trains v3 (tag earth10mA_s<seed>), then Control C (earth10mC_s<seed>), 40,000 steps each, on the on-disk weather
     path (Kaggle has ~29 GB RAM). It resumes from a previous output of this notebook if one is attached;
  3. runs the exploratory India validation check (val_india_v3.py) for this seed's pair.
Outputs go to /kaggle/working: runs/ (checkpoints, histories, logs) and val_india_s<seed>/.

  python3 atlas/earth/kaggle_replicate_v3.py --seed 902
"""
import argparse, glob, hashlib, json, os, shutil, subprocess, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
V1_SHA = "4eab8ad2ea8d444fbe5ceb8ac34e03021c0de4ee6c4edb18d32145fb9161839b"
V2_SHA = "5a598344cbf470b14bdb73f3811ac2eeb7ef241a46f390c2d053f993faee1cbe"
WORK, TMP = "/kaggle/working", "/kaggle/tmp" if os.path.isdir("/kaggle/tmp") else "/tmp"


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def releases(dirs):
    for tag, dest in dirs:
        os.makedirs(dest, exist_ok=True)
        rel = json.load(urllib.request.urlopen(f"https://api.github.com/repos/paradoxailab/paradox-world-model/releases/tags/{tag}"))
        for a in rel["assets"]:
            f = os.path.join(dest, a["name"]); want = (a.get("digest") or "").replace("sha256:", "")
            for attempt in range(6):
                if os.path.exists(f) and os.path.getsize(f) == a["size"]:
                    break
                try:
                    urllib.request.urlretrieve(a["browser_download_url"], f)
                except Exception as e:
                    log("retry", a["name"], type(e).__name__); time.sleep(10 * (attempt + 1))
            if want:
                assert sha(f) == want, (tag, a["name"])
    log("releases ok")


def find_data():
    hits = glob.glob("/kaggle/input/**/wx_2014.npz", recursive=True)
    assert hits, "attach the dataset made by tools/kaggle_setup_v3.py (wx_2014.npz not found under /kaggle/input)"
    return os.path.dirname(hits[0])


def main(a):
    data = find_data(); log("data", data, "| tmp", TMP)
    ed, eg, e2 = (os.path.join(TMP, d) for d in ("earth-data-v1", "earth-guide", "earth-data-v2"))
    releases((("earth-data-v1", ed), ("earth-opponents-v1", eg), ("earth-guidance-v2", eg), ("earth-data-v2", e2)))
    nwp = os.path.join(TMP, "nwp")
    for s in ("ifs", "gfs", "aifs"):                      # the training archive, as <nwp>/<system>/<system>_YYYYMM.npz
        os.makedirs(os.path.join(nwp, s), exist_ok=True)
        for f in glob.glob(os.path.join(data, f"{s}_*.npz")):
            dst = os.path.join(nwp, s, os.path.basename(f))
            if not os.path.exists(dst):
                os.symlink(f, dst)
    out = os.path.join(WORK, "runs"); os.makedirs(out, exist_ok=True)
    v1, v2 = os.path.join(data, "earth10m_best.pt"), os.path.join(data, "earth10mH_best.pt")
    assert sha(v1) == V1_SHA, "v1 checkpoint is not the pre-registered one"
    assert sha(v2) == V2_SHA, "v2 checkpoint is not the published one"
    shutil.copy(v1, os.path.join(out, "earth10m_best.pt"))
    import torch                                           # v1's weather scalers: the on-disk path must use exactly these
    sc = torch.load(v1, map_location="cpu", weights_only=False)["scalers"]["weather"]
    scp = os.path.join(TMP, "wx_scalers_v1.json"); json.dump({"mu": sc["mu"], "sd": sc["sd"]}, open(scp, "w"))
    log("weather scalers (v1)", sc["mu"], sc["sd"])
    tags = {"v3": f"earth10mA_s{a.seed}", "control": f"earth10mC_s{a.seed}"}
    for prev in glob.glob("/kaggle/input/**/runs", recursive=True):     # a previous output of this notebook: resume
        for t in tags.values():
            for suf in ("_last.pt", "_best.pt", "_hist.json", ".log"):
                src = os.path.join(prev, t + suf)
                if os.path.exists(src) and not os.path.exists(os.path.join(out, t + suf)):
                    shutil.copy(src, out); log("resume file", src)
    env = dict(os.environ, EARTH_DATA=ed, EARTH_GUIDE=eg, EARTH_V2=e2, WX_DATA=data, NWP_DATA=nwp, ATLAS_OUT=out,
               ATLAS_LOWMEM="1", ATLAS_LOWMEM_PATH=os.path.join(TMP, "wx_Z.npy"), ATLAS_WX_SCALERS=scp)
    for variant, tag in tags.items():
        if os.path.exists(os.path.join(out, f"{tag}_hist.json")):
            log(tag, "already trained"); continue
        cmd = [sys.executable, "-u", os.path.join(HERE, "train_earth_v3.py"), "--variant", variant, "--tag", tag,
               "--seed", str(a.seed), "--v1-ckpt", os.path.join(out, "earth10m_best.pt"), "--steps", str(a.steps),
               "--nwp", nwp, "--guide-dir", eg, "--extend", e2]
        log("run", " ".join(cmd[2:]))
        with open(os.path.join(out, f"{tag}.log"), "a") as lf:
            p = subprocess.Popen(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            for line in p.stdout:
                lf.write(line); lf.flush()
                if any(k in line for k in ("VAL", "resumed", "done", "Error", "Traceback", "parameters", "Killed", "scalers",
                                           "guidance weather", "present", "+ 8016", "function-preserving", "step 200 ")):
                    print(line, end="", flush=True)
            assert p.wait() == 0, f"{tag} failed (see runs/{tag}.log)"
    for t in tags.values():
        log(t, "best sha256", sha(os.path.join(out, f"{t}_best.pt")))
    res = os.path.join(WORK, f"val_india_s{a.seed}")
    cmd = [sys.executable, "-u", os.path.join(HERE, "val_india_v3.py"), "--stations", os.path.join(data, "stations.json"),
           "--wx2026", e2, "--guide", eg, "--v1", v1, "--v2", v2, "--control", os.path.join(out, f"{tags['control']}_best.pt"),
           "--v3", os.path.join(out, f"{tags['v3']}_best.pt"), "--out", res]
    subprocess.run(cmd, check=True)
    log("DONE seed", a.seed)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--steps", type=int, default=40000)
    main(ap.parse_args())

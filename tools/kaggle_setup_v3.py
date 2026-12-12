"""Run the Atlas-Earth v3 seed replicates on Kaggle (PREREG_EARTH_V3 addendum 6). Run in Colab with Drive mounted.

Kaggle credentials come only from Colab secrets, read into the environment and never printed or written to disk:
KAGGLE_API_TOKEN (an API token, kaggle CLI >= 1.8), or the legacy KAGGLE_USERNAME + KAGGLE_KEY. The Kaggle user name
for dataset and notebook ids is KAGGLE_USERNAME if set, else aditya16kumar.

  python3 tools/kaggle_setup_v3.py dataset   # Drive -> private Kaggle dataset <user>/atlas-earth-train-data (flat)
  python3 tools/kaggle_setup_v3.py push      # private GPU notebooks <user>/atlas-earth-v3-seed902 and -seed903
  python3 tools/kaggle_setup_v3.py status    # state of both notebooks
  python3 tools/kaggle_setup_v3.py fetch     # their outputs -> Drive PWM-EARTH/runs-replicates/
"""
import argparse, glob, json, os, shutil, subprocess, sys, tempfile, time

DRIVE = "/content/drive/MyDrive"
WX, NWP, RUNS = f"{DRIVE}/PWM-WX/isd", f"{DRIVE}/PWM-WX/nwp", f"{DRIVE}/PWM-EARTH/runs"
SEEDS = (902, 903)
DS = "atlas-earth-train-data"


def kaggle(*args, check=True):
    r = subprocess.run(["kaggle", *args], capture_output=True, text=True)
    out = (r.stdout + r.stderr).strip()
    print(out[-3000:], flush=True)
    if check and r.returncode:
        sys.exit(f"kaggle {' '.join(args[:2])} failed")
    return out


def user():
    if not (os.environ.get("KAGGLE_API_TOKEN") or (os.environ.get("KAGGLE_USERNAME") and os.environ.get("KAGGLE_KEY"))):
        sys.exit("set the Colab secret KAGGLE_API_TOKEN (Secrets panel, notebook access on)")
    return os.environ.get("KAGGLE_USERNAME") or "aditya16kumar"


def dataset(a):
    u = user(); d = os.path.join(tempfile.gettempdir(), "kgds"); os.makedirs(d, exist_ok=True)
    files = [os.path.join(WX, f"wx_{y}.npz") for y in range(2014, 2026)] + [os.path.join(WX, "stations.json")]
    files += sorted(glob.glob(os.path.join(NWP, "*", "*.npz")))
    files += [os.path.join(RUNS, "earth10m_best.pt"), os.path.join(RUNS, "earth10mH_best.pt")]
    missing = [f for f in files if not os.path.exists(f)]
    assert not missing, missing[:5]
    names = [os.path.basename(f) for f in files]
    assert len(set(names)) == len(names), "file names must be unique in the flat dataset"
    tot = 0
    for f in files:
        dst = os.path.join(d, os.path.basename(f))
        if not (os.path.exists(dst) and os.path.getsize(dst) == os.path.getsize(f)):
            shutil.copy(f, dst)
        tot += os.path.getsize(f)
    print(f"{len(files)} files, {tot / 1e9:.2f} GB staged", flush=True)
    json.dump({"title": "Atlas-Earth training data (private)", "id": f"{u}/{DS}", "licenses": [{"name": "other"}]},
              open(os.path.join(d, "dataset-metadata.json"), "w"))
    out = kaggle("datasets", "create", "-p", d, "-q", check=False)
    if "already" in out.lower() or "exists" in out.lower():
        kaggle("datasets", "version", "-p", d, "-m", "refresh", "-q")
    for _ in range(60):                                    # wait until Kaggle has processed it
        s = kaggle("datasets", "status", f"{u}/{DS}", check=False)
        if "ready" in s.lower():
            break
        time.sleep(30)


def push(a):
    u = user()
    for seed in SEEDS:
        d = os.path.join(tempfile.gettempdir(), f"kern{seed}"); os.makedirs(d, exist_ok=True)
        code = (
            "# Atlas-Earth v3 seed replicate (PREREG_EARTH_V3 addendum 6). Code: github.com/paradoxailab/paradox-world-model\n"
            "import subprocess, sys\n"
            "subprocess.run('rm -rf /tmp/pwm && git clone -q https://github.com/paradoxailab/paradox-world-model /tmp/pwm "
            "&& git -C /tmp/pwm log --oneline -1', shell=True, check=True)\n"
            f"subprocess.run([sys.executable, '-u', '/tmp/pwm/atlas/earth/kaggle_replicate_v3.py', '--seed', '{seed}'], check=True)\n")
        open(os.path.join(d, "run.py"), "w").write(code)
        slug = f"atlas-earth-v3-seed{seed}"
        meta = {"id": f"{u}/{slug}", "title": slug, "code_file": "run.py", "language": "python", "kernel_type": "script",
                "is_private": True, "enable_gpu": True, "enable_internet": True, "dataset_sources": [f"{u}/{DS}"],
                "kernel_sources": [], "competition_sources": []}
        if a.resume:
            meta["kernel_sources"] = [f"{u}/{slug}"]               # previous output mounted -> the runner resumes
        json.dump(meta, open(os.path.join(d, "kernel-metadata.json"), "w"))
        kaggle("kernels", "push", "-p", d)


def status(a):
    u = user()
    for seed in SEEDS:
        kaggle("kernels", "status", f"{u}/atlas-earth-v3-seed{seed}", check=False)


def fetch(a):
    u = user()
    for seed in SEEDS:
        dst = f"{DRIVE}/PWM-EARTH/runs-replicates/seed{seed}"; os.makedirs(dst, exist_ok=True)
        kaggle("kernels", "output", f"{u}/atlas-earth-v3-seed{seed}", "-p", dst, check=False)
        print("\n".join(sorted(os.path.relpath(p, dst) for p in glob.glob(os.path.join(dst, "**", "*"), recursive=True))))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["dataset", "push", "status", "fetch"])
    ap.add_argument("--resume", action="store_true", help="push: attach each notebook's previous output to resume")
    a = ap.parse_args()
    {"dataset": dataset, "push": push, "status": status, "fetch": fetch}[a.what](a)

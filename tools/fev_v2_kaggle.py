"""Atlas-TS v2 (fev-bench/PREREG_FEV_V2.md) on Kaggle: the GIFT-Eval development check, then the fev-bench run.
Run in Colab with KAGGLE_API_TOKEN in the environment (from Colab secrets; never printed).

  python3 tools/fev_v2_kaggle.py push-dev | status-dev | collect-dev
  python3 tools/fev_v2_kaggle.py push-fev | status-fev | collect-fev      (only after the dev check says GO)
"""
import json, os, subprocess, sys, tempfile

USER = os.environ.get("KAGGLE_USERNAME", "aditya16kumar")
OUT = os.environ.get("FOLLOWUP_DIR", "/content/followup")
FEV_COMMIT = "9008828"   # autogluon/fev main after Atlas-TS v1 was merged

COMMON = r'''
import glob, json, os, subprocess, sys
sh = lambda c: (print("$", c, flush=True), subprocess.run(c, shell=True, check=True))
sh("nproc; python3 --version")
sh("cd /tmp && git clone -q https://github.com/paradoxailab/paradox-world-model.git pwm && git -C /tmp/pwm log -1 --format='code commit %H'")
sh("pip install -q -e /tmp/pwm/packages/atlas_ts statsforecast")
sh("pip install -q 'fev @ git+https://github.com/autogluon/fev@__FEV__'")
'''

DEV = COMMON + r'''
sh("cd /tmp && git clone -q https://github.com/SalesforceAIResearch/gift-eval.git && pip install -q --no-deps -e /tmp/gift-eval && pip install -q gluonts==0.17.0 python-dotenv toolz orjson")
from huggingface_hub import snapshot_download
snapshot_download("Salesforce/GiftEval", repo_type="dataset", local_dir="/tmp/gift_data")
snapshot_download("PARADOXAIlabs/atlas-ts-gifteval", local_dir="/tmp/w", allow_patterns=["weights/*"])
os.environ["GIFT_EVAL"] = "/tmp/gift_data"
sh("cd /tmp/pwm/gift-eval && python3 dev_check_v2.py --weights /tmp/w/weights --wrapper ../fev-bench/atlas-ts-2/model.py --out /kaggle/working/dev_v2.csv 2>&1 | grep -v -i warn")
'''

DEVX1 = DEV.replace("--out /kaggle/working/dev_v2.csv", "--method x1 --out /kaggle/working/dev_x1.csv")

FEV = COMMON + r'''
SHARD = int("__SHARD__")
sh("cd /tmp && git clone -q https://github.com/autogluon/fev.git fevrepo && git -C /tmp/fevrepo checkout -q __FEV__")
sh("mkdir -p /tmp/fevrepo/models/atlas-ts-2 && cp /tmp/pwm/fev-bench/atlas-ts-2/model.py /tmp/fevrepo/models/atlas-ts-2/model.py")
sh(f"cd /tmp/pwm/fev-bench && python3 run_fev_shard.py --fev /tmp/fevrepo --model atlas-ts-2 --shard {SHARD} --shards 4 --out /kaggle/working 2>&1 | grep -v -i warn")
'''


BOOMLET = r'''
import json, os, subprocess
sh = lambda c: (print("$", c, flush=True), subprocess.run(c, shell=True, check=True))
sh("nvidia-smi -L; python3 --version")
sh("cd /tmp && git clone -q https://github.com/paradoxailab/paradox-world-model.git pwm && git -C /tmp/pwm log -1 --format='code commit %H'")
sh("cd /tmp && git clone -q https://github.com/SalesforceAIResearch/gift-eval.git && pip install -q --no-deps -e /tmp/gift-eval && pip install -q gluonts==0.17.0 python-dotenv toolz orjson")
from huggingface_hub import snapshot_download
names = list(json.load(open("/tmp/pwm/gift-eval/boomlet_properties.json")))
snapshot_download("Datadog/BOOM", repo_type="dataset", local_dir="/tmp/boom", allow_patterns=[f"{n}/*" for n in names])
os.environ["BOOM"] = "/tmp/boom"
sh("cd /tmp/pwm/gift-eval && python3 run_gifteval.py --mode test --suite boomlet --props boomlet_properties.json --out /kaggle/working/results/Atlas-TS 2>&1 | grep -v '^    seed' | grep -v -i warn")
'''


def kaggle(*a, check=True):
    r = subprocess.run(["kaggle", *a], capture_output=True, text=True)
    out = (r.stdout + r.stderr).strip(); print(out[-1500:], flush=True)
    if check and r.returncode:
        sys.exit("kaggle failed")
    return out


def push(slug, code, gpu=False):
    shape = {"machine_shape": "NvidiaTeslaT4"} if gpu else {}
    d = tempfile.mkdtemp()
    open(f"{d}/run.py", "w").write(code.replace("__FEV__", FEV_COMMIT))
    json.dump({"id": f"{USER}/{slug}", "title": slug, "code_file": "run.py", "language": "python", "kernel_type": "script",
               "is_private": False, "enable_gpu": gpu, "enable_internet": True, "dataset_sources": [], "kernel_sources": [],
               "competition_sources": [], **shape}, open(f"{d}/kernel-metadata.json", "w"))
    kaggle("kernels", "push", "-p", d)


def main(cmd):
    if cmd == "push-dev":
        push("atlas-ts-v2-dev-gifteval", DEV)
    elif cmd == "status-dev":
        kaggle("kernels", "status", f"{USER}/atlas-ts-v2-dev-gifteval", check=False)
    elif cmd == "collect-dev":
        d = f"{OUT}/v2dev"; os.makedirs(d, exist_ok=True)
        kaggle("kernels", "output", f"{USER}/atlas-ts-v2-dev-gifteval", "-p", d, "--file-pattern", r".*(dev_v2\.csv|\.log)$", check=False)
        import pandas as pd, numpy as np
        df = pd.read_csv(f"{d}/dev_v2.csv"); df = df[np.isfinite(df.crps_v1) & np.isfinite(df.crps_v2) & (df.crps_v1 > 0)]
        r = df.crps_v2 / df.crps_v1
        print(json.dumps(dict(configs=len(df), switched=int((df.choice != "atlas").sum()), geo_v2_over_v1=round(float(np.exp(np.log(r).mean())), 4),
                              better=int((r < 0.999).sum()), worse=int((r > 1.001).sum()),
                              switched_rows=df[df.choice != "atlas"][["config", "choice", "crps_v1", "crps_v2"]].round(4).values.tolist())))
    elif cmd == "push-devx1":
        push("atlas-ts-x1-dev-gifteval", DEVX1)
    elif cmd == "push-devx1-shards":                      # same method, configurations split over 5 kernels
        for k in range(5):
            push(f"atlas-ts-x1-dev-s{k}", DEVX1.replace("--method x1", f"--method x1 --shard {k} --shards 5")
                 .replace("dev_x1.csv", f"dev_x1_s{k}.csv"))
    elif cmd == "push-devx12-shards":                     # X1.2 (PREREG_X12.md), 5 kernels
        for k in range(5):
            push(f"atlas-ts-x12-dev-s{k}", DEVX1.replace("--method x1", f"--method x12 --shard {k} --shards 5")
                 .replace("dev_x1.csv", f"dev_x12_s{k}.csv"))
    elif cmd == "status-devx1":
        kaggle("kernels", "status", f"{USER}/atlas-ts-x1-dev-gifteval", check=False)
    elif cmd == "collect-devx1":
        d = f"{OUT}/x1dev"; os.makedirs(d, exist_ok=True)
        kaggle("kernels", "output", f"{USER}/atlas-ts-x1-dev-gifteval", "-p", d, "--file-pattern", r".*dev_x1\.csv$", check=False)
        import pandas as pd, numpy as np
        df = pd.read_csv(f"{d}/dev_x1.csv"); df = df[np.isfinite(df.crps_v1) & np.isfinite(df.crps_v2) & (df.crps_v1 > 0)]
        r = df.crps_v2 / df.crps_v1
        print(json.dumps(dict(configs=len(df), geo_x1_over_v1=round(float(np.exp(np.log(r).mean())), 4),
                              better=int((r < 0.999).sum()), worse=int((r > 1.001).sum()))))
    elif cmd == "push-boomlet":
        push("atlas-ts-boomlet", BOOMLET, gpu=True)
    elif cmd == "status-boomlet":
        kaggle("kernels", "status", f"{USER}/atlas-ts-boomlet", check=False)
    elif cmd == "push-fev":
        for k in range(4):
            push(f"atlas-ts-v2-fev-shard{k}", FEV.replace("__SHARD__", str(k)))
    elif cmd == "status-fev":
        for k in range(4):
            kaggle("kernels", "status", f"{USER}/atlas-ts-v2-fev-shard{k}", check=False)
    elif cmd == "collect-fev":
        d = f"{OUT}/v2fev"; os.makedirs(d, exist_ok=True)
        for k in range(4):
            kaggle("kernels", "output", f"{USER}/atlas-ts-v2-fev-shard{k}", "-p", d, "--file-pattern", r".*\.csv$", check=False)
        print(os.listdir(d))


if __name__ == "__main__":
    main(sys.argv[1])

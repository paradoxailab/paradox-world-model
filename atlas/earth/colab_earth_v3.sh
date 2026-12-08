#!/usr/bin/env bash
# Atlas-Earth-10M-A and Control C (atlas/PREREG_EARTH_V3.md §7 step 3): train and select both, background-safe,
# re-running resumes. No test-period data is read (training and validation end 2026-11-30).
#
#   !nohup bash /content/pwm/atlas/earth/colab_earth_v3.sh >> /content/drive/MyDrive/PWM-EARTH/colab_earth_v3.out 2>&1 &
#
set -euo pipefail
cd /content/pwm
export EARTH_DATA=/content/earth-data-v1 EARTH_GUIDE=/content/earth-guide EARTH_V2=/content/earth-data-v2
export WX_DATA=${WX_DATA:-/content/drive/MyDrive/PWM-WX/isd} NWP_DATA=${NWP_DATA:-/content/drive/MyDrive/PWM-WX/nwp}
export ATLAS_OUT=${ATLAS_OUT:-/content/drive/MyDrive/PWM-EARTH/runs}
V1_SHA=4eab8ad2ea8d444fbe5ceb8ac34e03021c0de4ee6c4edb18d32145fb9161839b      # earth10m_best.pt (Hugging Face SHA256SUMS)
mkdir -p "$EARTH_DATA" "$EARTH_GUIDE" "$EARTH_V2" "$ATLAS_OUT"
nvidia-smi --query-gpu=name,memory.total --format=csv || true
python3 - <<'EOF'
import hashlib, json, os, urllib.request
for tag, dest in (("earth-data-v1", os.environ["EARTH_DATA"]), ("earth-opponents-v1", os.environ["EARTH_GUIDE"]),
                  ("earth-guidance-v2", os.environ["EARTH_GUIDE"]), ("earth-data-v2", os.environ["EARTH_V2"])):
    rel = json.load(urllib.request.urlopen(f"https://api.github.com/repos/paradoxailab/paradox-world-model/releases/tags/{tag}"))
    for a in rel["assets"]:
        f = os.path.join(dest, a["name"]); want = (a.get("digest") or "").replace("sha256:", "")
        if not (os.path.exists(f) and os.path.getsize(f) == a["size"]):
            print("download", tag, a["name"], f"{a['size'] / 1e6:.1f} MB", flush=True)
            urllib.request.urlretrieve(a["browser_download_url"], f)
        if want:
            assert hashlib.sha256(open(f, "rb").read()).hexdigest() == want, (tag, a["name"])
print("releases ok", flush=True)
EOF
ls "$WX_DATA"/wx_20{14..25}.npz >/dev/null
got=$(sha256sum "$ATLAS_OUT/earth10m_best.pt" | cut -d' ' -f1); echo "v1 checkpoint sha256 $got"; test "$got" = "$V1_SHA"

echo "v2 checkpoint (opponent) sha256 $(sha256sum "$ATLAS_OUT/earth10mH_best.pt" | cut -d' ' -f1)"

for spec in "v3 earth10mA" "control earth10mC"; do
  set -- $spec
  if [ -f "$ATLAS_OUT/$2_hist.json" ]; then echo "$2 already trained"; continue; fi
  python3 -u atlas/earth/train_earth_v3.py --variant "$1" --tag "$2" --v1-ckpt "$ATLAS_OUT/earth10m_best.pt" --steps 40000 \
          --nwp "$NWP_DATA" --guide-dir "$EARTH_GUIDE" --extend "$EARTH_V2" 2>&1 | tee -a "$ATLAS_OUT/$2.log"
done
echo "done: v3 and Control C trained"

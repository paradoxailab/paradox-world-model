#!/usr/bin/env bash
# Post-hoc India diagnostic for Atlas-Earth-10M-H (atlas/earth/diag_india_v2.py); changes no scored result.
#
#   !nohup bash /content/pwm/atlas/earth/colab_diag_india.sh >> /content/drive/MyDrive/PWM-EARTH/colab_diag_india.out 2>&1 &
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
test -f "$ATLAS_OUT/diag_india/diag_india.json" || python3 -u atlas/earth/diag_india_v2.py --v1 "$ATLAS_OUT/earth10m_best.pt" --v2 "$ATLAS_OUT/earth10mH_best.pt" \
        --nwp "$NWP_DATA" --guide "$EARTH_GUIDE" --extend "$EARTH_V2" --out "$ATLAS_OUT/diag_india" 2>&1 | tee "$ATLAS_OUT/diag_india.log"
python3 -u atlas/earth/diag_india_nwp.py --v2 "$ATLAS_OUT/earth10mH_best.pt" --nwp "$NWP_DATA" --guide "$EARTH_GUIDE" \
        --extend "$EARTH_V2" --out "$ATLAS_OUT/diag_india" 2>&1 | tee "$ATLAS_OUT/diag_india_nwp.log"

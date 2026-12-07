#!/usr/bin/env bash
# Atlas-Earth-10M-H (atlas/PREREG_EARTH_V2.md §7 steps 4-5), one Colab cell, background-safe, re-running resumes:
#
#   from google.colab import drive; drive.mount('/content/drive')
#   !git clone -q https://github.com/paradoxailab/paradox-world-model /content/pwm 2>/dev/null || git -C /content/pwm pull -q
#   !nohup bash /content/pwm/atlas/earth/colab_earth_v2.sh >> /content/drive/MyDrive/PWM-EARTH/colab_earth_v2.out 2>&1 &
#
# Needs on Drive: PWM-WX/isd (wx_2014..2025, stations.json), PWM-WX/nwp (IFS/GFS/AIFS 2024-02..2025-12),
# PWM-EARTH/runs/earth10m_best.pt (v1, SHA-256 checked). Downloads the releases earth-data-v1, earth-opponents-v1,
# earth-guidance-v2 and earth-data-v2 (SHA-256 checked). Trains, then scores 2026 once (only when GHCNh holds November
# 2026 for at least half the stations, PREREG_EARTH_V2 §7 step 5).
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

python3 -u atlas/earth/train_earth_v2.py --v1-ckpt "$ATLAS_OUT/earth10m_best.pt" --tag earth10mH --steps 40000 \
        --nwp "$NWP_DATA" --guide-dir "$EARTH_GUIDE" 2>&1 | tee -a "$ATLAS_OUT/earth10mH.log"

if [ ! -f "$ATLAS_OUT/score_2026/RESULTS.md" ] && grep -q "done: best" "$ATLAS_OUT/earth10mH.log"; then
  last=$(python3 -c "import json; print(json.load(open('$EARTH_V2/wx_2026.json'))['last_hour_with_half_stations'])")
  echo "GHCNh 2026: last hour with half the stations reporting: $last"
  if [[ "$last" < "2026-11-30" ]]; then
    echo "not scoring yet: GHCNh does not hold November 2026 for half the stations (PREREG_EARTH_V2 §7 step 5)"; exit 0
  fi
  python3 -u atlas/earth/score_earth.py --ckpt "$ATLAS_OUT/earth10mH_best.pt" --opp "$EARTH_GUIDE" --nwp "$NWP_DATA" \
          --out "$ATLAS_OUT/score_2026" --year 2026 --extend "$EARTH_V2" --v1-opp "$ATLAS_OUT/earth10m_best.pt" \
          2>&1 | tee -a "$ATLAS_OUT/score_2026.log"
fi
echo "done: $ATLAS_OUT/earth10mH_best.pt"

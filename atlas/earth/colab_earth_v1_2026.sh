#!/usr/bin/env bash
# PREREG_EARTH_V2 addendum 2: score the frozen v1 checkpoint once on 2026 (for prediction H-8), with the same scorer,
# data, opponents and guard as the v2 run. Waits for the v2 scoring run to finish first (one scorer at a time).
#
#   !nohup bash /content/pwm/atlas/earth/colab_earth_v1_2026.sh >> /content/drive/MyDrive/PWM-EARTH/colab_earth_v1_2026.out 2>&1 &
set -euo pipefail
cd /content/pwm
export EARTH_DATA=/content/earth-data-v1 EARTH_GUIDE=/content/earth-guide EARTH_V2=/content/earth-data-v2
export WX_DATA=${WX_DATA:-/content/drive/MyDrive/PWM-WX/isd} NWP_DATA=${NWP_DATA:-/content/drive/MyDrive/PWM-WX/nwp}
export ATLAS_OUT=${ATLAS_OUT:-/content/drive/MyDrive/PWM-EARTH/runs}
V1_SHA=4eab8ad2ea8d444fbe5ceb8ac34e03021c0de4ee6c4edb18d32145fb9161839b
while pgrep -f "[c]olab_earth_v2.sh|[s]core_earth.py --ckpt .*earth10mH" >/dev/null; do sleep 60; done
test -f "$ATLAS_OUT/score_2026/RESULTS.md" || { echo "v2 2026 scoring did not finish; v1 not scored"; exit 1; }
test -f "$ATLAS_OUT/score_2026_v1/RESULTS.md" && { echo "v1 2026 already scored"; exit 0; }
got=$(sha256sum "$ATLAS_OUT/earth10m_best.pt" | cut -d' ' -f1); echo "v1 checkpoint sha256 $got"; test "$got" = "$V1_SHA"
last=$(python3 -c "import json; print(json.load(open('$EARTH_V2/wx_2026.json'))['last_hour_with_half_stations'])")
echo "GHCNh 2026: last hour with half the stations reporting: $last"
if [[ "$last" < "2026-11-30" ]]; then echo "guard: November 2026 not complete; not scoring"; exit 1; fi
python3 -u atlas/earth/score_earth.py --ckpt "$ATLAS_OUT/earth10m_best.pt" --opp "$EARTH_GUIDE" --nwp "$NWP_DATA" \
        --out "$ATLAS_OUT/score_2026_v1" --year 2026 --extend "$EARTH_V2" 2>&1 | tee -a "$ATLAS_OUT/score_2026_v1.log"
echo "done: $ATLAS_OUT/score_2026_v1"

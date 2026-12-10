#!/usr/bin/env bash
# Atlas-Earth-10M-A test (atlas/PREREG_EARTH_V3.md §7 step 5): one scoring run on 2026-12-01 -> 2027-02-28 (weather),
# then one run with frozen v2 as primary (prediction A-10). Refuses unless the test-period weather file shows at least
# half the stations reporting on or after 2027-02-28, and unless v3 and Control C have finished training.
#
#   !nohup bash /content/pwm/atlas/earth/colab_score_v3.sh >> /content/drive/MyDrive/PWM-EARTH/colab_score_v3.out 2>&1 &
#
set -euo pipefail
cd /content/pwm
export EARTH_DATA=/content/earth-data-v1 EARTH_GUIDE=/content/earth-guide EARTH_V2=/content/earth-data-v2 EARTH_V3=/content/earth-data-v3
export WX_DATA=${WX_DATA:-/content/drive/MyDrive/PWM-WX/isd} NWP_DATA=${NWP_DATA:-/content/drive/MyDrive/PWM-WX/nwp}
export ATLAS_OUT=${ATLAS_OUT:-/content/drive/MyDrive/PWM-EARTH/runs}
V1_SHA=4eab8ad2ea8d444fbe5ceb8ac34e03021c0de4ee6c4edb18d32145fb9161839b      # earth10m_best.pt (Hugging Face SHA256SUMS)
mkdir -p "$EARTH_DATA" "$EARTH_GUIDE" "$EARTH_V2" "$EARTH_V3" "$ATLAS_OUT"
nvidia-smi --query-gpu=name,memory.total --format=csv || true
python3 - <<'EOF'
import hashlib, json, os, time, urllib.request
for tag, dest in (("earth-data-v1", os.environ["EARTH_DATA"]), ("earth-opponents-v1", os.environ["EARTH_GUIDE"]),
                  ("earth-guidance-v2", os.environ["EARTH_GUIDE"]), ("earth-data-v2", os.environ["EARTH_V2"]),
                  ("earth-guidance-v3", os.environ["EARTH_GUIDE"]), ("earth-data-v3", os.environ["EARTH_V3"])):
    rel = json.load(urllib.request.urlopen(f"https://api.github.com/repos/paradoxailab/paradox-world-model/releases/tags/{tag}"))
    for a in rel["assets"]:
        f = os.path.join(dest, a["name"]); want = (a.get("digest") or "").replace("sha256:", "")
        for attempt in range(6):                                  # connection resets happen: retry with back-off
            if os.path.exists(f) and os.path.getsize(f) == a["size"]:
                break
            print("download", tag, a["name"], f"{a['size'] / 1e6:.1f} MB", flush=True)
            try:
                urllib.request.urlretrieve(a["browser_download_url"], f)
            except Exception as e:
                print("retry", a["name"], type(e).__name__, flush=True); time.sleep(10 * (attempt + 1))
        if want:
            assert hashlib.sha256(open(f, "rb").read()).hexdigest() == want, (tag, a["name"])
print("releases ok", flush=True)
EOF
ls "$WX_DATA"/wx_20{14..25}.npz >/dev/null
got=$(sha256sum "$ATLAS_OUT/earth10m_best.pt" | cut -d' ' -f1); echo "v1 checkpoint sha256 $got"; test "$got" = "$V1_SHA"
for f in earth10mA_hist.json earth10mC_hist.json; do test -f "$ATLAS_OUT/$f" || { echo "training not finished ($f missing)"; exit 1; }; done
for f in earth10mH_best.pt earth10mA_best.pt earth10mC_best.pt; do echo "$f sha256 $(sha256sum "$ATLAS_OUT/$f" | cut -d' ' -f1)"; done
last=$(python3 -c "import json; print(json.load(open('$EARTH_V3/wx_v3.json'))['last_hour_with_half_stations'])")
echo "test-period weather: last hour with half the stations reporting: $last"
if [[ "$last" < "2027-02-28" ]]; then echo "guard: February 2027 not complete; not scoring"; exit 1; fi
for primary in v3 v2; do
  out="$ATLAS_OUT/score_v3_$primary"
  if [ -f "$out/RESULTS.md" ]; then echo "$primary already scored"; continue; fi
  python3 -u atlas/earth/score_earth_v3.py --primary $primary --v3 "$ATLAS_OUT/earth10mA_best.pt" --control "$ATLAS_OUT/earth10mC_best.pt" \
          --v2 "$ATLAS_OUT/earth10mH_best.pt" --v1 "$ATLAS_OUT/earth10m_best.pt" --nwp "$NWP_DATA" --guide "$EARTH_GUIDE" \
          --extend "$EARTH_V2/wx_2026.npz" "$EARTH_V3/wx_v3.npz" --out "$out" 2>&1 | tee -a "$ATLAS_OUT/score_v3_$primary.log"
done
echo "done: $ATLAS_OUT/score_v3_v3 and score_v3_v2"

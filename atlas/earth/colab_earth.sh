#!/usr/bin/env bash
# Atlas-Earth-10M, one Colab cell (atlas/PREREG_EARTH.md §8 step 3):
#
#   from google.colab import drive; drive.mount('/content/drive')
#   !git clone -q https://github.com/paradoxailab/paradox-world-model /content/pwm 2>/dev/null || git -C /content/pwm pull -q
#   !bash /content/pwm/atlas/earth/colab_earth.sh
#
# Needs: a GPU runtime (A100 or L4; T4 works, slower); the Atlas-WX observations on Drive at PWM-WX/isd
# (stations.json, wx_2014.npz ... wx_2025.npz). Downloads the release earth-data-v1 (public), checks every file's
# SHA-256 against the release, then trains Atlas-Earth-10M and the weather-only control. Re-running resumes.
set -euo pipefail
cd /content/pwm
export EARTH_DATA=/content/earth-data-v1
export WX_DATA=${WX_DATA:-/content/drive/MyDrive/PWM-WX/isd}
export ATLAS_OUT=${ATLAS_OUT:-/content/drive/MyDrive/PWM-EARTH/runs}
mkdir -p "$EARTH_DATA" "$ATLAS_OUT"
nvidia-smi --query-gpu=name,memory.total --format=csv || true

export EARTH_OPP=${EARTH_OPP:-/content/earth-opponents-v1}
mkdir -p "$EARTH_OPP"
python3 - <<'EOF'
import hashlib, json, os, urllib.request
for tag, dest in (("earth-data-v1", os.environ["EARTH_DATA"]), ("earth-opponents-v1", os.environ["EARTH_OPP"])):
  api = f"https://api.github.com/repos/paradoxailab/paradox-world-model/releases/tags/{tag}"
  rel = json.load(urllib.request.urlopen(api))
  for a in rel["assets"]:
    f = os.path.join(dest, a["name"])
    want = (a.get("digest") or "").replace("sha256:", "")
    if not (os.path.exists(f) and os.path.getsize(f) == a["size"]):
        print("download", a["name"], f"{a['size'] / 1e6:.1f} MB", flush=True)
        urllib.request.urlretrieve(a["browser_download_url"], f)
    if want:
        got = hashlib.sha256(open(f, "rb").read()).hexdigest()
        assert got == want, (a["name"], got, want)
print(open(os.path.join(os.environ["EARTH_DATA"], "SUMMARY.md")).read())
EOF

ls "$WX_DATA"/wx_20{14..25}.npz >/dev/null   # the weather element needs 2014-2025

python3 -u atlas/earth/train_earth.py --tag earth10m --steps 120000 2>&1 | tee -a "$ATLAS_OUT/earth10m.log"
# step 4 (PREREG_EARTH §8): the single scoring run on 2025, once, on the checkpoint chosen on validation
if [ ! -f "$ATLAS_OUT/score_2025/RESULTS.md" ] && grep -q "^.*done: best" "$ATLAS_OUT/earth10m.log"; then
  python3 -u atlas/earth/score_earth.py --ckpt "$ATLAS_OUT/earth10m_best.pt" --opp "$EARTH_OPP" \
          --nwp /content/drive/MyDrive/PWM-WX/nwp --out "$ATLAS_OUT/score_2025" 2>&1 | tee -a "$ATLAS_OUT/score_2025.log"
fi
python3 -u atlas/earth/train_earth.py --tag wxonly10m --only weather --steps 120000 2>&1 | tee -a "$ATLAS_OUT/wxonly10m.log"
echo "done: $ATLAS_OUT/earth10m_best.pt and $ATLAS_OUT/wxonly10m_best.pt"

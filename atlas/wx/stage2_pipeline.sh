#!/bin/bash
# Atlas-WX Stage 2 and the 2025 test, end to end on ONE Colab runtime (A100, High RAM), in the order PREREG_WX §8 fixes:
#   1. coverage of the forecast archive (nwp_check.py)                    -> stage2/nwp_coverage.json
#   2. Stage 2 hybrid, trained on 2024 only (stage2.py train)             -> stage2/wx_s2_s700.pt, .json
#   3. test forecasts, 2025, every station, starts 00/12 UTC (predict)     -> stage2/pred/pred_<chunk>.npz
#   4. climatology 1995-2023 (score_wx.py clim)                           -> score/climatology.npy
#   5. opponents: raw and bias-corrected IFS/GFS/AIFS, MOS, persistence,
#      climatology (score_wx.py opponents)                                -> score/opp_*.npz
#   6. the 75 families + P6 CRPS, WIN/TIE/LOSS, scored once (score)      -> score/families_2025.json
#   7. the write-up (report_wx.py)                                        -> score/report/TEST_2025.md
# Memory: the forecasts are memory-mapped from local disk and observations are float16, so a 12 GB runtime is enough.
# Every step writes a .done marker in PWM-WX/stage2; run the cell again after a disconnect and it continues (training
# resumes from its last checkpoint). Progress: PWM-WX/stage2/pipeline.log.
set -u
D=${PWM_WX:-/content/drive/MyDrive/PWM-WX}
STEPS=${S2_STEPS:-100000}; Q=${S2_QUICK:-}          # test hooks (synthetic data): S2_STEPS=40 S2_QUICK=--quick
S=$D/stage2; SC=$D/score
mkdir -p "$S" "$SC"
cd "$(dirname "$0")"
say() { echo "$(date -u +%FT%TZ) $*" | tee -a "$S/pipeline.log"; }
step() {
  local name=$1; shift
  if [ -f "$S/$name.done" ]; then say "$name already done"; return 0; fi
  say "running $name"
  if "$@" >> "$S/log_$name.txt" 2>&1; then touch "$S/$name.done"; say "$name finished"
  else say "$name FAILED (see log_$name.txt)"; exit 1; fi
}
[ -f "$D/runs/wx_s1_10m_s600.pt" ] || { say "missing the selected core $D/runs/wx_s1_10m_s600.pt"; exit 1; }
for y in 2023 2024 2025; do
  [ -f "$D/isd/p6r_$y.npz" ] || { say "missing $D/isd/p6r_$y.npz: run cell D (P6 reports) first"; exit 1; }
done
step nwp_check python -u nwp_check.py --nwp "$D/nwp" --out "$S"
# forecasts cached on the runtime's local disk, memory-mapped (fits a 12 GB runtime); redone on each new runtime
say "caching the forecast archive on local disk"
python -u stage2.py cache --obs "$D/isd" --nwp "$D/nwp" $Q >> "$S/log_cache.txt" 2>&1 || { say "cache FAILED (see log_cache.txt)"; exit 1; }
step train     python -u stage2.py train --core "$D/runs/wx_s1_10m_s600.pt" --obs "$D/isd" --nwp "$D/nwp" --out "$S" \
                         --steps "$STEPS" --bs 256 --lr 1e-4 --every 2000 --patience 8 --seed 700 --val-stations 314 $Q
step predict   python -u stage2.py predict --model "$S/wx_s2_s700.pt" --obs "$D/isd" --nwp "$D/nwp" --out "$S/pred" --bs 64 $Q
step clim      python -u score_wx.py clim --obs "$D/isd" --out "$SC" --years ${S2_CLIM_YEARS:-1995-2023} $Q
step opponents python -u score_wx.py opponents --obs "$D/isd" --nwp "$D/nwp" --out "$SC" --chunk 256 $Q
step score     python -u score_wx.py score --pred "$S/pred" --out "$SC"
step report    python -u report_wx.py --families "$SC/families_2025.json" --stage2 "$S/wx_s2_s700.json" --out "$SC/report"
say "Stage 2 and the 2025 test complete: $SC/families_2025.json"

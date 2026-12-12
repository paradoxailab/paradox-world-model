---
license: apache-2.0
library_name: pytorch
tags:
- earth-system
- weather-forecasting
- air-quality
- ocean
- hydrology
- time-series
- world-model
- hybrid-nwp
- paradoxai-lab
---

# Atlas-Earth-10M-A (v3): bias-adaptive guidance, 9.94M parameters (trained, test pending)

**ParadoxAI Lab** · [paradoxailab.com](https://paradoxailab.com) · [Aditya Kumar](https://www.linkedin.com/in/aditya-kumar16/), [Anupam Singh](https://www.linkedin.com/in/anupam16singh/) (LinkedIn) ·
code and rules: [github.com/paradoxailab/paradox-world-model](https://github.com/paradoxailab/paradox-world-model) (`atlas/earth/`)

**Follow ParadoxAI Lab:** [Website](https://paradoxailab.com) · [AtlasWeb](https://atlaswebapp.paradoxailab.com) · [Substack](https://paradoxailab.substack.com) · [YouTube](https://www.youtube.com/@paradoxailab) · [Instagram](https://www.instagram.com/paradoxailab/) · [X](https://x.com/paradoxailab) · [LinkedIn](https://www.linkedin.com/company/paradoxai-lab/) · [GitHub](https://github.com/paradoxailab/paradox-world-model) · [All models](https://huggingface.co/PARADOXAIlabs) · info@paradoxailab.com

> **Not tested yet.** These weights are published **before** their test so that anyone can check later that the
> scored files are these (SHA-256 in `SHA256SUMS`). The test is 1 Dec 2026 – 28 Feb 2027 (weather), scored **once**
> after 28 Feb 2027 under the rules in
> [`atlas/PREREG_EARTH_V3.md`](https://github.com/paradoxailab/paradox-world-model/blob/main/atlas/PREREG_EARTH_V3.md).
> Until then, nothing here is a claim that v3 is better than anything.

## What it is

[Atlas-Earth-10M-H](https://huggingface.co/PARADOXAIlabs/atlas-earth-10m-h) (v2) got worse than v1 on India
weather in 2026. A diagnostic traced this mostly to **AIFS**. v2 had learned a fixed correction for AIFS's cold
afternoon bias at Indian stations, and in 2026 that bias went away. **v3 corrects each forecast by its own trailing
30-day bias at each station before the model reads it.** It also drops each forecast system at random during
training (probability 0.3).

| File | Model | Parameters | Selected step |
|---|---|---|---|
| `earth10mA_best.pt` | **Atlas-Earth-10M-A (v3)**: bias-adaptive guidance, 30 weather channels | 9,944,048 | 40,000 |
| `control/earth10mC_best.pt` | **Control C**: the v2 recipe on v3's training data (separates the fix from the extra data) | 9,942,320 | 38,000 |

SHA-256: v3 `174518c9…b532f`, Control C `82a5de1c…dc428` (full values in `SHA256SUMS` and in
[addendum 5](https://github.com/paradoxailab/paradox-world-model/blob/main/atlas/PREREG_EARTH_V3.md)). Both start from v1 (SHA-256 `4eab8ad2…839b`). Each trained 40,000 steps (AdamW, lr 3e-4, cosine, seed 901) on data
to 31 Aug 2026, with validation 1 Sep – 30 Nov 2026. GPU: Tesla T4.

## Validation (Sep–Nov 2026; chooses the checkpoint, decides nothing else)

| | Mean, 6 elements | Weather | Air | Ocean | Sea level | USCRN | Rivers |
|---|---|---|---|---|---|---|---|
| v3 | 0.20080 | 0.2053 | 0.2296 | 0.2102 | 0.1725 | 0.0973 | 0.2900 |
| Control C | 0.20088 | 0.2055 | 0.2291 | 0.2106 | 0.1721 | 0.0974 | 0.2905 |

![validation curves](figs/v3_vs_C_validation.png)

**Honest reading:** on validation, pooled over all stations, v3 and Control C are equal to within 0.2% in every
element. Validation shows no overall gain from the fix. It was built for India and for a period neither model has
seen. The ten pre-registered predictions (for example A-1: "India day-1 T, v3 beats v2", probability 0.70) are graded
only on the test.

## India validation check (exploratory; Sep–Nov 2026, 112 stations; not the test)

![India validation](figs/india_validation.png)

| Day-1 MAE, India | v1 | v2 | Control C | **v3** |
|---|---|---|---|---|
| Temperature (°C) | 1.055 | 1.166 | 0.888 | **0.869** |
| Dew point (°C) | 1.101 | 1.387 | 0.991 | 0.998 |

- v2's India warm bias (+0.64 °C) is gone in both new models; v3's is −0.02 °C.
- v3 beats Control C on India temperature by 2% (−0.020 °C, 95% interval −0.030 to −0.011). Outside India it is
  worse on dew point and sea-level pressure.
- Bias-corrected AIFS is still 0.022 °C better than v3 on India temperature.
- v3 and Control C chose their checkpoint on this period, so the comparison with v1 and v2 favours them. Details:
  [VAL_INDIA.md](https://github.com/paradoxailab/paradox-world-model/blob/main/atlas/earth/results_v3/val_india/VAL_INDIA.md).

## Use

```python
import torch
ck = torch.load("earth10mA_best.pt", map_location="cpu")   # dict: sd (weights), elements, d, heads, depths, scalers, val
```
Build the model with `atlas/earth/train_earth_v3.py` (`configure("v3")`, then `train_earth_v2.make_views_v2`) from the
GitHub repository. Inputs are station observations plus issued IFS/GFS/AIFS forecasts (see `atlas/earth/`).

## Files

`earth10mA_best.pt`, `earth10mA_hist.json`, `control/earth10mC_best.pt`, `control/earth10mC_hist.json`,
`results/` (training logs and record), `figs/`, `SHA256SUMS`.

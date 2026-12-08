---
license: apache-2.0
library_name: pytorch
tags:
- weather-forecasting
- ablation
- control
- paradoxai-lab
---

# Atlas-Earth weather-only control (9,989,650 parameters)

**ParadoxAI Lab** · [paradoxailab.com](https://paradoxailab.com) ·
[Aditya Kumar](https://www.linkedin.com/in/aditya-kumar16/), [Anupam Singh](https://www.linkedin.com/in/anupam16singh/) (LinkedIn)

**The control model for [Atlas-Earth-10M](https://huggingface.co/PARADOXAIlabs/atlas-earth-10m): the same design,
data and training budget, trained on weather only.** It answers one pre-registered question (prediction E-10 in
[`atlas/PREREG_EARTH.md`](https://github.com/paradoxailab/paradox-world-model/blob/main/atlas/PREREG_EARTH.md)): does
training one model on all seven Earth elements cost weather accuracy?

| | Weather validation error, 2024 (lower is better) |
|---|---:|
| **This control** (weather only) | **0.25077** |
| Atlas-Earth-10M (seven elements) | 0.25876 |

**Joint training cost weather 3.19%, so E-10 (limit 3%) failed.** The result is reported as a loss.
This model is a control. It was not tested on 2025 and makes no forecasting claim of its own.

| File | What it is |
|---|---|
| `wxonly10m_best.pt` | best checkpoint (120,000 steps; config and scalers inside) |
| `wxonly10m_hist.json` | validation history |
| `train_wxonly10m.log` | training log |
| `SHA256SUMS` | SHA-256 of every file |

Code: [`atlas/earth/train_earth.py`](https://github.com/paradoxailab/paradox-world-model/blob/main/atlas/earth/train_earth.py)
(`--only weather`). Family overview: [MODELS_ALL.md](https://github.com/paradoxailab/paradox-world-model/blob/main/MODELS_ALL.md).

---

## Follow the work

| | |
|---|---|
| Website | [paradoxailab.com](https://paradoxailab.com) |
| Atlas, live | [atlaswebapp.paradoxailab.com](https://atlaswebapp.paradoxailab.com) |
| Hugging Face | [huggingface.co/PARADOXAIlabs](https://huggingface.co/PARADOXAIlabs) |
| GitHub | [github.com/paradoxailab](https://github.com/paradoxailab) |
| X | [@paradoxailab](https://x.com/paradoxailab) |
| LinkedIn | [ParadoxAI Lab](https://www.linkedin.com/company/paradoxai-lab/) |
| YouTube | [@paradoxailab](https://www.youtube.com/@paradoxailab) |
| Substack | [paradoxailab.substack.com](https://paradoxailab.substack.com) |
| Instagram | [@paradoxailab](https://www.instagram.com/paradoxailab/) |
| Email | info@paradoxailab.com |
| Co-founders | [Aditya Kumar](https://www.linkedin.com/in/aditya-kumar16/) · [Anupam Singh](https://www.linkedin.com/in/anupam16singh/) (LinkedIn) |


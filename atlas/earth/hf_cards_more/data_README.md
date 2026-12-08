---
license: other
license_name: per-source
license_link: https://github.com/paradoxailab/paradox-world-model/blob/main/DATA_SOURCES.md
tags:
- weather
- air-quality
- ocean
- hydrology
- earth-observation
- forecasting
- paradoxai-lab
pretty_name: Atlas-Earth data
---

# Atlas-Earth data: observations, opponent forecasts and guidance

**ParadoxAI Lab** · [paradoxailab.com](https://paradoxailab.com) ·
[Aditya Kumar](https://www.linkedin.com/in/aditya-kumar16/), [Anupam Singh](https://www.linkedin.com/in/anupam16singh/) (LinkedIn)

The exact files that [Atlas-Earth-10M](https://huggingface.co/PARADOXAIlabs/atlas-earth-10m) and
[Atlas-Earth-10M-H](https://huggingface.co/PARADOXAIlabs/atlas-earth-10m-h) were trained and scored on. They are
mirrored here unchanged from the GitHub releases of
[paradox-world-model](https://github.com/paradoxailab/paradox-world-model/releases), with the same SHA-256.

| Folder | GitHub release | What it holds |
|---|---|---|
| `earth-data-v1/` | `earth-data-v1` | observations 2014–2025 at the frozen sites: air (1,281 monitors, 481 in India), ocean buoys, tide gauges, rivers, USCRN, slow indices |
| `earth-data-v2/` | `earth-data-v2` | 2026-01-01 → 2026-11-30 for the same sites, including the 8,791 weather stations (the v2 test year) |
| `earth-opponents-v1/` | `earth-opponents-v1` | 2025 opponent forecasts: CAMS, ECMWF WAM, GFS-Wave, GFS radiation and soil |
| `earth-guidance-v2/` | `earth-guidance-v2` | 2026 IFS/GFS/AIFS 00 UTC runs at the weather stations, plus GFS-Wave, GFS land, CAMS, WAM |

The 2014–2025 hourly weather observations (GHCNh, 8,791 stations) are not mirrored here, because of their size. They
are rebuilt by `atlas/wx/` in the repository.

**Sources and licences:** NOAA (GHCNh, NDBC, USCRN, GFS, GFS-Wave: public domain), OpenAQ (CPCB and other networks;
CC BY 4.0), UHSLC, USGS (public domain), ECMWF open data (IFS, AIFS; CC BY 4.0), Copernicus CAMS and ECMWF WAM via
Open-Meteo (CC BY 4.0, with attribution), NASA GISTEMP, NOAA PSL/CPC/GML, NSIDC, Rutgers, IITM. Attribute the
original providers when you use these files. Details:
[DATA_SOURCES.md](https://github.com/paradoxailab/paradox-world-model/blob/main/DATA_SOURCES.md).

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


# Atlas-Earth-10M: 2025 test, summary (ParadoxAI Lab, 6 December 2026)

The single scoring run of [`PREREG_EARTH.md`](../../PREREG_EARTH.md) step 4, on the checkpoint chosen on 2024
validation (step 116,000 of 120,000; 9,889,808 parameters; trained from scratch, no NWP input, seed 800, Colab T4,
addendum 5). Every family and opponent is in [`RESULTS.md`](RESULTS.md) and [`results.json`](results.json); this page
only summarises them. Model: [huggingface.co/PARADOXAIlabs/atlas-earth-10m](https://huggingface.co/PARADOXAIlabs/atlas-earth-10m). Logs: [`train_earth10m.log`](train_earth10m.log), [`score_2025.log`](score_2025.log), weather-only control [`train_wxonly10m.log`](train_wxonly10m.log).

**Headline: 155 WIN · 33 TIE · 48 LOSS across 236 comparisons. India next-day air quality (PM2.5, NO₂, O₃) beats
CAMS raw and bias-corrected, near zero-shot. Weather loses to bias-corrected NWP; waves lose to GFS-Wave and ECMWF WAM.**

![Atlas-Earth-10M 2025 results by element](figs/earth_2025_by_element.png)

![India next-day PM2.5: Atlas-Earth-10M against each opponent](figs/india_pm25_day1.png)

**WIN** = lower MAE, Holm-adjusted p < 0.01 and the site-block bootstrap 95% interval excludes 0; **LOSS** the mirror;
otherwise **TIE**. Slow indices have one series each, so their verdicts are indicative (monthly DM test only).

## Totals: 236 element × variable × region × lead × opponent cells

| Element | WIN | TIE | LOSS | Opponents |
|---|---:|---:|---:|---|
| Weather (T, Td, WS, WD, SLP; day 1) | 38 | 11 | **31** | IFS, GFS, AIFS (raw and bias-corrected), persistence, climatology |
| Air (PM2.5, NO₂, O₃; India zero-shot) | 28 | 2 | 0 | CAMS day 1 (raw, bias-corrected; India), persistence, climatology |
| Ocean (wave height, period, SST) | 15 | 1 | **8** | GFS-Wave, ECMWF WAM day 1 (raw, bias-corrected), persistence, climatology |
| Sea level | 19 | 5 | 0 | harmonic tide, tide + surge persistence (raw, bias-corrected), persistence, climatology |
| Sunlight (3-h mean GHI) | 4 | 0 | **2** | GFS DSWRF (raw, bias-corrected), persistence |
| Soil / USCRN | 32 | 0 | 0 | GFS soil (raw, bias-corrected), persistence, climatology |
| Rivers (USA) | 4 | 0 | 0 | persistence, climatology only |
| Slow indices (indicative) | 15 | 14 | **7** | damped persistence, persistence, climatology |
| **All** | **155** | **33** | **48** | |

## Where it loses (all 48 are in RESULTS.md)

- **Weather against NWP.** With no NWP input, Atlas-Earth-10M loses on day-1 temperature and dew point to
  bias-corrected IFS, GFS and AIFS and to raw AIFS outside India (dew point also to raw IFS), and in India to
  bias-corrected IFS and AIFS on temperature and to bias-corrected AIFS on dew point. Outside India it loses to every
  NWP system, raw or corrected, on sea-level pressure and wind direction. It wins on wind speed against raw NWP
  everywhere and against every opponent in India.
- **Waves.** Day-1 and days-2–3 wave height lose to GFS-Wave and ECMWF WAM (raw and bias-corrected); days-2–3 period
  loses to GFS-Wave.
- **Sunlight** loses to bias-corrected GFS DSWRF on day 1 and days 2–3 (wins against raw GFS).
- **Slow indices:** CO₂ and NH snow cover lose to damped persistence; Arctic sea ice months 1–3 loses to it.

## India

| Family (day 1) | Result |
|---|---|
| Temperature | WIN against raw IFS (−0.36 °C), raw GFS (−0.66), raw AIFS (−0.06), bias-corrected GFS (−0.04), persistence, climatology; **LOSS** against bias-corrected IFS (+0.12) and AIFS (+0.26) |
| Dew point | WIN against all but bias-corrected IFS (TIE) and AIFS (**LOSS**, +0.13 °C) |
| Wind speed | WIN against all 8 opponents (the only India weather family won outright) |
| Wind direction | LOSS against raw IFS, GFS, AIFS and bias-corrected AIFS |
| Sea-level pressure | TIE against all NWP (95 stations) |
| PM2.5 / NO₂ / O₃ (481 monitors, zero-shot) | WIN against raw and bias-corrected CAMS, persistence and climatology (e.g. PM2.5 18.8 vs 29.8 µg/m³ raw CAMS, 25.6 bias-corrected) |
| Sea level (4 gauges) | WIN against tide alone; TIE against tide + surge persistence |

Ocean buoys: none of the qualifying buoys is in Indian waters, so ocean is scored for the rest of the world only.

## Predictions (PREREG_EARTH §7)

| | Prediction | P | Outcome |
|---|---|---|---|
| E-1 | India day-1 T: WIN against raw IFS, GFS, AIFS | 0.80 | **held** |
| E-2 | Worse than Atlas-WX Stage 2 on India day-1 T | 0.85 | **held, indicative only**: Atlas-WX Stage 2 was not in this scoring pass; against the common opponents it beat bias-corrected IFS by 0.15 °C (00 and 12 UTC starts), where Atlas-Earth loses by 0.12 °C (00 UTC starts) |
| E-3 | India day-1 PM2.5: WIN against raw CAMS | 0.80 | **held** |
| E-4 | … against bias-corrected CAMS | 0.50 | **held** |
| E-5 | Day-1 wave height: WIN against raw GFS-Wave | 0.35 | **failed** (LOSS, +0.05 m) |
| E-6 | Day-1 sea level: WIN against tide + surge persistence | 0.45 | **held** in the rest of the world (−22 mm); TIE in India (4 gauges) |
| E-7 | Rivers days 1–3: WIN against the National Water Model | 0.30 | **not tested** (NWM not fetched) |
| E-8 | Sunlight day 1: WIN against raw GFS DSWRF | 0.55 | **held** (loses to bias-corrected GFS) |
| E-9 | Niño 3.4 months 1–3: TIE or LOSS against damped persistence | 0.70 | **held** (TIE) |
| E-10 | Joint training within 3% of weather-only on 2024 weather validation | 0.50 | **failed, narrowly**: Atlas-Earth-10M weather validation 0.25876 (step 116,000) vs weather-only 0.25077 (step 116,000, same design, size class 9,989,650, seed and schedule) — joint training is **3.19% worse** on weather (limit 3%). The weather-only run was resumed once from its step-88,000 checkpoint on an L4 after its runtime ended ([`train_wxonly10m.log`](train_wxonly10m.log)) |

## Not tested

Listed by the scorer: STOFS (sea level), National Water Model and GloFAS forecasts (rivers), IRI ENSO plume (slow).
Also not tested, though named in §4: **Atlas-WX Stage 2** (not run in this pass; the scorer did not list it — an
omission, noted here), **FGN2 / WeatherNext 2, FourCastNet v2, Aurora 1.0** (2025 forecasts not obtained), IFS ssrd
(sunlight).

## Claim check (§6)

§6 allows "the most accurate site-level forecast of <variable> at <lead band> in <region> among the systems tested"
only where every §4 opponent of that family was tested and beaten. That holds for:

- **Air, India, day 1: PM2.5, NO₂ and O₃** (raw and bias-corrected CAMS, persistence, climatology all WIN; the model
  saw almost no Indian air data in training, addendum 2);
- **Soil, USA, day 1 and days 2–3: soil moisture at 5 and 10 cm and soil temperature at 5 cm** (raw and bias-corrected
  GFS soil, persistence, climatology all WIN). Lead bands as scored: §5 named days 1–3 and 4–10 for soil, but the
  soil element forecasts 72 h, so the scorer used day 1 and days 2–3; noted as a deviation from §5.

It does not hold for any weather family (Atlas-WX Stage 2, FGN2, FourCastNet v2 and Aurora untested, and losses to
bias-corrected NWP), for sea level (STOFS untested), rivers (NWM untested), waves or sunlight (losses), or the slow
indices. These are statements about the systems listed above on these sites in 2025, not about any other system; no
"best in the world" claim is made.

---

**Follow ParadoxAI Lab:** [Website](https://paradoxailab.com) · [AtlasWeb](https://atlaswebapp.paradoxailab.com) · [Substack](https://paradoxailab.substack.com) · [YouTube](https://www.youtube.com/@paradoxailab) · [Instagram](https://www.instagram.com/paradoxailab/) · [X](https://x.com/paradoxailab) · [LinkedIn](https://www.linkedin.com/company/paradoxai-lab/) · [Hugging Face](https://huggingface.co/PARADOXAIlabs) · [GitHub](https://github.com/paradoxailab) · [info@paradoxailab.com](mailto:info@paradoxailab.com)

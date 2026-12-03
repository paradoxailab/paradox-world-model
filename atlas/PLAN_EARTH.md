# Atlas-Earth: plan to forecast the Earth elements that change physically, and test it fairly (ParadoxAI Lab, 4 Dec 2026)

Written before any Atlas-Earth data is downloaded. The pre-registration (`PREREG_EARTH.md`: splits, opponents, statistics,
claim rule, predictions with probabilities) follows once the archives below have been checked one by one, as was done
for Atlas-WX (`PLAN_WX.md` → `PREREG_WX.md`). The Atlas-WX live test (`PREREG_WX.md`, live addendum) is not touched:
its model stays frozen for its 90 days.

## 1. What Atlas-Earth covers, and what it does not

Two speeds, one model family:

Weather (temperature, dew point, wind, pressure, rain at the 8,791 Atlas-WX stations) is the first element; the rest:

| Element | What is forecast | Truth (free, real observations) | Strongest public opponent we can score at the same places and hours |
|---|---|---|---|
| **Ocean waves and sea temperature** | significant wave height, dominant period, sea-surface temperature at buoys; 1–5 days | NOAA NDBC buoys (real-time feed and archive) | NOAA GFS-Wave (AWS archive), ECMWF WAM (IFS open data, wave stream), Open-Meteo marine archive |
| **Sea level** | water level and storm surge (level minus astronomical tide) at tide gauges; 1–5 days | NOAA CO-OPS gauges (US), UHSLC fast-delivery gauges (worldwide) | NOAA's official tide predictions; NOAA STOFS / ETSS surge forecasts (AWS archive) |
| **Rivers and floods** | daily river discharge; 1–10 days | USGS gauges (~8,000, legacy and new APIs both answer) | NOAA National Water Model (AWS archive, US), GloFAS (Copernicus; archived forecasts need an account), persistence |
| **Air chemistry** | PM2.5, NO₂, ozone at monitors; 1–5 days | OpenAQ archive on AWS (no key), US AirNow files (AWS) | CAMS global (Open-Meteo; archived runs via the Copernicus ADS account), local bias correction |
| **Sunlight** | surface solar radiation (GHI), hourly; 1–3 days | NOAA USCRN (~140 stations), SURFRAD (7) | GFS DSWRF (AWS archive), IFS ssrd (open data), bias-corrected |
| **Soil** | soil moisture and temperature at 5–20 cm; 1–10 days | NOAA USCRN | GFS soil moisture, persistence |
| **Slow: El Niño / sea temperature** | Niño 3.4 anomaly, 1–9 months | NOAA PSL / CPC ONI, OISST v2.1 (AWS) | the IRI ENSO plume (dynamical and statistical models, archived), damped persistence |
| **Slow: sea ice** | Arctic and Antarctic extent, days to months | NSIDC Sea Ice Index (URL to be re-checked) | SIPN Sea Ice Outlook submissions, damped anomaly persistence |
| **Slow: CO₂** | Mauna Loa and global CO₂, months to a year | NOAA GML | Met Office annual CO₂ forecast, trend + seasonal cycle |
| **Slow: global warming** | global mean temperature anomaly, months to a year | NASA GISTEMP v4, NOAA GlobalTemp | Met Office annual global temperature forecast, persistence + trend |
| **Slow: snow** | Northern Hemisphere snow cover, monthly | Rutgers Global Snow Lab | climatology, persistence |

**Monitoring only — never forecast:** earthquakes (USGS feed) and volcanic activity (Smithsonian weekly report). No
method, ours or anyone's, has shown skill at predicting when and where an earthquake will happen; Atlas shows these
events, it never forecasts them, and no Atlas material may say otherwise.

**Not claimed:** "best Earth model in the world", or skill on gridded global fields (the same rule as Atlas-WX). Claims
are made only element by element, at the places and hours scored, with every loss published next to every win.

## 2. Sources checked from a GitHub runner (4 Dec 2026, `earth/probe_earth.py`)

Answered: NDBC station table, real-time and latest-obs feeds; GFS-Wave index (AWS); Open-Meteo marine, flood and air
quality; OISST bucket; CO-OPS water levels and tide predictions; UHSLC; USGS legacy and new APIs; OpenAQ archive bucket;
AirNow files; USCRN and SURFRAD directories; GFS index with DSWRF; NOAA GML CO₂ (daily and global monthly); Niño 3.4
(PSL), ONI (CPC); IRI plume page; GISTEMP; NOAA GlobalTemp; Rutgers snow; SIPN; USGS earthquakes; Smithsonian volcanoes.

Second probe (`earth/probe_earth2.py`): GFS-Wave archive answers back to at least Sep 2024 (HTSGW, PERPW, DIRPW, WVHGT);
NDBC's historical stdmet archive lists years from 1987; the National Water Model bucket starts at 2025-01-01; the STOFS
bucket has archive and hindcast folders; OpenAQ's archive holds one file per location per day; AirNow files go back to
2016; Open-Meteo answered 2025 dates for marine (ECMWF WAM), flood (GloFAS) and air quality (CAMS); USCRN 2025 hourly
files, the UHSLC hourly list and the CO-OPS water-level station list all answered. Still not found: the IRI plume
archive and the Met Office CO₂ forecast page (moved), and the NSIDC daily file (the folder listed nothing).

To re-check: IFS open data (wave stream and the ssrd index both answered 503 that minute); NDBC historical archive path
(404 for the URL tried); NSIDC Sea Ice Index file name (404). Unreachable: India-WRIS (timed out). Need an account the
lab owner signs up for himself: Copernicus ADS (CAMS archived runs), CEMS EWDS (GloFAS archived forecasts), NASA Earthdata
(SMAP, GRACE), BSRN, ISMN, GRDC, CPCB.

## 3. Model: Atlas-Earth, the lab's flagship

**Atlas-Earth is the lab's flagship model** (decided 4 Dec 2026): one general model of every Earth element above, weather
included, in the way one language model covers every topic. Weather comes in as a full element (the Atlas-WX stations
and data); the Atlas-WX model in the live test stays frozen, and Atlas-Earth is tested separately.

The aim is a general model whose skill grows with size and data, and the test of that is a **scaling study**,
pre-registered: the same design at about 25M, 100M and 400M parameters (1B if compute allows), trained on the same data,
with each element's test error plotted against size. Whether error keeps falling with size is the finding, reported
either way; it is never described as "the GPT-3 of Earth" or any such comparison in public material — the numbers speak.

Design: one shared core with a small encoder and head per element (the Atlas-100M design), trained from scratch on
these observations only. Each element's forecast also reads the strongest opponent's issued forecast for that place
(the H2 "hybrid" form that won for Atlas-WX), and, where weather drives the element (waves, surge, rivers, sunlight,
soil, air), the frozen Atlas-WX forecast. Slow elements are monthly series with few samples (Niño 3.4 since 1950 is
about 900 months), so they get their own head and a month-of-year embedding; the plan expects their margins over the
IRI plume or the Met Office to be small and says so in the predictions.

## 4. Tests (fixed in `PREREG_EARTH.md`)

- **Fast elements:** train to 2023, choose on 2024, test once on 2025 (as Atlas-WX); then a live test with forecasts
  committed before the weather, like `wx-live`.
- **Slow elements:** hindcasts, train to 2014, test once on 2015–2025 against the opponents' archived forecasts for the
  same months; then live monthly forecasts committed in advance.
- Every opponent raw and bias-corrected (30-day trailing mean error per site × lead); persistence and climatology always.
- WIN / TIE / LOSS by paired tests with family-wise correction, as `PREREG_WX.md` §5.

## 4b. AI weather models as opponents (added 4 Dec 2026)

Google DeepMind FGN2 (WeatherNext 2; archive 2022–present after the data request form, which the lab owner submits),
NVIDIA FourCastNet v2 (open weights; run by us daily from the same start data) and Microsoft Aurora 1.0 (open weights,
MIT; run by us on a GPU) are scored for the weather element, and for Atlas-WX's live test by an addendum written before
any live score. IMD publishes these three only as chart images with no archive, so IMD's pages are not used to score.

## 5. Order of work

1. Re-check the three failed URLs; list each archive's years, sites and variables (addendum to this plan).
2. Write `PREREG_EARTH.md` and commit it before any download.
3. Fetchers per element (GitHub runners reach these sources; this workspace does not).
4. Train on Colab or a free GPU; select on 2024; one scoring run on 2025.
5. Publish results with losses; start the live runs.

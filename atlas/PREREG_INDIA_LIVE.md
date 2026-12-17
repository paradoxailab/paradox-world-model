# Pre-registration: India city live scoreboard (weather and air quality)

Written 12 Dec 2026, before any score below has been computed. Code: `atlas/live_india/build_feed.py`; runner:
`.github/workflows/india-live.yml`; output: branch `india-live`, file `site/india_live.json`, shown on
paradoxailab.com/live. The rules below change only by a dated addendum at the end of this file, and an addendum never
changes a number already published.

## 1. What this is, and what it is not

A **public daily check** of two products for 43 Indian cities (`atlas/live_india/cities.json`):

1. **Station weather.** Atlas-WX Stage 2 forecasts, issued twice a day by the existing live runner (`wx-live`, model
   SHA-256 `b248be46…7c51`, frozen). Nothing here runs a new model or changes the runner.
2. **City air quality (PM2.5).** Observed city PM2.5 and the CAMS forecast now. An Atlas PM2.5 forecast joins the
   board only when a frozen model runs daily from its own pre-registered runner; until then the page says so.

It is **not** the registered Atlas-WX live test (`PREREG_WX.md`, live addendum). That test still runs for 90 days,
on 4,299 stations, verified on GHCNh, scored once at the end, and nothing in it changes because of this board. This
board uses a 43-station subset of the same forecast files and verifies on real-time METAR, so its numbers can differ
from the registered test's. Where they differ, the registered test is the result.

## 2. Weather scoreboard

- **Forecasts.** Every file on the release `wx-live` since the first live forecast (3 Dec 2026). The **issue time** of a
  forecast is the commit time of its manifest on the branch `wx-live-log`. Forecasts already issued before this file
  was written are included (backfill): they were committed with proof of time and no score had been computed.
- **Observations.** Real-time METAR from the Iowa Environmental Mesonet for the station's matched ICAO code
  (`atlas/wx/live/iem_match.json`): per hour, the report nearest the top of the hour within 30 minutes. Bounds:
  T −40…55 °C, Td −50…40 °C and Td ≤ T + 0.5, wind speed 0…60 m/s.
- **Windows.** Day 1 = valid hours in (issue, issue + 24 h]; day 2 = (issue + 24 h, issue + 48 h]. Only hours after
  issue are scored.
- **Variables.** Temperature (T), dew point (Td), wind speed (WS). Metric: mean absolute error (MAE), own units.
- **Opponents, each paired with Atlas-WX on the hours where both have a value and an observation exists:**
  raw ECMWF IFS, raw NOAA GFS and raw ECMWF AIFS as stored in the forecast file (the runs Atlas-WX itself read; IFS and
  GFS every 3 h, AIFS every 6 h); **bias-corrected IFS** (IFS minus its mean error at that city and UTC hour of day over
  the 30 days before the issue time, from this board's own pairs observed before the issue time; used only when at
  least 10 such pairs exist); and **persistence** (the observation 24 h before the valid hour).
- **Summary.** For each opponent, variable and day: MAE of both, the difference, and a 95% interval from a bootstrap
  over issue days (2,000 resamples). Labels: "Atlas-WX lower" if the interval is below zero, "opponent lower" if above,
  "too close to call" otherwise. Two windows: the last 30 days and since 3 Dec 2026. Per city: day-1 T MAE of Atlas-WX
  and of each opponent.
- **Every comparison is shown**, including the ones Atlas-WX loses. No superlative is made from this board.

## 3. Air-quality board

- **Observed city PM2.5.** OpenAQ v3: reference monitors (`is_monitor`) within 20 km of the city centre that reported
  PM2.5 in the last 7 days, the 6 nearest at most; hourly averages from `/sensors/{id}/hours`; values outside 0…1,000
  µg/m³ dropped. City hourly value = mean of the monitors reporting that hour; city daily mean (IST calendar day) needs
  at least 18 hours.
- **CAMS forecast.** CAMS global PM2.5 (ECMWF Copernicus), served by the Open-Meteo air-quality API, at the city
  centre. The day-1 forecast for IST day D is the last fetch made before 00:00 IST on D; its daily mean over D is scored.
- **Persistence.** The mean of the last 24 observed city hours before that same fetch.
- **Metric.** MAE of the daily mean, µg/m³, with the same bootstrap and labels as §2, last 30 days and since start.
- **Atlas PM2.5** is added by addendum only when its daily runner and frozen model exist; it is then scored with these
  same rules from its first issued forecast, with no backfill.

## 4. Predictions (graded on the 30-day window at 11 Mar 2027)

| ID | Prediction | P(held) |
|---|---|---|
| L-1 | Day-1 T: Atlas-WX MAE lower than raw IFS over the 43 cities | 0.80 |
| L-2 | Day-1 T: Atlas-WX MAE lower than bias-corrected IFS | 0.55 |
| L-3 | Day-1 Td: Atlas-WX MAE lower than raw IFS | 0.75 |
| L-4 | Day-1 T: Atlas-WX lower than persistence | 0.90 |
| L-5 | Day-1 PM2.5: CAMS (raw) MAE lower than persistence | 0.30 |

## Addenda

### Addendum 1 — 17 Dec 2026: Atlas PM2.5 joins the air-quality board

Written before the first Atlas PM2.5 forecast is issued. §3's last bullet allows this; nothing already published changes.

- **Model.** Atlas-Earth-10M (v1), `earth10m_best.pt` from Hugging Face `PARADOXAIlabs/atlas-earth-10m`, SHA-256
  `4eab8ad2ea8d444fbe5ceb8ac34e03021c0de4ee6c4edb18d32145fb9161839b`, frozen since its registered 2025 test
  (`PREREG_EARTH.md`). Only its air element is used. Its inputs are the last 72 hours of hourly PM2.5, NO2 and O3 at a
  monitor and at its 7 nearest monitors of the training set; no weather, CAMS or other forecast goes in. The runner stops
  if the checkpoint's SHA-256 differs.
- **Runner.** `atlas/live_india/air_atlas.py`, workflow `.github/workflows/india-air.yml`, once a day at about 17:45 UTC
  (23:15 IST), and on any manual run. The issue time of a forecast is the commit time of its file on the branch
  `india-live` (`aq/atlas/`).
- **Monitors.** The model's 481 Indian training monitors (`atlas/live_india/air_sites_v1.json`, from the release
  `earth-data-v1`). A forecast is made at each of them within 20 km of a city centre (194 monitors, 34 cities at the time
  of writing). Inputs come live from the OpenAQ API by the same location ids: hourly averages labelled by the start of
  the hour, NO2 and O3 converted to µg/m³ with the training conversions, values outside −1…5,000 dropped, as in
  training. The last input hour is the last complete UTC hour before the run; missing hours stay missing (masked).
- **City forecast.** The mean, hour by hour, of the median forecasts of those monitors. The 9 cities with no training
  monitor within 20 km get no Atlas forecast.
- **Scoring.** §3's rules. The day-1 forecast for IST day D is the last Atlas issue before 00:00 IST on D (within 24 h),
  averaged over D's hours, against the observed city daily mean. It is compared with CAMS and persistence on the same
  city-days only. Scored from the first issued forecast, with no backfill.
- **Predictions** (graded on the 30-day window at 11 Mar 2027): L-6, Atlas next-day PM2.5 MAE lower than CAMS (raw),
  P = 0.70; L-7, Atlas lower than persistence, P = 0.45.
- **Schedule note (same day, before the first forecast).** The daily run is set to 15:41 UTC (21:11 IST), not 17:45 UTC,
  so that a GitHub start delay of up to about 2.5 hours still commits before 00:00 IST. A push of the runner's code also
  issues a forecast. Neither changes which forecast is scored: the last one committed before 00:00 IST on D.
- **Why v1 and not v3.** v3's registered test covers December 2026 to February 2027 and is scored once, in March;
  scoring v3 here would be interim scoring. v1's test is finished.

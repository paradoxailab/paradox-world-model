"""Development probe (publishes nothing): which Earth-element observation archives, real-time feeds and opponent
forecast archives answer from a GitHub runner, before PLAN_EARTH.md is written. For each URL: HTTP status, bytes, time,
and the first line. No keys: sources that need an account are listed as such, not tried."""
import time, urllib.request, urllib.error, datetime as dt

UA = {"User-Agent": "ParadoxAI-Lab research (contact.paradoxailab@gmail.com)"}
d = dt.datetime.utcnow() - dt.timedelta(days=2); D = d.strftime("%Y%m%d"); Y = d.year
y1 = (d - dt.timedelta(days=400)).strftime("%Y%m%d")

URLS = {
    # ---- ocean -----------------------------------------------------------------------------------------------
    "ndbc station table": "https://www.ndbc.noaa.gov/data/stations/station_table.txt",
    "ndbc historical stdmet 46042 2024": "https://www.ndbc.noaa.gov/data/historical/stdmet/46042h2024.txt.gz",
    "ndbc realtime 46042": "https://www.ndbc.noaa.gov/data/realtime2/46042.txt",
    "ndbc latest_obs (all buoys)": "https://www.ndbc.noaa.gov/data/latest_obs/latest_obs.txt",
    "ifs wave (open data, AWS)": f"https://ecmwf-forecasts.s3.amazonaws.com/{D}/00z/ifs/0p25/wave/{D}000000-24h-wave-fc.index",
    "gfs wave (AWS)": f"https://noaa-gfs-bdp-pds.s3.amazonaws.com/gfs.{D}/00/wave/gridded/gfswave.t00z.global.0p25.f024.grib2.idx",
    "open-meteo marine (ecmwf_wam025)": "https://marine-api.open-meteo.com/v1/marine?latitude=37.75&longitude=-122.84&hourly=wave_height&models=ecmwf_wam025&past_days=2",
    "oisst v2.1 daily (AWS)": f"https://noaa-cdr-sea-surface-temp-optimum-interpolation-pds.s3.amazonaws.com/?list-type=2&prefix=data/v2.1/avhrr/{Y}&max-keys=3",
    # ---- sea level -------------------------------------------------------------------------------------------
    "co-ops tide gauge water level 9414290": f"https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?station=9414290&product=water_level&datum=MSL&units=metric&time_zone=gmt&format=csv&begin_date={D}&range=24",
    "co-ops tide prediction 9414290": f"https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?station=9414290&product=predictions&datum=MSL&units=metric&time_zone=gmt&format=csv&begin_date={D}&range=24",
    "uhslc fast delivery hourly": "https://uhslc.soest.hawaii.edu/data/csv/fast/hourly/h001.csv",
    # ---- rivers ----------------------------------------------------------------------------------------------
    "usgs nwis iv (legacy)": "https://waterservices.usgs.gov/nwis/iv/?format=json&sites=01646500&parameterCd=00060&period=P1D",
    "usgs water data api (new)": "https://api.waterdata.usgs.gov/ogcapi/v0/collections/daily/items?monitoring_location_id=USGS-01646500&parameter_code=00060&limit=3&f=json",
    "open-meteo flood (glofas)": "https://flood-api.open-meteo.com/v1/flood?latitude=25.6&longitude=85.1&daily=river_discharge&past_days=5&forecast_days=5",
    "india-wris": "https://indiawris.gov.in/wris/",
    # ---- air chemistry ---------------------------------------------------------------------------------------
    "openaq archive (AWS, no key)": "https://openaq-data-archive.s3.amazonaws.com/?list-type=2&prefix=records/csv.gz/locationid=8118/year=2025/&max-keys=3",
    "open-meteo air quality (cams)": "https://air-quality-api.open-meteo.com/v1/air-quality?latitude=28.63&longitude=77.22&hourly=pm2_5,nitrogen_dioxide,ozone&past_days=2&domains=cams_global",
    "airnow files (AWS)": f"https://s3-us-west-1.amazonaws.com//files.airnowtech.org/airnow/{Y}/{D}/HourlyData_{D}00.dat",
    # ---- sun, soil -------------------------------------------------------------------------------------------
    "uscrn hourly (solar, soil moisture)": f"https://www.ncei.noaa.gov/pub/data/uscrn/products/hourly02/{Y}/",
    "surfrad (gml)": f"https://gml.noaa.gov/aftp/data/radiation/surfrad/Boulder_CO/{Y}/",
    "ifs ssrd in open data index": f"https://ecmwf-forecasts.s3.amazonaws.com/{D}/00z/ifs/0p25/oper/{D}000000-24h-oper-fc.index",
    "gfs dswrf in idx": f"https://noaa-gfs-bdp-pds.s3.amazonaws.com/gfs.{D}/00/atmos/gfs.t00z.pgrb2.0p25.f024.idx",
    # ---- slow / climate --------------------------------------------------------------------------------------
    "nsidc sea ice index daily (north)": "https://noaadata.apps.nsidc.org/NOAA/G02135/north/daily/data/N_seaice_extent_daily_v3.0.csv",
    "noaa gml co2 daily mauna loa": "https://gml.noaa.gov/webdata/ccgg/trends/co2/co2_daily_mlo.txt",
    "noaa gml co2 global monthly": "https://gml.noaa.gov/webdata/ccgg/trends/co2/co2_mm_gl.txt",
    "nino3.4 (psl)": "https://psl.noaa.gov/data/correlation/nina34.anom.data",
    "cpc oni": "https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt",
    "iri enso plume": "https://iri.columbia.edu/our-expertise/climate/forecasts/enso/current/?enso_tab=enso-sst_table",
    "nasa gistemp global": "https://data.giss.nasa.gov/gistemp/tabledata_v4/GLB.Ts+dSST.csv",
    "noaa global temp (ncei)": "https://www.ncei.noaa.gov/access/monitoring/climate-at-a-glance/global/time-series/globe/land_ocean/1/0/1850-2026/data.csv",
    "rutgers snow cover": "https://climate.rutgers.edu/snowcover/files/moncov.nhland.txt",
    "sipn sea ice outlook": "https://www.arcus.org/sipn/sea-ice-outlook",
    # ---- monitoring only (no forecast claims) ----------------------------------------------------------------
    "usgs earthquakes (week)": "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/all_week.csv",
    "smithsonian volcano (weekly)": "https://volcano.si.edu/news/WeeklyVolcanoRSS.xml",
}
NEEDS_ACCOUNT = ["Copernicus ADS (CAMS archived forecasts)", "CEMS EWDS (GloFAS archived forecasts)", "NASA Earthdata (SMAP, GRACE)",
                 "BSRN radiation", "ISMN soil moisture", "GRDC river discharge", "CPCB/India data portals"]

for k, u in URLS.items():
    t = time.time()
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60) as r:
            b = r.read(400000); code = r.status
    except urllib.error.HTTPError as e:
        b, code = e.read(300), e.code
    except Exception as e:
        b, code = str(e).encode(), -1
    txt = b.decode("utf-8", "replace")
    first = txt.strip().splitlines()[0][:150] if txt.strip() else ""
    extra = ""
    if "index" in k or "idx" in k:
        for p in ("ssrd", "DSWRF", "swh", "HTSGW", "mwp", "PERPW"):
            if p in txt:
                extra += f" has:{p}"
    print(f"{code:>4}  {len(b):>7}B  {time.time() - t:5.1f}s  {k:40s} {first!r}{extra}", flush=True)
print("\nneeds an account (owner signs up; not tried):", "; ".join(NEEDS_ACCOUNT))

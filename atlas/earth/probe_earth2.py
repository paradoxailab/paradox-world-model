"""Development probe 2 (publishes nothing): re-check the URLs that failed in probe_earth.py and find each archive's reach
(oldest year) for the opponents, before PREREG_EARTH.md is written."""
import re, time, urllib.request, urllib.error, datetime as dt

UA = {"User-Agent": "ParadoxAI-Lab research (contact.paradoxailab@gmail.com)"}


def get(u, n=300000):
    t = time.time()
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60) as r:
            return r.status, r.read(n).decode("utf-8", "replace"), time.time() - t
    except urllib.error.HTTPError as e:
        return e.code, e.read(300).decode("utf-8", "replace"), time.time() - t
    except Exception as e:
        return -1, str(e), time.time() - t


def show(k, u, pat=None, n=300000):
    c, txt, s = get(u, n)
    hits = sorted(set(re.findall(pat, txt)))[:12] if pat else []
    first = txt.strip().splitlines()[0][:140] if txt.strip() else ""
    print(f"{c:>4} {s:5.1f}s {k:44s} {first!r}" + (f"\n        found: {hits}" if pat else ""), flush=True)
    return c, txt


for back in (3, 5, 30, 400, 800):
    D = (dt.datetime.utcnow() - dt.timedelta(days=back)).strftime("%Y%m%d")
    c, t = show(f"ifs oper index {D}", f"https://ecmwf-forecasts.s3.amazonaws.com/{D}/00z/ifs/0p25/oper/{D}000000-24h-oper-fc.index",
                r'"param": "(ssrd|ssr|str|sd|swvl1|stl1)"')
    show(f"ifs wave index {D}", f"https://ecmwf-forecasts.s3.amazonaws.com/{D}/00z/ifs/0p25/wave/{D}000000-24h-wave-fc.index",
         r'"param": "(swh|mwp|mwd|pp1d|mp2)"')
    show(f"gfs wave idx {D}", f"https://noaa-gfs-bdp-pds.s3.amazonaws.com/gfs.{D}/00/wave/gridded/gfswave.t00z.global.0p25.f024.grib2.idx",
         r":(HTSGW|PERPW|DIRPW|WVHGT):")
show("ndbc historical stdmet listing", "https://www.ndbc.noaa.gov/data/historical/stdmet/", r'46042h(\d{4})', 3000000)
show("ndbc stdmet 46042 2024 (other name)", "https://www.ndbc.noaa.gov/view_text_file.php?filename=46042h2024.txt.gz&dir=data/historical/stdmet/")
show("nsidc G02135 north daily dir", "https://noaadata.apps.nsidc.org/NOAA/G02135/north/daily/data/", r'(N_\w+\.csv)')
show("nsidc G02135 root", "https://noaadata.apps.nsidc.org/NOAA/G02135/", r'href="([^"]+)"')
show("nwm archive (AWS) 2025", "https://noaa-nwm-pds.s3.amazonaws.com/?list-type=2&prefix=nwm.20251201/medium_range_mem1/&max-keys=3", r"<Key>([^<]+)</Key>")
show("nwm retro/bucket root", "https://noaa-nwm-pds.s3.amazonaws.com/?list-type=2&delimiter=/&max-keys=5", r"<Prefix>([^<]+)</Prefix>")
show("stofs (AWS)", "https://noaa-gestofs-pds.s3.amazonaws.com/?list-type=2&delimiter=/&max-keys=10", r"<Prefix>([^<]+)</Prefix>")
show("openaq archive locations 2025 sample", "https://openaq-data-archive.s3.amazonaws.com/?list-type=2&prefix=records/csv.gz/locationid=8118/year=2025/&max-keys=20", r"<Key>([^<]+)</Key>")
show("airnow archive oldest", "https://s3-us-west-1.amazonaws.com//files.airnowtech.org/airnow/2016/20160101/HourlyData_2016010100.dat")
show("open-meteo previous runs air quality", "https://air-quality-api.open-meteo.com/v1/air-quality?latitude=28.63&longitude=77.22&hourly=pm2_5&start_date=2025-01-01&end_date=2025-01-02")
show("open-meteo marine 2025 archive", "https://marine-api.open-meteo.com/v1/marine?latitude=37.75&longitude=-122.84&hourly=wave_height&start_date=2025-01-01&end_date=2025-01-02&models=ecmwf_wam025")
show("open-meteo flood 2025 archive", "https://flood-api.open-meteo.com/v1/flood?latitude=38.9&longitude=-77.1&daily=river_discharge&start_date=2025-01-01&end_date=2025-01-10")
show("iri enso plume archive", "https://iri.columbia.edu/our-expertise/climate/forecasts/enso/archive/", r'(20\d\d-\w+)')
show("met office co2 forecast", "https://www.metoffice.gov.uk/research/climate/seasonal-to-decadal/long-range/forecasts/co2-forecast")
show("uscrn hourly 2025 listing", "https://www.ncei.noaa.gov/pub/data/uscrn/products/hourly02/2025/", r'(CRNH0203-2025-\w+\.txt)', 3000000)
show("uhslc fast hourly station list", "https://uhslc.soest.hawaii.edu/data/csv/fast/hourly/", r'(h\d{3}\.csv)', 3000000)
show("co-ops stations (water level)", "https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations.json?type=waterlevels", r'"id": ?"(\d+)"', 3000000)

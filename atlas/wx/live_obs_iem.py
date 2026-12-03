"""Real-time observations for the Atlas-WX live test: METAR reports from the Iowa Environmental Mesonet (IEM) ASOS
archive, for the stations matched once in live/iem_match.json (live/match_iem.py; frozen before the first live forecast).

GHCNh, the training data, is published about 5 days late, so live inputs come from the same METAR reports a few minutes
after they are sent. Each value is turned into the training's units and per-hour selection:

  T, Td    tmpf, dwpf (F -> C)
  WD       drct (degrees)
  WS       sknt (knots -> m/s)
  SLP      mslp (hPa, the SLP remark, mostly North America); where it is missing and the station is at most 50 m above
           sea level, the altimeter setting (QNH, inHg -> hPa), which equals sea-level pressure within a few tenths of a
           hPa that low; otherwise missing
  P        p01m (mm in the hour), US networks only (elsewhere METARs carry no amounts and P is missing)

Per hour: the report nearest the top of the hour, variable by variable (as fetch_ghcnh_all.hourly). QC as live_wx: physical
bounds and Td <= T + 0.5. Stations with no match get no observations of their own (their neighbours may have some).
"""
import csv, io, json, os, re, time, urllib.request
from concurrent.futures import ThreadPoolExecutor

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MATCH = os.path.join(HERE, "live", "iem_match.json")
IEM = "https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py"
UA = {"User-Agent": "ParadoxAI-Lab research (contact.paradoxailab@gmail.com)"}
US_NET = re.compile(r"^[A-Z]{2}_ASOS$")                    # US state networks (IA_ASOS); countries are XX__ASOS


def _get(url, tries=6):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=300) as r:
                return r.read().decode("utf-8", "replace")
        except Exception as e:                             # 429 (too many requests): wait a minute or more
            err = e; time.sleep((60 + 30 * k) if "429" in str(e) else (5 + 10 * k))
    raise RuntimeError(f"IEM request failed after {tries} tries: {err}")


def _num(x):
    try:
        return float(x) if x not in ("", "M", None) else np.nan
    except ValueError:
        return np.nan


def network_rows(net, t0, t1):
    """All routine and special METARs of one IEM network between two datetime64[m] (UTC)."""
    f = lambda t: str(np.datetime64(t, "m")).replace(" ", "T") + "Z"
    q = (f"{IEM}?network={net}&data=tmpf&data=dwpf&data=drct&data=sknt&data=mslp&data=alti&data=p01m&tz=Etc/UTC"
         f"&format=onlycomma&latlon=no&missing=empty&trace=0.0001&report_type=3&report_type=4&sts={f(t0)}&ets={f(t1)}")
    return list(csv.DictReader(io.StringIO(_get(q))))


def fetch_obs_iem(stations, w0, w1, T0, workers=2, match_path=MATCH):
    """-> V [N, w1 - w0, 6] raw (T, Td, WD, WS, SLP, P), R6 [N, w1 - w0] (all missing: METARs carry no 6 h amounts
    outside North America's remarks, which IEM does not expose), matched [N] bool, summary dict.
    Hours are counted since T0 (numpy datetime64[h])."""
    M = json.load(open(match_path))["match"]
    N, H = len(stations), w1 - w0
    V = np.full((N, H, 6), np.nan, np.float32); OFF = np.full((N, H, 6), 99, np.int16)
    R6 = np.full((N, H), np.nan, np.float32)
    idx, nets = {}, {}
    for i, st in enumerate(stations):
        m = M.get(st["id"])
        if m:
            idx.setdefault(m["iem"], []).append(i); nets.setdefault(m["net"], set()).add(m["iem"])
    elev = np.array([st.get("elev") if st.get("elev") is not None else 9999 for st in stations], np.float32)
    t0 = T0 + np.timedelta64(w0, "h") - np.timedelta64(30, "m"); t1 = T0 + np.timedelta64(w1, "h") + np.timedelta64(30, "m")
    t0m = np.datetime64(T0, "m")
    got = {"networks": len(nets), "reports": 0, "failed_networks": []}

    def one(net):
        try:
            return net, network_rows(net, t0, t1)
        except Exception as e:
            return net, e

    def results():
        failed = []
        with ThreadPoolExecutor(workers) as ex:
            for net, rows in ex.map(one, sorted(nets)):
                if isinstance(rows, Exception):
                    failed.append(net); print(f"  {net}: {rows} (retried at the end)", flush=True)
                else:
                    yield net, rows
        for net in failed:                                 # one at a time, after a pause
            time.sleep(90)
            yield one(net)

    for k, (net, rows) in enumerate(results()):
            if isinstance(rows, Exception):
                got["failed_networks"].append(net); print(f"  {net}: {rows}", flush=True); continue
            us = bool(US_NET.match(net))
            for r in rows:
                ii = idx.get(r.get("station"))
                if not ii:
                    continue
                try:
                    tm = np.datetime64(r["valid"].replace(" ", "T"), "m")
                except ValueError:
                    continue
                mins = int((tm - t0m) / np.timedelta64(1, "m"))
                h = (mins + 30) // 60; off = abs(mins - h * 60)
                if not (w0 <= h < w1):
                    continue
                tf, df_, dd, ff = _num(r.get("tmpf")), _num(r.get("dwpf")), _num(r.get("drct")), _num(r.get("sknt"))
                slp, alt, p1 = _num(r.get("mslp")), _num(r.get("alti")), _num(r.get("p01m"))
                vals = [(tf - 32) / 1.8, (df_ - 32) / 1.8, dd, ff * 0.514444, slp, p1 if us else np.nan]
                got["reports"] += 1
                for i in ii:
                    v = list(vals)
                    if not np.isfinite(v[4]) and np.isfinite(alt) and elev[i] <= 50:
                        v[4] = alt * 33.8639
                    for j in range(6):
                        if np.isfinite(v[j]) and off < OFF[i, h - w0, j]:
                            V[i, h - w0, j] = v[j]; OFF[i, h - w0, j] = off
            if k % 25 == 0:
                print(f"  IEM network {k + 1}/{len(nets)}", flush=True)
    matched = np.zeros(N, bool)
    for ii in idx.values():
        matched[ii] = True
    got["matched_stations"] = int(matched.sum())
    return V, R6, matched, got

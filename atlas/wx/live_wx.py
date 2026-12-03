"""Atlas-WX live test runner (atlas/PREREG_WX.md §2 "Live", §8 step 5, and the live addendum of 3 Dec 2026).

Each run makes ONE Atlas-WX forecast for all 8,791 frozen stations, from a start hour s, exactly as in the 2025 test:
the last 48 h of observations at each station and its 15 neighbours, plus the freshest IFS, GFS and AIFS runs issued at
least 6 h before s (run r = ((s - 6) // 12) * 12), and the Stage 2 model published on Hugging Face. It saves:

  forecast_<s>.npz  median [stations, leads, 6] (T, Td, WD, WS, SLP, P6; own units), p6_q10 / p6_q90 [stations, leads],
                    the issued IFS/GFS/AIFS values at the stations [3, steps, stations, 6] (the raw opponents, as issued),
                    leads, steps, run, start, station ids, the model's SHA-256 and the observation coverage
  manifest_<s>.json the file's SHA-256 and the facts above (committed to the `wx-live-log` branch: the commit time proves
                    the forecast existed before the weather; only leads valid after that time are scored)

Observations (--obs iem, the default; live addendum): real-time METAR reports from the Iowa Environmental Mesonet for
the 4,299 stations matched in live/iem_match.json (live_obs_iem.py). GHCNh (--obs ghcnh) is posted about 5 days late
and is used only to verify, after the 90 days. Start hour s (iem): the latest 00/12 UTC hour at least 3 h ago (12 h
earlier if under half of the matched stations reported a temperature in the 3 h ending at it). QC: physical bounds and
Td <= T + 0.5 (the training QC's monthly 8-MAD screen is not applied live: a stated deviation).

  python atlas/wx/live_wx.py forecast --model wx_s2_s700.pt --out live_out [--now 2026-12-03T15:00]
  python atlas/wx/live_wx.py selftest           # synthetic data, no network: shapes and plumbing only
"""
import argparse, datetime as dt, hashlib, json, os, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stage2 as S2                                        # noqa: E402
import run_atlas_wx as W                                   # noqa: E402

STATIONS = os.path.join(HERE, "live", "stations.json")
MIN_COVER = 0.40                                           # share of stations with a T report in the 3 h ending at s
BOUNDS = {0: (-90, 60), 1: (-100, 60), 2: (0, 360), 3: (0, 75), 4: (860, 1090), 5: (0, 500)}   # T Td WD WS SLP P


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def hours_of(t):
    """numpy datetime64 -> hours since S2.T0."""
    return int((np.datetime64(t, "h") - S2.T0) / np.timedelta64(1, "h"))


def as_time(h):
    return S2.T0 + np.timedelta64(int(h), "h")


# ---------------------------------------------------------------- observations
def station_obs(sid, years, w0, w1, tmp):
    """One station's hourly values [w1 - w0, 6] (T, Td, WD, WS, SLP, P raw) and 6 h reports [w1 - w0] for hours
    [w0, w1) since T0."""
    import fetch_ghcnh_all as G
    import fetch_ghcnh_p6 as G6
    v = np.full((w1 - w0, 6), np.nan, np.float32); r6 = np.full(w1 - w0, np.nan, np.float32)
    last = -1                                              # latest hour (since T0) with a temperature in the file
    for y in years:
        b = G.http(f"{G.BASE}/hourly/access/by-year/{y}/parquet/GHCNh_{sid}_{y}.parquet")
        if not b:
            continue
        p = os.path.join(tmp, f"{sid}_{y}.parquet")
        open(p, "wb").write(b)
        y0 = hours_of(np.datetime64(f"{y}-01-01T00"))
        h, x, _ = G.hourly(p, y)
        if len(h) and np.isfinite(x[:, 0]).any():
            last = max(last, int(y0 + h[np.isfinite(x[:, 0])].max()))
        k = (y0 + h >= w0) & (y0 + h < w1)
        v[y0 + h[k] - w0] = x[k]
        h6, x6, _ = G6.p6_year(p, y)
        k = (y0 + h6 >= w0) & (y0 + h6 < w1)
        r6[y0 + h6[k] - w0] = x6[k]
        os.remove(p)
    return qc(v), r6, last


def qc(v):
    """Physical bounds and Td <= T + 0.5 on [..., 6] raw values (in place)."""
    for j, (lo, hi) in BOUNDS.items():
        bad = np.isfinite(v[..., j]) & ((v[..., j] < lo) | (v[..., j] > hi)); v[bad, j] = np.nan
    bad = np.isfinite(v[..., 0]) & np.isfinite(v[..., 1]) & (v[..., 1] > v[..., 0] + 0.5); v[..., 1][bad] = np.nan
    return v


def fetch_obs(ids, w0, w1, workers=48):
    """[N, w1 - w0, 6] raw values and [N, w1 - w0] 6 h reports, hours [w0, w1) since T0."""
    years = sorted({as_time(w0).astype(object).year, as_time(w1 - 1).astype(object).year})
    V = np.full((len(ids), w1 - w0, 6), np.nan, np.float32); R6 = np.full((len(ids), w1 - w0), np.nan, np.float32)
    LAST = np.full(len(ids), -1, np.int64)
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(workers) as ex:
        for i, (v, r6, last) in enumerate(ex.map(lambda s: station_obs(s, years, w0, w1, tmp), ids)):
            V[i], R6[i], LAST[i] = v, r6, last
            if i % 1000 == 0:
                print(f"obs {i}/{len(ids)}", flush=True)
    ok = LAST >= 0
    print(f"stations with a {years[-1]} temperature: {int(ok.sum())}/{len(ids)}", flush=True)
    if ok.any():
        for q in (10, 25, 50, 75, 90, 99):
            print(f"  latest temperature report, {q}th percentile: {as_time(int(np.percentile(LAST[ok], q)))}", flush=True)
    return V, R6


def standardise(V, R6, pad):
    """Raw values -> Z [N, T + pad, 6] float16 like S2.load_obs (P6 = hourly sum, else the 6 h report)."""
    v = V.copy()
    p6 = S2.p6_from_hourly(v[..., 5])
    v[..., 5] = np.where(np.isfinite(p6), p6, R6)
    Z = np.full((v.shape[0], v.shape[1] + pad, 6), np.nan, np.float16)
    Z[:, :v.shape[1]] = ((v - S2.SC_MU) / S2.SC_SD).astype(np.float16)
    return torch.from_numpy(Z)


def pick_start(V, w0, now_h):
    """Latest 00/12 UTC hour s <= now - 3 h whose 3 h window ending at s has a T report at >= MIN_COVER of stations."""
    s = (now_h - 3) // 12 * 12
    while s - 3 >= w0 + 53:
        cov = float(np.isfinite(V[:, s - 2 - w0:s + 1 - w0, 0]).any(1).mean())
        print(f"  start {as_time(s)}: coverage {cov:.3f}", flush=True)
        if cov >= MIN_COVER:
            return s, cov
        s -= 12
    raise SystemExit("no start hour with enough observations in the window")


def pick_start_rt(V, w0, now_h, matched):
    """Real-time inputs: the latest 00/12 UTC hour at least 3 h ago; if fewer than half of the matched stations have a
    temperature report in the 3 h ending at it, one step (12 h) back, at most twice."""
    s = (now_h - 3) // 12 * 12
    for _ in range(3):
        cov = float(np.isfinite(V[matched, s - 2 - w0:s + 1 - w0, 0]).any(1).mean()) if matched.any() else 0.0
        print(f"  start {as_time(s)}: coverage of matched stations {cov:.3f}", flush=True)
        if cov >= 0.5:
            return s, cov
        s -= 12
    raise SystemExit("real-time observations missing at the last three start hours")


# ---------------------------------------------------------------- issued forecasts
def fetch_nwp(system, run, lat, lon, workers=16):
    """[steps, N, 6] in the fetch order (T, Td, WS, WD, SLP, P accumulated) of one issued run."""
    import fetch_nwp_runs as F
    interp = F.Interp(lat, lon)
    steps = [x for x in F.STEPS if x <= 168]
    out = np.full((len(steps), len(lat), 6), np.nan, np.float32)
    todo = list(range(len(steps)))
    for rnd in range(3):
        with ThreadPoolExecutor(workers) as ex:
            for j, x in zip(todo, ex.map(lambda j: F.one(system, run, steps[j], interp), todo)):
                out[j] = x
        todo = [j for j in todo if np.isnan(out[j, :, 0]).all()]
        if not todo:
            break
        time.sleep(20)
    return out, np.array(steps)


def live_nwp(values, run_h, steps):
    """An S2.NWP for one issued run held in memory (values [steps, N, 6] in the fetch order)."""
    o = object.__new__(S2.NWP)
    v = values[..., S2.NWP_ORDER].astype(np.float16)                       # -> T, Td, WD, WS, SLP, P
    o.V = np.ascontiguousarray(v.transpose(1, 0, 2)[:, None])             # [N, 1, S, 6]
    steps = np.asarray(steps, np.int64); o.steps = steps
    o.ridx = np.full(run_h // 12 + 1, -1, np.int64); o.ridx[run_h // 12] = 0
    maxl = int(steps[-1])
    i1 = np.searchsorted(steps, np.arange(maxl + 1)).clip(0, len(steps) - 1)
    i0 = np.where(steps[i1] == np.arange(maxl + 1), i1, (i1 - 1).clip(0))
    w = np.where(i1 == i0, 0.0, (np.arange(maxl + 1) - steps[i0]) / np.maximum(steps[i1] - steps[i0], 1))
    o.i0, o.i1, o.w, o.maxl = i0, i1, w.astype(np.float32), maxl
    return o


# ---------------------------------------------------------------- the forecast
class LiveData(S2.Data):
    """S2.Data over an observation window that starts at hour w0 (since T0) instead of T0."""
    def __init__(self, Z, w0, *a, **k):
        super().__init__(Z, *a, **k); self.w0 = w0

    def batch(self, s_st, s, blk):
        L, B = W.L, len(s)
        ids = self.nb[s_st]
        past = s[:, None] - L + 1 + torch.arange(L)[None]
        valid = s[:, None] + 24 * blk[:, None] + 1 + torch.arange(S2.BH)[None]
        w = self.Z[ids[:, :, None], (past - self.w0)[:, None, :]].float()
        m = torch.isfinite(w).float(); w = torch.nan_to_num(w)
        off = int((S2.T0 - W.START) / np.timedelta64(1, "h"))
        tp = W.time_feats(past[:, 0] + off, L); tv = W.time_feats(valid[:, 0] + off, S2.BH)
        K = ids.shape[1]
        ext_f = torch.zeros(B, K, S2.BH, S2.EXTRA)
        ext_f[:, 0, :, :len(S2.SYSTEMS) * S2.NV] = torch.cat([n.forcing(s, valid, s_st) for n in self.nwps], -1)
        ext_f[:, :, :, -1] = (blk.float() / (S2.BLOCKS - 1))[:, None, None]
        uc = torch.cat([tp[:, None].expand(-1, K, -1, -1), torch.zeros(B, K, L, S2.EXTRA)], -1)
        uf = torch.cat([tv[:, None].expand(-1, K, -1, -1), ext_f], -1)
        out = dict(yc=w, mc=m, uc=uc, uf=uf, geo=self.geo[s_st], static=self.st[ids])
        return {k: v.to(S2.DEV) for k, v in out.items()}


def forecast(model, D, s, N, bs=256):
    blk_of, h_of = S2.lead_index()
    med = np.full((N, len(S2.LEADS), 6), np.nan, np.float32)
    q10 = np.full((N, len(S2.LEADS)), np.nan, np.float32); q90 = q10.copy()
    sd, mu = torch.from_numpy(S2.SC_SD).to(S2.DEV)[:, None], torch.from_numpy(S2.SC_MU).to(S2.DEV)[:, None]
    with torch.no_grad():
        for b in range(S2.BLOCKS):
            sel = np.where(blk_of == b)[0]
            for i in range(0, N, bs):
                st = torch.arange(i, min(N, i + bs)); ss = torch.full_like(st, s)
                d = D.batch(st, ss, torch.full_like(st, b))
                q, _, _ = model(d["yc"] * d["mc"], d["mc"], d["uc"], d["uf"], d["geo"], None, d["static"])
                q = q[:, 0, h_of[sel]] * sd + mu
                q[:, :, 5] = q[:, :, 5].clamp(min=0)
                q = q.cpu().numpy()
                med[i:i + len(st), sel] = q[..., 1]
                q10[i:i + len(st), sel] = q[:, :, 5, 0]; q90[i:i + len(st), sel] = q[:, :, 5, 2]
            print(f"block {b + 1}/{S2.BLOCKS}", flush=True)
    return med, q10, q90


def run(a):
    st = json.load(open(a.stations)); ids = [x["id"] for x in st]
    if a.limit:
        st, ids = st[:a.limit], ids[:a.limit]
    lat = np.array([x["lat"] for x in st], np.float32); lon = np.array([x["lon"] for x in st], np.float32)
    elev = np.array([x["elev"] for x in st], np.float32)
    now = np.datetime64(a.now, "h") if a.now else np.datetime64(dt.datetime.now(dt.timezone.utc).replace(tzinfo=None), "h")
    now_h = hours_of(now)
    t0 = time.time(); obs_info = {}
    if a.obs == "iem":                                                     # real-time METAR (the live addendum)
        import live_obs_iem as IE
        w1 = now_h + 1; w0 = (now_h - 3) // 12 * 12 - 24 - 72               # room for two steps back and 72 h of history
        V, R6, matched, obs_info = IE.fetch_obs_iem(st, w0, w1, S2.T0, workers=a.iem_workers)
        V = qc(V)
        s, cov = pick_start_rt(V, w0, now_h, matched)
        obs_info["matched_with_T_in_48h"] = int((np.isfinite(V[:, s - 47 - w0:s + 1 - w0, 0]).any(1) & matched).sum())
    else:                                                                  # GHCNh (posted about 5 days late)
        w1 = now_h + 1; w0 = (now_h - 3) // 12 * 12 - 5 * 24
        V, R6 = fetch_obs(ids, w0, w1, a.workers)
        s, cov = pick_start(V, w0, now_h)
    r = ((s - S2.LATENCY) // 12) * 12
    print(f"start {as_time(s)}  T coverage {cov:.3f}  run {as_time(r)}  obs {time.time() - t0:.0f}s", flush=True)
    raw, steps = {}, None
    for sysname in S2.SYSTEMS:
        runt = as_time(r).astype(object)
        raw[sysname], steps = fetch_nwp(sysname, runt, lat, lon)
        print(f"{sysname}: T present {np.isfinite(raw[sysname][..., 0]).mean():.3f}", flush=True)
    keep = s + 1 - w0                                                      # nothing after s enters the forecast
    Z = standardise(V[:, :keep], R6[:, :keep], pad=S2.BLOCKS * S2.BH + 2)
    D = LiveData(Z, w0, lat, lon, elev, [live_nwp(raw[k], r, steps) for k in S2.SYSTEMS])
    model = S2.load_any(a.model).to(S2.DEV).eval()
    med, q10, q90 = forecast(model, D, s, len(ids), a.bs)
    return save(a.out, dict(median=med.astype(np.float16), p6_q10=q10.astype(np.float16), p6_q90=q90.astype(np.float16),
                            nwp=np.stack([raw[k] for k in S2.SYSTEMS]).astype(np.float16), leads=S2.LEADS, steps=steps,
                            stations=np.array(ids)),
                dict(start=str(as_time(s)), run=str(as_time(r)), made_from_obs_until=str(as_time(s)), t_coverage=round(cov, 4),
                     observations=("real-time METAR, Iowa Environmental Mesonet (live/iem_match.json)" if a.obs == "iem"
                                   else "GHCNh"), obs_info=obs_info,
                     systems=S2.SYSTEMS, nwp_t_present={k: round(float(np.isfinite(raw[k][..., 0]).mean()), 4) for k in raw},
                     model=os.path.basename(a.model), model_sha256=sha256(a.model), stations=len(ids),
                     run_started_utc=str(now), runner=os.environ.get("GITHUB_RUN_ID", "local")))


def save(out, arrays, meta):
    os.makedirs(out, exist_ok=True)
    tag = meta["start"].replace(":", "").replace("-", "")[:11]          # e.g. 20261203T00
    f = os.path.join(out, f"forecast_{tag}.npz")
    np.savez_compressed(f, **arrays, meta=json.dumps(meta))
    meta = dict(meta, file=os.path.basename(f), sha256=sha256(f), bytes=os.path.getsize(f),
                variables=["T", "Td", "WD", "WS", "SLP", "P6"], scored_leads="only leads valid after the commit time")
    json.dump(meta, open(os.path.join(out, f"manifest_{tag}.json"), "w"), indent=1)
    print(json.dumps(meta), flush=True)
    return f


def selftest(a):
    """No network: synthetic observations and forecasts, a small random widened core; checks every shape."""
    torch.manual_seed(0); np.random.seed(0)
    N = 40
    lat = np.random.uniform(-60, 70, N).astype(np.float32); lon = np.random.uniform(-180, 180, N).astype(np.float32)
    elev = np.zeros(N, np.float32)
    now_h = S2.hr("2026-12-03T15"); w0 = (now_h - 3) // 12 * 12 - 5 * 24; w1 = now_h + 1
    V = np.full((N, w1 - w0, 6), np.nan, np.float32)
    V[..., 0] = 15 + np.random.randn(N, w1 - w0); V[..., 1] = 8; V[..., 2] = 180; V[..., 3] = 4; V[..., 4] = 1013
    V[:, -10:, 0] = np.nan                                                  # publication delay
    s, cov = pick_start(V, w0, now_h)
    r = ((s - S2.LATENCY) // 12) * 12
    import fetch_nwp_runs as F
    steps = np.array([x for x in F.STEPS if x <= 168])
    raw = {k: np.stack([np.full((len(steps), N), x, np.float32) for x in (16, 9, 5, 200, 1012, 0.0)], -1) for k in S2.SYSTEMS}
    Z = standardise(V[:, :s + 1 - w0], np.full((N, s + 1 - w0), np.nan, np.float32), pad=S2.BLOCKS * S2.BH + 2)
    D = LiveData(Z, w0, lat, lon, elev, [live_nwp(raw[k], r, steps) for k in S2.SYSTEMS])
    core = W.sized(200_000, L=W.L, H=24, C=5, U=4, lat_steps=6, spatial=True, geo_dim=3, static=4, fill="interp")
    model = S2.widen(core).to(S2.DEV).eval()
    med, q10, q90 = forecast(model, D, s, N, bs=16)
    assert med.shape == (N, len(S2.LEADS), 6) and np.isfinite(med).all(), med.shape
    assert np.isfinite(q10).all() and (q90 >= 0).all()
    tmp = tempfile.mkdtemp(); mp = os.path.join(tmp, "m.pt"); torch.save(dict(sd=model.state_dict(), cfg=model.cfg), mp)
    f = save(tmp, dict(median=med.astype(np.float16), p6_q10=q10.astype(np.float16), p6_q90=q90.astype(np.float16),
                       nwp=np.stack([raw[k] for k in S2.SYSTEMS]).astype(np.float16), leads=S2.LEADS, steps=steps,
                       stations=np.array([f"X{i}" for i in range(N)])),
             dict(start=str(as_time(s)), run=str(as_time(r)), t_coverage=cov, model_sha256=sha256(mp)))
    z = np.load(f); assert z["median"].shape == (N, len(S2.LEADS), 6) and z["nwp"].shape == (3, len(steps), N, 6)
    print(f"SELFTEST OK: start {as_time(s)} (coverage {cov:.2f}), run {as_time(r)}, forecast {med.shape}, T day-1 "
          f"mean {med[:, :24, 0].mean():.2f} C")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("forecast")
    f.add_argument("--model", required=True); f.add_argument("--out", default="live_out")
    f.add_argument("--stations", default=STATIONS); f.add_argument("--now", default="")
    f.add_argument("--workers", type=int, default=48); f.add_argument("--bs", type=int, default=256)
    f.add_argument("--limit", type=int, default=0, help="first N stations only (testing)")
    f.add_argument("--obs", choices=["iem", "ghcnh"], default="iem", help="iem: real-time METAR (live addendum)")
    f.add_argument("--iem-workers", type=int, default=2)
    sub.add_parser("selftest")
    a = ap.parse_args()
    run(a) if a.cmd == "forecast" else selftest(a)

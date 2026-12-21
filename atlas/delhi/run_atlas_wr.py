"""Atlas on Microsoft WeatherReal-ISD (github.com/microsoft/WeatherReal-Benchmark), medium-range task.

Task (the WeatherReal README, "Global medium-range weather forecasting"): forecasts issued at 00 and 12 UTC on every
day of 2023, scored every 6 hours of lead time up to 168 h against the quality-controlled ISD station observations;
headline metric = RMSE per variable (2-m temperature, 10-m wind speed, mean sea-level pressure, total cloud cover)
averaged over all forecasts and lead times.

Atlas here is the Atlas-5K station model (run_atlas_5k.py) with the WeatherReal variables:
  input  the last 48 hours of t, td, msl, ws, wd, c at the station and its k-1 nearest stations, plus calendar and
         station geometry. Only observations from before the issue time are used (a point forecast from station
         history; no NWP, no reanalysis, no satellite input);
  train  WeatherReal-ISD 2021-01-01 .. 2022-09-30; validation 2022-10-01 .. 2022-12-31 (checkpoint choice only);
  test   every 00 and 12 UTC issue time of 2023, scored once.
Forecasts are written in the benchmark's `point_standard` schema (lead_time, issue_time, station) and scored with
Microsoft's own evaluate.py; a direct RMSE is also computed here as a cross-check.

  python run_atlas_wr.py --data /kaggle/tmp/wr --H 168 --size 9990000 --k 32 --cap 330 --tag wr_atlas_10m
  python run_atlas_wr.py --data ... --model persist --tag wr_persist         # reference: last observation held
"""
import argparse, json, math, os, sys, time

import numpy as np
import torch
import torch.nn as nn

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(ROOT)); sys.path.insert(0, ROOT)
from atlas.model import sized, QS                                                   # noqa: E402
from run_atlas_5k import neighbours, geometry, static_feats                          # noqa: E402

DEV = "cuda" if torch.cuda.is_available() else "cpu"
VARS = ["t", "td", "msl", "ws", "wd", "c"]
SCORED = {"t": "temperature", "ws": "wind", "msl": "pressure", "c": "cloud"}
L = 48
START = np.datetime64("2021-01-01T00")
hour = lambda s: int((np.datetime64(s) - START) / np.timedelta64(1, "h"))
SPLIT = {"train": (hour("2021-01-01T00"), hour("2022-10-01T00")), "val": (hour("2022-10-01T00"), hour("2023-01-01T00")),
         "test": (hour("2023-01-01T00"), hour("2024-01-01T00"))}
LEADS = np.arange(6, 169, 6)


def log(*a):
    print(*a, flush=True)


def load(data, quick=False):
    """Z [N, 3*8760, 6] standardised float16 on the device (NaN = missing); stations = the 2023 list."""
    import xarray as xr
    ds = {y: xr.open_dataset(os.path.join(data, f"WeatherReal-ISD-{y}.nc")) for y in (2021, 2022, 2023)}
    st = ds[2023].station.values
    if quick:
        st = st[::300]
    p23 = {s: i for i, s in enumerate(ds[2023].station.values)}; i23 = np.array([p23[s] for s in st])
    lat, lon, elev = (ds[2023][c].values[i23].astype(np.float32) for c in ("lat", "lon", "elev"))
    N, T = len(st), 3 * 8760
    raw = np.full((N, T, len(VARS)), np.nan, np.float32)
    for k, y in enumerate((2021, 2022, 2023)):
        d = ds[y]
        pos = {s: i for i, s in enumerate(d.station.values)}
        have = np.array([s in pos for s in st]); src = np.array([pos[s] for s in st[have]], dtype=np.int64)
        for j, v in enumerate(VARS):                       # whole variable in one read, then numpy indexing
            raw[have, k * 8760:(k + 1) * 8760, j] = d[v].values[src].astype(np.float32)   # (netCDF fancy indexing is very slow)
        log(f"  {y}: {have.sum()} of {N} stations present")
    a, e = SPLIT["train"]
    mean = np.array([np.nanmean(raw[:, a:e, j], dtype=np.float64) for j in range(len(VARS))])     # float64 sums:
    std = np.array([np.nanstd(raw[:, a:e, j], dtype=np.float64) for j in range(len(VARS))])       # float32 drifts at 1e8 values
    raw -= mean; raw /= std                                  # in place: the full array is about 8 GB in float32
    Z = torch.from_numpy(raw.astype(np.float16)).to(DEV)
    del raw
    return Z, st, lat, lon, elev, mean.astype(np.float32), std.astype(np.float32)


def time_feats(t0, n):
    h = torch.arange(n, device=DEV)[None] + t0[:, None]
    hod = 2 * math.pi * (h % 24) / 24
    doy = 2 * math.pi * ((h / 24.0) % 365.2425) / 365.2425
    return torch.stack([torch.sin(hod), torch.cos(hod), torch.sin(doy), torch.cos(doy)], -1)


class Batcher:
    def __init__(self, Z, nb, geo, stat, H):
        self.Z, self.H, self.T = Z, H, Z.shape[1]
        self.nb = torch.from_numpy(nb).to(DEV); self.geo = torch.from_numpy(geo).to(DEV); self.st = torch.from_numpy(stat).to(DEV)

    def __call__(self, s, t0):
        """s [B] stations, t0 [B] first input hour; truth past the end of 2023 is missing."""
        ids = self.nb[s]
        tt = t0[:, None] + torch.arange(L + self.H, device=DEV)[None]
        inside = tt < self.T
        w = self.Z[ids[:, :, None], tt.clamp(max=self.T - 1)[:, None, :]].float()
        w = torch.where(inside[:, None, :, None], w, torch.full_like(w, float("nan")))
        m = torch.isfinite(w).float(); w = torch.nan_to_num(w)
        tf = time_feats(t0, L + self.H)[:, None].expand(-1, ids.shape[1], -1, -1)
        return dict(yc=w[:, :, :L], mc=m[:, :, :L], uc=tf[:, :, :L], uf=tf[:, :, L:], geo=self.geo[s],
                    static=self.st[ids], y=w[:, :, L:], my=m[:, :, L:])


def pinball(q, y, m):
    e = y[..., None] - q
    qs = torch.tensor(QS, device=q.device)
    return (torch.maximum(qs * e, (qs - 1) * e) * m[..., None]).sum() / m.sum().clamp(min=1) / len(QS)


def predict(model, kind, b):
    """Median forecast for the centre station [B, H, C], standardised."""
    if kind == "persist":
        idx = (b["mc"][:, 0] * torch.arange(1, L + 1, device=DEV)[None, :, None]).argmax(1, keepdim=True)
        return torch.gather(b["yc"][:, 0], 1, idx).expand(-1, b["y"].shape[2], -1)
    q, _, _ = model(b["yc"], b["mc"], b["uc"], b["uf"], b["geo"], None, b["static"])
    return q[:, 0, :, :, 1]


def issue_hours(split, every=12):
    a, e = SPLIT[split]
    return np.arange(a, e, every)                          # issue hour i: inputs i-47 .. i, lead h verifies at i+h


def run_forecasts(model, kind, bt, N, issues, std, mean, stations=None, bs=1024, keep=None):
    """RMSE per variable over leads LEADS (own units), and optionally the forecasts [len(LEADS), I, N, C]."""
    S = np.arange(N) if stations is None else np.asarray(stations)
    li = torch.as_tensor(LEADS - 1, device=DEV)
    sd = torch.tensor(std, device=DEV); mu = torch.tensor(mean, device=DEV)
    sse = torch.zeros(len(VARS), device=DEV, dtype=torch.float64); cnt = torch.zeros_like(sse)
    sse_l = torch.zeros(len(LEADS), len(VARS), device=DEV, dtype=torch.float64); cnt_l = torch.zeros_like(sse_l)
    t0s = torch.as_tensor(issues - L + 1, device=DEV)    # inputs: the 48 hours up to and including the issue hour
    if model is not None:
        model.eval()
    net = model
    if model is not None and DEV == "cuda" and torch.cuda.device_count() > 1:
        net = nn.DataParallel(model); bs *= torch.cuda.device_count()
    with torch.no_grad():
        for s in S.tolist():
            for i in range(0, len(t0s), bs):
                t0 = t0s[i:i + bs]
                b = bt(torch.full_like(t0, s), t0)
                with torch.autocast(DEV, dtype=torch.float16, enabled=(DEV == "cuda" and kind == "atlas")):
                    p = predict(net, kind, b).float()[:, li]                    # [B, 28, C]
                y, m = b["y"][:, 0][:, li], b["my"][:, 0][:, li]
                err = (p - y) * sd
                sse_l += (err ** 2 * m).sum(0).double(); cnt_l += m.sum(0).double()
                if keep is not None:
                    keep[:, i:i + len(t0), s] = (p * sd + mu).permute(1, 0, 2).cpu().numpy()
    rmse_l = (sse_l / cnt_l.clamp(min=1)).sqrt().cpu().numpy()
    return dict(RMSE={v: float(rmse_l[:, j].mean()) for j, v in enumerate(VARS)},
                RMSE_by_lead={v: rmse_l[:, j].round(4).tolist() for j, v in enumerate(VARS)},
                points={v: int(cnt_l[:, j].sum()) for j, v in enumerate(VARS)})


def std_E(r, std):
    return float(np.mean([r["RMSE"][v] / std[VARS.index(v)] for v in SCORED]))


def main(a):
    t_start = time.time()
    torch.manual_seed(a.seed); np.random.seed(a.seed)
    Z, st, lat, lon, elev, mean, std = load(a.data, a.quick)
    N = len(st)
    k = 1 if a.model == "persist" else a.k
    nb = neighbours(lat, lon, k); geo = geometry(lat, lon, nb); stat = static_feats(lat, lon, elev)
    bt = Batcher(Z, nb, geo, stat, a.H)
    log(f"WeatherReal-ISD: {N} stations, {Z.shape[1]} hours, scaler mean {mean.round(2).tolist()} std {std.round(2).tolist()}, device {DEV}")
    res = dict(model=a.model, H=a.H, seed=a.seed, tag=a.tag, stations=N, k=k, mean=mean.tolist(), std=std.tolist(),
               protocol="WeatherReal-ISD medium range: issues 00/12 UTC 2023, leads 6..168 h every 6 h; train 2021-01..2022-09, val 2022-10..12")
    os.makedirs(a.out, exist_ok=True)
    model = None
    if a.model == "atlas":
        model = sized(a.size, L=L, H=a.H, C=len(VARS), U=4, lat_steps=7, spatial=True, geo_dim=3, static=4, fill="interp").to(DEV)
        P = sum(p.numel() for p in model.parameters()); res["params"] = P
        assert P <= 10_000_000, P
        log(f"atlas: {P:,} parameters, width {model.cfg['d']}")
        opt = torch.optim.AdamW(model.parameters(), lr=a.lr, weight_decay=1e-4)
        sched = torch.optim.lr_scheduler.OneCycleLR(opt, a.lr, total_steps=a.steps, pct_start=0.03)
        scaler = torch.amp.GradScaler(enabled=(DEV == "cuda"))
        ta, te = SPLIT["train"]; tmax = te - (L + a.H)
        rng = np.random.default_rng(a.seed)
        vst = rng.choice(N, min(N, 300), replace=False)
        viss = issue_hours("val")[:-(a.H // 12 + 1)]            # validation forecasts wholly inside Oct-Dec 2022
        best, best_step, bad = float("inf"), 0, 0
        f_best = os.path.join(a.out, f"{a.tag}_s{a.seed}.pt")
        t0 = time.time()
        for step in range(1, a.steps + 1):
            model.train()
            s = torch.randint(0, N, (a.bs,), device=DEV)
            t = torch.randint(ta, tmax + 1, (a.bs,), device=DEV)
            b = bt(s, t)
            with torch.autocast(DEV, dtype=torch.float16, enabled=(DEV == "cuda")):
                hide = (torch.rand_like(b["mc"]) < 0.15).float() * b["mc"]
                mc = b["mc"] - hide
                q, rec, _ = model(b["yc"] * mc, mc, b["uc"], b["uf"], b["geo"], None, b["static"])
                loss = pinball(q.float(), b["y"], b["my"]) + 0.2 * ((rec.float() - b["yc"]).abs() * hide).sum() / hide.sum().clamp(min=1)
            opt.zero_grad(set_to_none=True)
            scaler.scale(loss).backward(); scaler.unscale_(opt)
            nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            scaler.step(opt); scaler.update(); sched.step()
            if step % a.every == 0 or step == a.steps:
                v = run_forecasts(model, "atlas", bt, N, viss, std, mean, stations=vst)
                e = std_E(v, std)
                if e < best:
                    best, best_step, bad = e, step, 0
                    torch.save(dict(sd=model.state_dict(), cfg=model.cfg), f_best)
                else:
                    bad += 1
                log(f"  step {step} loss {loss.item():.4f} val E {e:.4f} (best {best:.4f} at {best_step}) RMSE t {v['RMSE']['t']:.3f} "
                    f"ws {v['RMSE']['ws']:.3f} msl {v['RMSE']['msl']:.3f} c {v['RMSE']['c']:.3f}; {(time.time() - t0) / 60:.1f} min")
                if bad >= a.patience or (time.time() - t_start) / 60 > a.cap:
                    log(f"  stop at step {step} ({'patience' if bad >= a.patience else 'time cap'})"); break
        model.load_state_dict(torch.load(f_best, map_location=DEV)["sd"])
        res.update(val_best=best, best_step=best_step, minutes_train=round((time.time() - t0) / 60, 1))
    v = run_forecasts(model, a.model, bt, N, issue_hours("val")[:-(a.H // 12 + 1)], std, mean, stations=None if a.quick else np.arange(0, N, 4))
    res["val"] = v
    log("VAL RMSE " + json.dumps(v["RMSE"]))
    iss = issue_hours("test")
    keep = np.zeros((len(LEADS), len(iss), N, len(VARS)), np.float32) if a.write else None
    r = run_forecasts(model, a.model, bt, N, iss, std, mean, keep=keep)
    res["test_direct"] = r
    log(f"TEST {a.model} (direct RMSE, all stations, {len(iss)} issues, leads 6..168 h): " + json.dumps({v: round(r['RMSE'][v], 4) for v in SCORED}))
    if a.write:
        import xarray as xr
        os.makedirs(a.write, exist_ok=True)
        times = START + iss.astype("timedelta64[h]")
        for v in SCORED:
            j = VARS.index(v)
            da = xr.DataArray(keep[..., j], dims=("lead_time", "issue_time", "station"),
                              coords=dict(lead_time=LEADS.astype("timedelta64[h]").astype("timedelta64[ns]"),
                                          issue_time=times.astype("datetime64[ns]"), station=st), name=v)
            f = os.path.join(a.write, f"{a.tag}_{v}.nc")
            da.to_dataset().to_netcdf(f)
            log(f"  wrote {f}")
    res["minutes_total"] = round((time.time() - t_start) / 60, 1)
    json.dump(res, open(os.path.join(a.out, f"{a.tag}_s{a.seed}.json"), "w"), indent=1, default=float)
    log("WR-RUN " + json.dumps({k_: res[k_] for k_ in res if k_ not in ("val",)}, default=float))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", default=os.environ.get("ATLAS_OUT", "/kaggle/working/res"))
    ap.add_argument("--write", default="", help="folder for the point_standard forecast files")
    ap.add_argument("--model", choices=["atlas", "persist"], default="atlas")
    ap.add_argument("--H", type=int, default=168)
    ap.add_argument("--size", type=int, default=9_990_000)
    ap.add_argument("--k", type=int, default=32)
    ap.add_argument("--seed", type=int, default=600)
    ap.add_argument("--steps", type=int, default=60000)
    ap.add_argument("--bs", type=int, default=256)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--every", type=int, default=2000)
    ap.add_argument("--patience", type=int, default=6)
    ap.add_argument("--cap", type=float, default=330, help="training minutes")
    ap.add_argument("--tag", default="wr_atlas")
    ap.add_argument("--quick", action="store_true")
    main(ap.parse_args())

"""Atlas-WX Stage 2 hybrid (atlas/PREREG_WX.md section 3 and the Stage 2 addendum): the selected Stage 1 core (10M)
widened, function-preservingly, to read the issued IFS, GFS and AIFS forecasts at each station and to forecast seven
days ahead, with 6 h precipitation (P6) added as a sixth variable.

Data
  observations  wx_<YYYY>.npz from fetch_ghcnh_all.py (values [stations, hours, 6]: T, Td, WD, WS, SLP, raw precip),
                2023 (last weeks, as input history), 2024 (training and validation) and 2025 (the test).
                P6 at hour v = sum of the six hourly GHCNh `precipitation` values v-5 .. v when all six exist, otherwise
                the reported 6 h total ending at v (p6r_<YYYY>.npz from fetch_ghcnh_p6.py).
  forecasts     nwp/<system>/<system>_<YYYYMM>.npz from fetch_nwp_runs.py (values [runs, steps, stations, 6]:
                T, Td, WS, WD, SLP, P accumulated since the run start; runs at 00 and 12 UTC).

Model
  The core reads 48 h and forecasts 24 h. Stage 2 forecasts 7 days as seven 24 h blocks of one model: block b gives the
  valid hours s+24b+1 .. s+24b+24 of a forecast starting at hour s (s = the last observed hour). The forcing of block b
  holds the time features of its own valid hours, a block channel b/6 and, at the centre station only, for each system:
  T, Td, WD, WS, SLP (benchmark scaler), P6 (/P6_STD), run age at the valid hour (/168) and an availability flag, from
  the freshest run issued at least 6 h before s. All new input weights start at zero, the new P6 output starts at zero
  (median = the last observed P6): at the start, block 0 gives exactly the core's forecast for the five old variables.
  Registered output leads: 1-48 h hourly, 51-168 h three-hourly (LEADS).

  python stage2.py check --core wx_s1_10m_s600.pt                       # function-preservation check (no data needed)
  python stage2.py train --core ... --obs PWM-WX/isd --nwp PWM-WX/nwp --out PWM-WX/stage2
  python stage2.py predict --model PWM-WX/stage2/wx_s2_s700.pt --obs ... --nwp ... --out PWM-WX/stage2/pred
"""
import argparse, glob, json, math, os, sys, time

import numpy as np
import torch
import torch.nn as nn

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import run_atlas_wx as W                                   # noqa: E402  (scaler, neighbours, geometry, pinball, ...)
from atlas.model import Atlas                              # noqa: E402
from atlas.grow import load_any                            # noqa: E402

SYSTEMS = ["ifs", "gfs", "aifs"]                           # frozen list (addendum of step 3)
NV = 8                                                     # per system: T, Td, WD, WS, SLP, P6, age, flag
EXTRA = len(SYSTEMS) * NV + 1                              # + the block channel
BLOCKS, BH = 7, 24
P6_STD = 2.5                                               # mm; P6 is standardised as P6 / P6_STD (mean 0)
LATENCY = 6                                                # a run is used only if issued >= 6 h before the start
DEV = W.DEV if W.DT in ("cuda", "cpu") else "cpu"         # Stage 2 runs on a GPU (or the CPU)
LEADS = np.array(list(range(1, 49)) + list(range(51, 169, 3)))
T0 = np.datetime64("2023-12-01T00")                        # hour 0 of every Stage 2 array
hr = lambda s: int((np.datetime64(s) - T0) / np.timedelta64(1, "h"))
SPLIT = dict(train=(hr("2024-02-01T00"), hr("2025-01-01T00")), test=(hr("2025-01-01T00"), hr("2026-01-01T00")))
NWP_ORDER = [0, 1, 3, 2, 4, 5]                             # fetch order T, Td, WS, WD, SLP, P -> T, Td, WD, WS, SLP, P
SC_MU = np.append(W.MEAN, 0.0).astype(np.float32)          # scaler for the six variables
SC_SD = np.append(W.STD, P6_STD).astype(np.float32)


def p6_from_hourly(p):
    """p [N, T] hourly precipitation (NaN missing) -> 6 h totals ending at each hour, NaN unless all six exist."""
    ok = np.isfinite(p) & (p >= 0)
    v = np.where(ok, p, 0.0).astype(np.float32)
    cs = np.concatenate([np.zeros((p.shape[0], 1), np.float32), np.cumsum(v, 1)], 1)
    cn = np.concatenate([np.zeros((p.shape[0], 1), np.int32), np.cumsum(ok, 1, dtype=np.int32)], 1)
    out = np.full(p.shape, np.nan, np.float32)
    out[:, 5:] = np.where(cn[:, 6:] - cn[:, :-6] == 6, cs[:, 6:] - cs[:, :-6], np.nan)
    return out


def load_obs(root, years=(2023, 2024, 2025), quick=False, chunk=1000):
    """Standardised observations [N, T, 6] float16 on the Stage 2 hour axis (from T0), with P6 derived.
    Memory-lean (fits a 12 GB runtime): years are read one at a time as float16, December 2023 only is kept of 2023,
    and P6 is derived station-chunk by station-chunk."""
    st = json.load(open(os.path.join(root, "stations.json")))
    n = 40 if quick else len(st)
    t = np.datetime64(f"{years[0]}-01-01T00")
    skip = int((T0 - t) / np.timedelta64(1, "h")) - 5        # 5 h before T0 so the first P6 can be formed
    lens = [int((np.datetime64(f"{y + 1}-01-01T00") - np.datetime64(f"{y}-01-01T00")) / np.timedelta64(1, "h")) for y in years]
    T = sum(lens) - skip
    raw = np.empty((n, T, 6), np.float16); r6 = np.full((n, T), np.nan, np.float16)
    pos = -skip
    for y, ln in zip(years, lens):
        v = np.load(os.path.join(root, f"wx_{y}.npz"))["values"][:n]
        a = max(0, -pos); raw[:, pos + a:pos + ln] = v[:, a:]
        f = os.path.join(root, f"p6r_{y}.npz")
        if os.path.exists(f):
            r6[:, pos + a:pos + ln] = np.load(f)["values"][:n, a:]
        del v
        pos += ln
    pad = BLOCKS * BH + 24                                    # room past the last hour
    Z = np.full((n, T - 5 + pad, 6), np.nan, np.float16)
    for i in range(0, n, chunk):
        v = raw[i:i + chunk].astype(np.float32)
        p6 = p6_from_hourly(v[..., 5])
        v[..., 5] = np.where(np.isfinite(p6), p6, r6[i:i + chunk].astype(np.float32))   # hourly sum, else 6 h report
        Z[i:i + chunk, :T - 5] = ((v[:, 5:] - SC_MU) / SC_SD).astype(np.float16)
    del raw, r6
    lat = np.array([x["lat"] for x in st[:n]], np.float32); lon = np.array([x["lon"] for x in st[:n]], np.float32)
    elev = np.array([x["elev"] for x in st[:n]], np.float32)
    return torch.from_numpy(Z), lat, lon, elev, [x["id"] for x in st[:n]]


CACHE = os.environ.get("ATLAS_NWP_CACHE", "/content/nwp_cache")   # local disk of the runtime (not Drive)


def build_cache(root, system, n, out=CACHE):
    """One system's archive -> <out>/<system>.npy, station-major [N, R, S, 6] float16 (memory-mapped later: a station's
    run is one contiguous block, so training reads a few pages per sample instead of holding ~4 GB in RAM)."""
    os.makedirs(out, exist_ok=True)
    f_v, f_m = os.path.join(out, f"{system}.npy"), os.path.join(out, f"{system}_meta.npz")
    if os.path.exists(f_m):
        return
    files = sorted(glob.glob(os.path.join(root, system, f"{system}_*.npz")))
    assert files, f"no {system} files in {root}"
    runs, steps, sizes = [], None, []
    for f in files:                                           # pass 1: sizes and run times (headers only)
        z = np.load(f)
        r = [hr(str(x)[:13]) for x in z["runs"]]; runs += r; sizes.append(len(r)); steps = z["steps"].astype(np.int64)
    mm = np.lib.format.open_memmap(f_v + ".part", mode="w+", dtype=np.float16, shape=(n, len(runs), len(steps), 6))
    r0 = 0
    for f, k in zip(files, sizes):                            # pass 2: values, month by month
        V = np.load(f)["values"][:, :, :n][..., NWP_ORDER]   # [R, S, N, 6]
        mm[:, r0:r0 + k] = V.transpose(2, 0, 1, 3)
        r0 += k; del V
        print(f"cache {system}: {os.path.basename(f)}", flush=True)
    mm.flush(); del mm
    os.replace(f_v + ".part", f_v)
    np.savez(f_m, runs=np.array(runs), steps=steps)


class NWP:
    """Issued forecasts of one system, indexed by run (hours since T0, multiple of 12) and interpolated to hourly leads."""
    def __init__(self, root, system, n, cache=CACHE):
        build_cache(root, system, n, cache)
        self.V = np.load(os.path.join(cache, f"{system}.npy"), mmap_mode="r")      # [N, R, S, 6] float16, own units
        assert self.V.shape[0] >= n
        m = np.load(os.path.join(cache, f"{system}_meta.npz"))
        runs, steps = m["runs"].astype(np.int64), m["steps"].astype(np.int64)
        self.steps = steps
        idx = np.full(max(runs) // 12 + 1, -1, np.int64)
        for i, r in enumerate(runs):
            idx[r // 12] = i
        self.ridx = idx
        maxl = int(steps[-1])                              # hourly lead -> two neighbouring steps and a weight
        i1 = np.searchsorted(steps, np.arange(maxl + 1)).clip(0, len(steps) - 1)
        i0 = np.where(steps[i1] == np.arange(maxl + 1), i1, (i1 - 1).clip(0))
        w = np.where(i1 == i0, 0.0, (np.arange(maxl + 1) - steps[i0]) / np.maximum(steps[i1] - steps[i0], 1))
        self.i0, self.i1, self.w = i0, i1, w.astype(np.float32)
        self.maxl = maxl

    def at(self, r, lead, st):
        """Values [B, T, 6] (own units, P accumulated) of run r [B] at hourly leads [B, T] for stations st [B]; NaN where absent."""
        r, lead, st = (np.asarray(x) for x in (r, lead, st))
        q = r // 12
        ri = np.where((q >= 0) & (q < len(self.ridx)), self.ridx[q.clip(0, len(self.ridx) - 1)], -1)
        ok = (ri >= 0)[:, None] & (lead >= 0) & (lead <= self.maxl)
        L = lead.clip(0, self.maxl); R = np.broadcast_to(ri.clip(min=0)[:, None], L.shape)
        S = np.broadcast_to(st[:, None], L.shape)
        a = self.V[S, R, self.i0[L]].astype(np.float32); b = self.V[S, R, self.i1[L]].astype(np.float32)
        w = self.w[L][..., None]
        x = a * (1 - w) + b * w
        x[..., 2] = np.where(w[..., 0] < 0.5, a[..., 2], b[..., 2])   # direction: nearest step, not averaged
        x[~ok] = np.nan
        return torch.from_numpy(x)

    def forcing(self, s, valid, st):
        """The 8 Stage 2 channels [B, T, 8] for starts s [B], valid hours [B, T], stations st [B]; also the raw run hour."""
        s, valid = torch.as_tensor(s), torch.as_tensor(valid)
        r = ((s - LATENCY) // 12) * 12
        lead = valid - r[:, None]
        x = self.at(r, lead, st)
        p0 = self.at(r, lead - 6, st)[..., 5]
        p6 = torch.where(lead >= 6, x[..., 5] - p0, torch.tensor(float("nan")))
        x[..., 5] = p6.clamp(min=0)
        z = (x - torch.from_numpy(SC_MU)) / torch.from_numpy(SC_SD)
        ok = torch.isfinite(z[..., :5]).all(-1)
        age = (lead.float() / 168.0)
        out = torch.cat([torch.nan_to_num(z), age[..., None], ok[..., None].float()], -1)
        out[~ok] = 0.0
        return out


def widen(core):
    """The core with a sixth variable (P6) and EXTRA more forcing channels. Every new weight is zero: the five old
    variables' forecasts are unchanged and P6's median is its last observed value."""
    cfg = {k: v for k, v in core.cfg.items() if k != "grown_from"}
    L, C, U, k = cfg["L"], cfg["C"], cfg["U"], cfg["H"] // cfg["lat_steps"]
    C2, U2 = C + 1, U + EXTRA
    big = Atlas(**dict(cfg, C=C2, U=U2))
    sd, new = core.state_dict(), big.state_dict()
    for name in new:
        if name not in ("inp.weight", "rec.weight", "rec.bias", "uemb.weight", "dec.weight", "dec.bias"):
            new[name] = sd[name]
    w = sd["inp.weight"]; w2 = torch.zeros_like(new["inp.weight"])
    for l in range(L):
        for c in range(C):
            w2[:, l * C2 + c] = w[:, l * C + c]                              # values
            w2[:, L * C2 + l * C2 + c] = w[:, L * C + l * C + c]             # observed flags
        w2[:, 2 * L * C2 + l * U2: 2 * L * C2 + l * U2 + U] = w[:, 2 * L * C + l * U: 2 * L * C + (l + 1) * U]
    w2[:, 2 * L * C2 + L * U2:] = w[:, 2 * L * C + L * U:]                  # static inputs
    new["inp.weight"] = w2
    for nm in ("rec.weight", "rec.bias"):
        w = sd[nm]; w2 = torch.zeros_like(new[nm])
        for l in range(L):
            w2[l * C2: l * C2 + C] = w[l * C: (l + 1) * C]
        new[nm] = w2
    w = sd["uemb.weight"]; w2 = torch.zeros_like(new["uemb.weight"])
    for j in range(k):
        w2[:, j * U2: j * U2 + U] = w[:, j * U: (j + 1) * U]
    new["uemb.weight"] = w2
    for nm in ("dec.weight", "dec.bias"):
        w = sd[nm]; w2 = torch.zeros_like(new[nm])
        for j in range(k):
            w2[j * C2 * 3: j * C2 * 3 + C * 3] = w[j * C * 3: (j + 1) * C * 3]
        new[nm] = w2
    big.load_state_dict(new)
    return big


class Data:
    def __init__(self, Z, lat, lon, elev, nwps, k=W.K):
        self.Z, self.nwps = Z, nwps
        nb = W.neighbours(lat, lon, k)
        self.nb = torch.from_numpy(nb); self.geo = torch.from_numpy(W.geometry(lat, lon, nb))
        self.st = torch.from_numpy(W.static_feats(lat, lon, elev))
        self.N = Z.shape[0]

    def batch(self, s_st, s, blk):
        """Stations s_st [B], forecast starts s [B] (last observed hour), blocks blk [B]."""
        L, B = W.L, len(s)
        ids = self.nb[s_st]
        past = s[:, None] - L + 1 + torch.arange(L)[None]                       # [B, L]
        valid = s[:, None] + 24 * blk[:, None] + 1 + torch.arange(BH)[None]     # [B, 24]
        w = self.Z[ids[:, :, None], past[:, None, :]].float()                   # [B, K, L, 6]
        m = torch.isfinite(w).float(); w = torch.nan_to_num(w)
        y = self.Z[s_st[:, None], valid].float()                                 # [B, 24, 6] centre truth
        my = torch.isfinite(y).float(); y = torch.nan_to_num(y)
        tp = W.time_feats(past[:, 0] + int((T0 - W.START) / np.timedelta64(1, "h")), L)
        tv = W.time_feats(valid[:, 0] + int((T0 - W.START) / np.timedelta64(1, "h")), BH)
        K = ids.shape[1]
        ext_f = torch.zeros(B, K, BH, EXTRA)
        ext_f[:, 0, :, :len(SYSTEMS) * NV] = torch.cat([n.forcing(s, valid, s_st) for n in self.nwps], -1)
        ext_f[:, :, :, -1] = (blk.float() / (BLOCKS - 1))[:, None, None]
        uc = torch.cat([tp[:, None].expand(-1, K, -1, -1), torch.zeros(B, K, L, EXTRA)], -1)
        uf = torch.cat([tv[:, None].expand(-1, K, -1, -1), ext_f], -1)
        out = dict(yc=w, mc=m, uc=uc, uf=uf, geo=self.geo[s_st], static=self.st[ids], y=y, my=my)
        return {k: v.to(DEV, non_blocking=True) for k, v in out.items()}


def check(a):
    """Function preservation on random inputs: widened block-0 forecasts of the five old variables = the core's."""
    core = load_any(a.core) if a.core else W.sized(200_000, L=W.L, H=24, C=5, U=4, lat_steps=6, spatial=True, geo_dim=3,
                                                    static=4, fill="interp")
    core.eval(); big = widen(core).eval()
    g = torch.Generator().manual_seed(0)
    B, K, L = 4, W.K, W.L
    yc = torch.randn(B, K, L, 5, generator=g); mc = (torch.rand(B, K, L, 5, generator=g) > 0.2).float()
    uc = torch.randn(B, K, L, 4, generator=g); uf = torch.randn(B, K, 24, 4, generator=g)
    geo = torch.randn(B, K, K, 3, generator=g); st = torch.randn(B, K, 4, generator=g)
    p6 = torch.randn(B, K, L, 1, generator=g); m6 = torch.ones(B, K, L, 1)
    exc = torch.randn(B, K, L, EXTRA, generator=g); exf = torch.randn(B, K, 24, EXTRA, generator=g)
    with torch.no_grad():
        q0, r0, _ = core(yc * mc, mc, uc, uf, geo, None, st)
        q1, r1, _ = big(torch.cat([yc * mc, p6], -1), torch.cat([mc, m6], -1), torch.cat([uc, exc], -1),
                        torch.cat([uf, exf], -1), geo, None, st)
    d = float((q0 - q1[..., :5, :]).abs().max()); dr = float((r0 - r1[..., :5]).abs().max())
    last6 = p6[:, :, -1, 0]
    dp = float((q1[:, :, :, 5, 1] - last6[:, :, None]).abs().max())
    out = dict(params_core=core.n_params(), params_stage2=big.n_params(), max_diff_quantiles=d, max_diff_rec=dr,
               p6_median_minus_last_obs=dp, passed=bool(d < 1e-5 and dr < 1e-5 and dp < 1e-5))
    print(json.dumps(out)); return out


def lead_index():
    """(block, hour-in-block) of each registered lead."""
    return (LEADS - 1) // BH, (LEADS - 1) % BH


def evaluate(model, D, stations, starts, bs=512):
    """MAE per variable (own units) over the registered leads, and E2 = mean of MAE / scale over T, Td, WS, SLP, P6."""
    blk_of, h_of = lead_index()
    sae = torch.zeros(6, dtype=torch.float64); cnt = torch.zeros(6, dtype=torch.float64)
    model.eval()
    pairs = [(i, s) for i in stations for s in starts]
    with torch.no_grad():
        for b in range(BLOCKS):
            hs = torch.from_numpy(h_of[blk_of == b])
            for j in range(0, len(pairs), bs):
                P = pairs[j:j + bs]
                st = torch.tensor([p[0] for p in P]); s = torch.tensor([p[1] for p in P]); blk = torch.full_like(s, b)
                d = D.batch(st, s, blk)
                q, _, _ = model(d["yc"] * d["mc"], d["mc"], d["uc"], d["uf"], d["geo"], None, d["static"])
                e = ((q[:, 0, :, :, 1] - d["y"]) * torch.from_numpy(SC_SD).to(DEV)).abs()[:, hs]
                m = d["my"][:, hs]
                sae += (e * m).sum((0, 1)).double().cpu(); cnt += m.sum((0, 1)).double().cpu()
    mae = (sae / cnt.clamp(min=1)).numpy()
    E2 = float(np.mean([mae[i] / SC_SD[i] for i in (0, 1, 3, 4, 5)]))
    return dict(MAE=dict(zip(["T", "Td", "WD", "WS", "SLP", "P6"], mae.round(4).tolist())), E2=E2,
                points=cnt.numpy().astype(int).tolist())


def train(a):
    torch.manual_seed(a.seed); rng = np.random.default_rng(a.seed)
    Z, lat, lon, elev, ids = load_obs(a.obs, quick=a.quick)
    N = Z.shape[0]
    nwps = [NWP(a.nwp, s, N) for s in SYSTEMS]
    D = Data(Z, lat, lon, elev, nwps)
    model = (widen(load_any(a.core)) if not a.resume else load_any(a.resume)).to(DEV)
    val_st = np.arange(0, N, 4); tr_st = np.setdiff1d(np.arange(N), val_st)
    vsel = val_st[::max(1, len(val_st) // a.val_stations)] if a.val_stations else val_st   # evenly spread over the list
    ta, te = SPLIT["train"]
    val_starts = list(range(ta + 23, te - BLOCKS * BH, 12 * 7))                # 00/12 UTC starts, every 3.5 days
    os.makedirs(a.out, exist_ok=True)
    f_best = os.path.join(a.out, f"{a.tag}_s{a.seed}.pt")
    res = dict(core=os.path.basename(a.core), params=model.n_params(), systems=SYSTEMS, seed=a.seed, lr=a.lr, steps=a.steps)
    best, best_step, bad = float("inf"), 0, 0
    if not os.path.exists(os.path.join(a.out, f"{a.tag}_s{a.seed}_last.pt")):    # step 0 counts for selection
        v = evaluate(model, D, vsel, val_starts)
        best = v["E2"]
        torch.save(dict(sd=model.state_dict(), cfg=model.cfg), f_best)
        print(f"step 0 (core widened) val E2 {best:.4f} {json.dumps(v['MAE'])}", flush=True)
        res["val_step0"] = v
    opt = torch.optim.AdamW(model.parameters(), lr=a.lr, weight_decay=1e-4)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, a.lr, total_steps=a.steps, pct_start=0.03)
    f_last, first = os.path.join(a.out, f"{a.tag}_s{a.seed}_last.pt"), 1
    if os.path.exists(f_last):                                                  # resume after a disconnect
        ck = torch.load(f_last, map_location=DEV, weights_only=False)
        model.load_state_dict(ck["sd"]); opt.load_state_dict(ck["opt"]); sched.load_state_dict(ck["sched"])
        best, best_step, bad, first = ck["best"], ck["best_step"], ck["bad"], ck["step"] + 1
        rng = np.random.default_rng(a.seed + ck["step"]); torch.manual_seed(a.seed + ck["step"])
        print(f"RESUME at step {ck['step']}, best {best:.4f} at {best_step}", flush=True)
        if ck.get("done"):
            first = a.steps + 1
    t0 = time.time()
    for step in range(first, a.steps + 1):
        model.train()
        st = torch.from_numpy(rng.choice(tr_st, a.bs))
        blk = torch.randint(0, BLOCKS, (a.bs,))
        s = torch.from_numpy(rng.integers(ta + W.L, te - 1, a.bs))
        s = torch.minimum(s, te - 1 - 24 * (blk + 1))                           # valid hours stay inside 2024
        d = D.batch(st, s, blk)
        hide = (torch.rand_like(d["mc"]) < 0.15).float() * d["mc"]
        mc = d["mc"] - hide
        q, rec, _ = model(d["yc"] * mc, mc, d["uc"], d["uf"], d["geo"], None, d["static"])
        loss = W.pinball(q[:, 0], d["y"], d["my"]) + 0.2 * ((rec - d["yc"]).abs() * hide).sum() / hide.sum().clamp(min=1)
        opt.zero_grad(set_to_none=True); loss.backward()
        nn.utils.clip_grad_norm_(model.parameters(), 1.0); opt.step(); sched.step()
        if step % a.every == 0 or step == a.steps:
            v = evaluate(model, D, vsel, val_starts)
            if v["E2"] < best:
                best, best_step, bad = v["E2"], step, 0
                torch.save(dict(sd=model.state_dict(), cfg=model.cfg), f_best)
            else:
                bad += 1
            print(f"step {step} loss {float(loss.detach()):.4f} val E2 {v['E2']:.4f} (best {best:.4f} at {best_step}) "
                  f"{(time.time() - t0) / 60:.1f} min", flush=True)
            stop = bad >= a.patience
            torch.save(dict(sd=model.state_dict(), opt=opt.state_dict(), sched=sched.state_dict(), step=step, best=best,
                            best_step=best_step, bad=bad, done=stop or step == a.steps), f_last + ".tmp")
            os.replace(f_last + ".tmp", f_last)
            if stop:
                print(f"stop at step {step} (patience)", flush=True); break
    res.update(val_best=best, best_step=best_step, minutes=round((time.time() - t0) / 60, 1))
    json.dump(res, open(os.path.join(a.out, f"{a.tag}_s{a.seed}.json"), "w"), indent=1, default=float)
    print("WX-S2 " + json.dumps(res, default=float), flush=True)


def predict(a):
    """Test forecasts: every station, starts 00 and 12 UTC of 2025, registered leads. One file per chunk of stations
    (the same chunks as score_wx.py opponents): median [stations, starts, leads, 6] and P6 10/90% quantiles, float16,
    own units."""
    Z, lat, lon, elev, ids = load_obs(a.obs, quick=a.quick)
    N = Z.shape[0]
    D = Data(Z, lat, lon, elev, [NWP(a.nwp, s, N) for s in SYSTEMS])
    model = load_any(a.model).to(DEV).eval()
    blk_of, h_of = lead_index()
    os.makedirs(a.out, exist_ok=True)
    starts = np.arange(hr("2025-01-01T00"), hr("2026-01-01T00"), 12)
    sd, mu = torch.from_numpy(SC_SD).to(DEV)[:, None], torch.from_numpy(SC_MU).to(DEV)[:, None]
    for i0 in range(0, N, a.chunk):
        i1 = min(N, i0 + a.chunk); f = os.path.join(a.out, f"pred_{i0:05d}.npz")
        if os.path.exists(f):
            continue
        n = i1 - i0
        med = np.full((n, len(starts), len(LEADS), 6), np.nan, np.float16)
        q10 = np.full((n, len(starts), len(LEADS)), np.nan, np.float16); q90 = q10.copy()
        pairs_st = np.repeat(np.arange(i0, i1), len(starts)); pairs_s = np.tile(starts, n)
        with torch.no_grad():
            for b in range(BLOCKS):
                sel = np.where(blk_of == b)[0]
                for j in range(0, len(pairs_s), a.bs):
                    st = torch.from_numpy(pairs_st[j:j + a.bs]); s = torch.from_numpy(pairs_s[j:j + a.bs])
                    d = D.batch(st, s, torch.full_like(s, b))
                    q, _, _ = model(d["yc"] * d["mc"], d["mc"], d["uc"], d["uf"], d["geo"], None, d["static"])
                    q = (q[:, 0, h_of[sel]] * sd + mu)
                    q[:, :, 5] = q[:, :, 5].clamp(min=0)                     # precipitation is never negative
                    q = q.cpu().numpy()
                    si = st.numpy() - i0; ti = (s.numpy() - starts[0]) // 12
                    med[si[:, None], ti[:, None], sel[None]] = q[..., 1]
                    q10[si[:, None], ti[:, None], sel[None]] = q[:, :, 5, 0]; q90[si[:, None], ti[:, None], sel[None]] = q[:, :, 5, 2]
        np.savez_compressed(f, median=med, p6_q10=q10, p6_q90=q90, starts=starts, leads=LEADS, stations=np.array(ids[i0:i1]))
        print("written", f, flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["check", "train", "predict", "cache"])
    ap.add_argument("--core", default=""); ap.add_argument("--resume", default=""); ap.add_argument("--model", default="")
    ap.add_argument("--obs", default="/content/drive/MyDrive/PWM-WX/isd")
    ap.add_argument("--nwp", default="/content/drive/MyDrive/PWM-WX/nwp")
    ap.add_argument("--out", default="/content/drive/MyDrive/PWM-WX/stage2")
    ap.add_argument("--tag", default="wx_s2"); ap.add_argument("--seed", type=int, default=700)
    ap.add_argument("--steps", type=int, default=100000); ap.add_argument("--bs", type=int, default=256)
    ap.add_argument("--lr", type=float, default=1e-4); ap.add_argument("--every", type=int, default=2000)
    ap.add_argument("--patience", type=int, default=8); ap.add_argument("--val-stations", type=int, default=0)
    ap.add_argument("--quick", action="store_true"); ap.add_argument("--chunk", type=int, default=256)
    a = ap.parse_args()
    if a.cmd == "cache":
        n = 40 if a.quick else len(json.load(open(os.path.join(a.obs, "stations.json"))))
        for sy in SYSTEMS:
            build_cache(a.nwp, sy, n)
    else:
        {"check": check, "train": train, "predict": predict}[a.cmd](a)

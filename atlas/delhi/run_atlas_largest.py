"""Atlas on LargeST (Liu et al., NeurIPS 2023 Datasets & Benchmarks; github.com/liuxu77/LargeST), SD and GBA.

Protocol exactly as the benchmark's code (data/generate_data_for_training.py, src/base/engine.py):
  * 2019 PeMS flow, 15-minute means, missing = 0; input the last 12 steps (3 h), forecast the next 12 steps;
  * chronological split of the sample index 60 / 20 / 20; z-scaling with the mean and std of the training part;
  * test: batches of 64 in order, the last incomplete batch dropped (as the benchmark's DataLoader does); masked MAE,
    RMSE and MAPE per horizon with the benchmark's own `compute_all_metrics` and its mask rule (label 0 = missing);
    reported at horizons 3, 6, 12 and averaged over all 12, as in the paper's tables.
Atlas: the Atlas world-model core with its spatial engine over all sensors of the network at once (attention whose
bias comes from each sensor pair's east/north offset, distance and the benchmark's road-network adjacency), the
time of day and day of week as forcing, sensor latitude, longitude, lanes and direction as static inputs. Trained from
scratch per dataset; the checkpoint is chosen on the validation split only.

  python run_atlas_largest.py --root /kaggle/working/LargeST --data /kaggle/working/lst --dataset SD --cap 60
"""
import argparse, json, math, os, sys, time

import numpy as np
import torch
import torch.nn as nn

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(ROOT))
from atlas.model import sized, QS                                                   # noqa: E402

DEV = "cuda" if torch.cuda.is_available() else "cpu"
L = H = 12


def log(*a):
    print(*a, flush=True)


def prepare(raw_dir, out_dir, datasets=("sd", "gba")):
    """The benchmark's data steps (data/ca/process_ca_his.ipynb, data/<sub>/generate_<sub>_dataset.ipynb,
    data/generate_data_for_training.py --years 2019), written once to out_dir/<sub>/."""
    import pandas as pd
    meta = pd.read_csv(os.path.join(raw_dir, "ca_meta.csv"))
    log(f"ca_meta columns: {list(meta.columns)}")
    adj = np.load(os.path.join(raw_dir, "ca_rn_adj.npy"))
    his = None
    district = {"sd": [11], "gba": [4], "gla": [7, 8, 12]}
    for ds in datasets:
        d = os.path.join(out_dir, ds)
        if os.path.exists(os.path.join(d, "his.npz")):
            continue
        if his is None:
            his = pd.read_hdf(os.path.join(raw_dir, "ca_his_raw_2019.h5"))
            his = his.resample("15T").mean().round(0).fillna(0)
            log(f"CA 2019 15-min: {his.shape}")
        m = meta[meta.District.isin(district[ds])].reset_index(drop=True)
        ids = m.ID2.values.tolist()
        a = adj[ids][:, ids]
        df = his[m.ID.astype(str).values.tolist()]
        os.makedirs(d, exist_ok=True)
        x = df.values.astype(np.float32)                                    # [T, N]
        tod = ((df.index.values - df.index.values.astype("datetime64[D]")) / np.timedelta64(1, "D")).astype(np.float32)
        dow = (df.index.dayofweek.values / 7).astype(np.float32)
        idx = np.arange(L - 1, len(df) - H, 1)                              # = generate_data_and_idx (min_t, max_t)
        n = len(idx); ntr, nva = round(n * 0.6), round(n * 0.2)
        itr, iva, ite = idx[:ntr], idx[ntr:ntr + nva], idx[ntr + nva:]
        xtr = x[:iva[0] - L]                                                 # the benchmark's scaler range
        np.savez_compressed(os.path.join(d, "his.npz"), x=x, tod=tod, dow=dow, mean=xtr.mean(), std=xtr.std(),
                            idx_train=itr, idx_val=iva, idx_test=ite, adj=a, lat=m.Lat.values, lng=m.Lng.values,
                            lanes=m.Lanes.values if "Lanes" in m else m.Lane.values, dirn=m.Direction.astype(str).values)
        log(f"{ds.upper()}: {x.shape[1]} sensors, {len(x)} steps, samples train/val/test {len(itr)}/{len(iva)}/{len(ite)}")


class Data:
    def __init__(self, f):
        z = np.load(f, allow_pickle=True)
        self.mean, self.std = float(z["mean"]), float(z["std"])
        self.x = torch.from_numpy(z["x"]).to(DEV)                            # raw flow [T, N]
        self.xs = (self.x - self.mean) / self.std
        tod, dow = torch.from_numpy(z["tod"]).to(DEV), torch.from_numpy(z["dow"] * 7).to(DEV)
        self.u = torch.stack([torch.sin(2 * math.pi * tod), torch.cos(2 * math.pi * tod),
                              torch.sin(2 * math.pi * dow / 7), torch.cos(2 * math.pi * dow / 7)], -1)   # [T, 4]
        self.idx = {k: z[f"idx_{k}"] for k in ("train", "val", "test")}
        self.N = self.x.shape[1]
        lat, lng = z["lat"].astype(np.float32), z["lng"].astype(np.float32)
        la, lo = np.radians(lat), np.radians(lng)
        east = 6371 * (lo[None, :] - lo[:, None]) * np.cos((la[None, :] + la[:, None]) / 2) / 100   # 100 km units
        north = 6371 * (la[None, :] - la[:, None]) / 100
        a = z["adj"].astype(np.float32); a = a / max(a.max(), 1e-6)
        geo = np.stack([east, north, np.sqrt(east ** 2 + north ** 2), a], -1).astype(np.float32)
        self.geo = torch.from_numpy(geo).to(DEV)                              # [N, N, 4]
        dirs = {"N": 0, "E": 1, "S": 2, "W": 3}
        dn = np.array([dirs.get(str(s), 0) for s in z["dirn"]])
        st = np.stack([(lat - lat.mean()) / max(lat.std(), 1e-6), (lng - lng.mean()) / max(lng.std(), 1e-6),
                       z["lanes"].astype(np.float32) / 4, np.sin(dn * math.pi / 2), np.cos(dn * math.pi / 2)], 1)
        self.static = torch.from_numpy(st.astype(np.float32)).to(DEV)        # [N, 5]

    def batch(self, ix):
        """ix: sample indices (the last input step), as the benchmark's idx files. Inputs t-11..t, targets t+1..t+12."""
        ix = torch.as_tensor(ix, device=DEV)
        ti = ix[:, None] + torch.arange(-(L - 1), 1, device=DEV)[None]
        to = ix[:, None] + torch.arange(1, H + 1, device=DEV)[None]
        raw_in = self.x[ti]                                                   # [B, L, N]
        mc = (raw_in != 0).float().permute(0, 2, 1)[..., None]               # 0 = missing in the benchmark's data
        yc = self.xs[ti].permute(0, 2, 1)[..., None] * mc
        B = len(ix)
        uc = self.u[ti][:, None].expand(-1, self.N, -1, -1)
        uf = self.u[to][:, None].expand(-1, self.N, -1, -1)
        y = self.x[to].permute(0, 2, 1)                                       # raw [B, N, H]
        return dict(yc=yc, mc=mc, uc=uc, uf=uf, static=self.static[None].expand(B, -1, -1), y=y)


def forward(model, D, b):
    q, rec, _ = model(b["yc"], b["mc"], b["uc"], b["uf"], D.geo, None, b["static"])
    return q[..., 0, :] * D.std + D.mean, rec                                 # [B, N, H, 3] in vehicles


def predict(model, D, split, bs):
    """The benchmark's evaluation order: batches of bs in index order, last incomplete batch dropped."""
    ix = D.idx[split]; n = (len(ix) // bs) * bs
    preds, labels = [], []
    model.eval()
    with torch.no_grad():
        sub = bs if D.N < 1000 else 8                        # same samples and order; smaller pieces fit GPU memory
        for i in range(0, n, sub):
            b = D.batch(ix[i:i + sub])
            with torch.autocast(DEV, dtype=torch.float16, enabled=(DEV == "cuda")):
                q, _ = forward(model, D, b)
            preds.append(q[..., 1].float().permute(0, 2, 1).cpu()); labels.append(b["y"].permute(0, 2, 1).cpu())
    return torch.cat(preds), torch.cat(labels)                                # [S, H, N]


def score(preds, labels, compute_all_metrics, masked_mae):
    mask_value = torch.tensor(0)
    if labels.min() < 1:
        mask_value = labels.min()
    out = {}
    for i in range(H):
        mae, mape, rmse = compute_all_metrics(preds[:, i, :], labels[:, i, :], mask_value)
        out[i + 1] = dict(MAE=mae, RMSE=rmse, MAPE=mape * 100)
    avg = {k: float(np.mean([out[h][k] for h in out])) for k in ("MAE", "RMSE", "MAPE")}
    return out, avg, float(masked_mae(preds, labels, mask_value))


def main(a):
    sys.path.insert(0, a.root)
    from src.utils.metrics import compute_all_metrics, masked_mae             # the benchmark's own metric code
    if a.prepare:
        prepare(a.prepare, a.data, [s.lower() for s in a.dataset.split(",")])
    os.makedirs(a.out, exist_ok=True)
    for ds in a.dataset.split(","):
        t_start = time.time()
        torch.manual_seed(a.seed); np.random.seed(a.seed)
        D = Data(os.path.join(a.data, ds.lower(), "his.npz"))
        model = sized(a.size, L=L, H=H, C=1, U=4, lat_steps=4, spatial=True, geo_dim=4, static=5, fill="interp").to(DEV)
        P = model.n_params()
        log(f"{ds}: {D.N} sensors; Atlas {P:,} parameters (width {model.cfg['d']}); scaler mean {D.mean:.2f} std {D.std:.2f}")
        bs = a.bs if D.N < 1000 else max(4, a.bs * 716 // D.N)
        opt = torch.optim.AdamW(model.parameters(), lr=a.lr, weight_decay=1e-4)
        sched = torch.optim.lr_scheduler.OneCycleLR(opt, a.lr, total_steps=a.steps, pct_start=0.03)
        scaler = torch.amp.GradScaler(enabled=(DEV == "cuda"))
        qs = torch.tensor(QS, device=DEV)
        tr = D.idx["train"]
        best, best_step, bad, f_best = float("inf"), 0, 0, os.path.join(a.out, f"largest_{ds.lower()}_atlas_s{a.seed}.pt")
        t0 = time.time()
        for step in range(1, a.steps + 1):
            model.train()
            b = D.batch(tr[np.random.randint(0, len(tr), bs)])
            with torch.autocast(DEV, dtype=torch.float16, enabled=(DEV == "cuda")):
                hide = (torch.rand_like(b["mc"]) < 0.1).float() * b["mc"]
                mc = b["mc"] - hide
                q, rec, _ = model(b["yc"] * mc, mc, b["uc"], b["uf"], D.geo, None, b["static"])
            q = q[..., 0, :].float()                                          # standardised [B, N, H, 3]
            y = (b["y"] - D.mean) / D.std; m = (b["y"] != 0).float()
            e = y[..., None] - q
            loss = (torch.maximum(qs * e, (qs - 1) * e) * m[..., None]).sum() / m.sum().clamp(min=1) / 3
            loss = loss + 0.1 * ((rec.float() - b["yc"]).abs() * hide).sum() / hide.sum().clamp(min=1)
            opt.zero_grad(set_to_none=True)
            scaler.scale(loss).backward(); scaler.unscale_(opt)
            nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            scaler.step(opt); scaler.update(); sched.step()
            if step % a.every == 0 or step == a.steps:
                p, l = predict(model, D, "val", 64)
                _, v, _ = score(p, l, compute_all_metrics, masked_mae)
                if v["MAE"] < best:
                    best, best_step, bad = v["MAE"], step, 0
                    torch.save(dict(sd=model.state_dict(), cfg=model.cfg), f_best)
                else:
                    bad += 1
                log(f"  {ds} step {step} loss {loss.item():.4f} val MAE {v['MAE']:.3f} RMSE {v['RMSE']:.3f} MAPE {v['MAPE']:.2f}% "
                    f"(best {best:.3f} at {best_step}); {(time.time() - t0) / 60:.1f} min")
                if bad >= a.patience or (time.time() - t_start) / 60 > a.cap:
                    log(f"  stop at step {step} ({'patience' if bad >= a.patience else 'time cap'})"); break
        model.load_state_dict(torch.load(f_best, map_location=DEV)["sd"])
        p, l = predict(model, D, "test", 64)
        hz, avg, _ = score(p, l, compute_all_metrics, masked_mae)
        res = dict(dataset=ds, sensors=D.N, params=P, seed=a.seed, best_step=best_step, val_MAE=best, test_samples=int(p.shape[0]),
                   test={h: hz[h] for h in (3, 6, 12)}, test_avg=avg, test_by_horizon=hz,
                   minutes=round((time.time() - t_start) / 60, 1), protocol="LargeST 2019, 12->12, 6:2:2, benchmark metric code")
        json.dump(res, open(os.path.join(a.out, f"largest_{ds.lower()}_atlas_s{a.seed}.json"), "w"), indent=1)
        log(f"TEST {ds} Atlas ({p.shape[0]} samples): " + " | ".join(
            f"H{h} MAE {hz[h]['MAE']:.2f} RMSE {hz[h]['RMSE']:.2f} MAPE {hz[h]['MAPE']:.2f}%" for h in (3, 6, 12))
            + f" | Avg MAE {avg['MAE']:.2f} RMSE {avg['RMSE']:.2f} MAPE {avg['MAPE']:.2f}%")
        del D, model, opt
        torch.cuda.empty_cache() if DEV == "cuda" else None


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True, help="a clone of github.com/liuxu77/LargeST (its metric code is used)")
    ap.add_argument("--data", required=True, help="folder with <sub>/his.npz")
    ap.add_argument("--prepare", default="", help="folder with ca_his_raw_2019.h5, ca_meta.csv, ca_rn_adj.npy: build the data first")
    ap.add_argument("--dataset", default="SD,GBA")
    ap.add_argument("--out", default=os.environ.get("ATLAS_OUT", "/kaggle/working/res"))
    ap.add_argument("--size", type=int, default=2_000_000)
    ap.add_argument("--seed", type=int, default=2023)
    ap.add_argument("--steps", type=int, default=40000)
    ap.add_argument("--bs", type=int, default=32)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--every", type=int, default=1000)
    ap.add_argument("--patience", type=int, default=6)
    ap.add_argument("--cap", type=float, default=80, help="minutes per dataset")
    main(ap.parse_args())

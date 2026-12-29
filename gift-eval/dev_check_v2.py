"""Development check for Atlas-TS v2 (fev-bench/PREREG_FEV_V2.md), on GIFT-Eval instead of fev-bench.

For each GIFT-Eval configuration: load the saved Atlas-TS weights of the submitted run, apply the v2 rule (holdout =
the last H steps of the fit series; Atlas-TS vs AutoETS vs AutoTheta by scaled quantile loss; switch only if >= 10%
better), then score v1 (Atlas-TS) and v2 (the chosen model) on the same sample of official test windows with GIFT-Eval's
CRPS (mean weighted sum quantile loss). Stop rule: if v2 is worse than v1 overall (geometric mean of v2/v1 > 1), v2
does not go to fev-bench.

  python dev_check_v2.py --weights <dir> --wrapper ../fev-bench/atlas-ts-2/model.py --out dev_v2.csv
"""
import argparse, csv, importlib.util, json, os, time
from pathlib import Path

import numpy as np
import torch

from atlas_ts import QL, AtlasEnsemble, AtlasTS
from run_gifteval import all_configs, row_name

MAX_TEST = 600     # test instances scored per configuration (fixed seed); v1 and v2 on the same ones


def wql(Q, Y):
    """GIFT-Eval CRPS: mean over quantiles of sum(2 * pinball) / sum(|y|), over all scored points."""
    qs = np.asarray(QL)[None, :, None]
    ok = np.isfinite(Y)[:, None, :]
    e = np.where(ok, Y[:, None, :] - Q, 0.0)
    pin = np.maximum(qs * e, (qs - 1) * e)
    den = np.abs(np.where(np.isfinite(Y), Y, 0.0)).sum()
    return float((2 * pin.sum((0, 2)) / den).mean()) if den > 0 else np.nan


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--weights", required=True)
    ap.add_argument("--wrapper", required=True)
    ap.add_argument("--out", default="dev_v2.csv")
    ap.add_argument("--method", default="v2", choices=["v2", "x1", "x12"])
    ap.add_argument("--shard", type=int, default=0)
    ap.add_argument("--shards", type=int, default=1)
    ap.add_argument("--props", default=str(Path(__file__).resolve().parent / "dataset_properties.json"))
    a = ap.parse_args()
    from dotenv import load_dotenv
    load_dotenv()
    from gift_eval.data import Dataset
    from gluonts.time_feature import get_seasonality

    spec = importlib.util.spec_from_file_location("atlas_ts_2", a.wrapper)
    W = importlib.util.module_from_spec(spec); spec.loader.exec_module(W)
    rule = {"x1": W.AtlasTSX1Model, "x12": W.AtlasTSX12Model}.get(a.method, W.AtlasTS2Model)(device="cpu")
    props = json.load(open(a.props))
    done = set()
    if os.path.exists(a.out):
        done = {r["config"] for r in csv.DictReader(open(a.out))}
    else:
        with open(a.out, "w", newline="") as f:
            csv.writer(f).writerow(["config", "choice", "holdout", "n_test", "crps_v1", "crps_v2", "seconds"])
    q = [float(x) for x in QL]
    for ci, (name, term) in enumerate(all_configs()):
        if ci % a.shards != a.shard:
            continue
        row, key = row_name(name, term, props)
        wf = Path(a.weights) / (row.replace("/", "__") + ".pt")
        if row in done or not wf.is_file():
            continue
        t0 = time.time()
        Wt = torch.load(wf, map_location="cpu", weights_only=False)
        models = []
        for sd in Wt["state_dicts"]:
            m = AtlasTS(**dict(Wt["cfg"])); m.load_state_dict(sd); m.eval(); models.append(m)
        ens = AtlasEnsemble(models, Wt["freq"], torch.device("cpu"))
        probe = Dataset(name=name, term=term, to_univariate=False)
        ds = Dataset(name=name, term=term, to_univariate=(probe.target_dim > 1))
        H, season = ds.prediction_length, get_seasonality(ds.freq)
        season = season if 1 <= season <= W.STAT_CONTEXT else 1
        fit_entries = [{"target": np.asarray(e["target"], np.float32), "start": e["start"]} for e in ds.validation_dataset]
        with torch.no_grad():
            if a.method in ("x1", "x12"):
                names, Wq, info = rule._weights(ens, fit_entries, H, season, q)
                choice = a.method if len(names) > 1 else "atlas"
            else:
                choice, info = rule._choose(ens, fit_entries, H, season, q)
        inst = list(ds.test_data)
        idx = np.random.default_rng(0).permutation(len(inst))[:MAX_TEST]
        X = [{"target": np.asarray(inst[i][0]["target"], np.float32), "start": inst[i][0]["start"]} for i in idx]
        Y = np.stack([np.asarray(inst[i][1]["target"], np.float64)[:H] for i in idx])
        with torch.no_grad():
            Q1, _ = rule._atlas_quantiles(ens, X, q)
        c1 = wql(Q1, Y)
        if a.method in ("x1", "x12"):
            F = {"atlas": Q1}
            for n in names:
                if n != "atlas" and Wq[:, names.index(n)].max() > 0:
                    try:
                        F[n] = rule._stat_forecast([x["target"] for x in X], H, n, season, q)[0]
                    except Exception:
                        pass
            c2 = wql(rule._combine(F, names, Wq), Y)
        else:
            c2 = c1 if choice == "atlas" else wql(rule._stat_forecast([x["target"] for x in X], H, choice, season, q)[0], Y)
        with open(a.out, "a", newline="") as f:
            csv.writer(f).writerow([row, choice, json.dumps(info), len(idx), c1, c2, round(time.time() - t0)])
        print(f"{row}: {choice} v1 {c1:.4f} v2 {c2:.4f} ({time.time() - t0:.0f}s)", flush=True)

    import pandas as pd
    d = pd.read_csv(a.out)
    d = d[np.isfinite(d.crps_v1) & np.isfinite(d.crps_v2) & (d.crps_v1 > 0)]
    r = d.crps_v2 / d.crps_v1
    geo = float(np.exp(np.log(r).mean()))
    print(json.dumps(dict(configs=len(d), switched=int((d.choice != "atlas").sum()), method=a.method, geo_v2_over_v1=round(geo, 4),
                          better=int((r < 1).sum()), worse=int((r > 1).sum()),
                          verdict="GO: v2 not worse than v1" if geo <= 1 else "STOP: v2 worse than v1")), flush=True)


if __name__ == "__main__":
    main()

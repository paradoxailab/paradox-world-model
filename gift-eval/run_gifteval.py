"""Run Atlas-TS on GIFT-Eval. Rules: PREREG_GIFTEVAL.md (committed before the test run).

  python run_gifteval.py --mode validate            # dry run: train on the train split, score the validation window
  python run_gifteval.py --mode test                # the single pre-registered test run -> results/Atlas-TS/
  python run_gifteval.py --mode test --configs m4_weekly/W/short ett1/H/short    # a subset (for debugging only)

Needs the GIFT-Eval data on disk (huggingface.co/datasets/Salesforce/GiftEval) and GIFT_EVAL=<path> in the environment.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from atlas_ts import (QL, AtlasEnsemble, SeriesStore, context_candidates, make_predictor, n_calendar,  # noqa: E402
                     train_one)

MODEL_NAME = "Atlas-TS"
SHORT = ["m4_yearly", "m4_quarterly", "m4_monthly", "m4_weekly", "m4_daily", "m4_hourly", "electricity/15T", "electricity/H",
         "electricity/D", "electricity/W", "solar/10T", "solar/H", "solar/D", "solar/W", "hospital", "covid_deaths", "us_births/D",
         "us_births/M", "us_births/W", "saugeenday/D", "saugeenday/M", "saugeenday/W", "temperature_rain_with_missing",
         "kdd_cup_2018_with_missing/H", "kdd_cup_2018_with_missing/D", "car_parts_with_missing", "restaurant", "hierarchical_sales/D",
         "hierarchical_sales/W", "LOOP_SEATTLE/5T", "LOOP_SEATTLE/H", "LOOP_SEATTLE/D", "SZ_TAXI/15T", "SZ_TAXI/H", "M_DENSE/H",
         "M_DENSE/D", "ett1/15T", "ett1/H", "ett1/D", "ett1/W", "ett2/15T", "ett2/H", "ett2/D", "ett2/W", "jena_weather/10T",
         "jena_weather/H", "jena_weather/D", "bitbrains_fast_storage/5T", "bitbrains_fast_storage/H", "bitbrains_rnd/5T",
         "bitbrains_rnd/H", "bizitobs_application", "bizitobs_service", "bizitobs_l2c/5T", "bizitobs_l2c/H"]
MED_LONG = ["electricity/15T", "electricity/H", "solar/10T", "solar/H", "kdd_cup_2018_with_missing/H", "LOOP_SEATTLE/5T",
            "LOOP_SEATTLE/H", "SZ_TAXI/15T", "M_DENSE/H", "ett1/15T", "ett1/H", "ett2/15T", "ett2/H", "jena_weather/10T",
            "jena_weather/H", "bitbrains_fast_storage/5T", "bitbrains_rnd/5T", "bizitobs_application", "bizitobs_service",
            "bizitobs_l2c/5T", "bizitobs_l2c/H"]
PRETTY = {"saugeenday": "saugeen", "temperature_rain_with_missing": "temperature_rain", "kdd_cup_2018_with_missing": "kdd_cup_2018",
          "car_parts_with_missing": "car_parts"}
COLS = ["dataset", "model", "eval_metrics/MSE[mean]", "eval_metrics/MSE[0.5]", "eval_metrics/MAE[0.5]", "eval_metrics/MASE[0.5]",
        "eval_metrics/MAPE[0.5]", "eval_metrics/sMAPE[0.5]", "eval_metrics/MSIS", "eval_metrics/RMSE[mean]", "eval_metrics/NRMSE[mean]",
        "eval_metrics/ND[0.5]", "eval_metrics/mean_weighted_sum_quantile_loss", "domain", "num_variates"]
RES_KEYS = ["MSE[mean]", "MSE[0.5]", "MAE[0.5]", "MASE[0.5]", "MAPE[0.5]", "sMAPE[0.5]", "MSIS", "RMSE[mean]", "NRMSE[mean]",
            "ND[0.5]", "mean_weighted_sum_quantile_loss"]

# ---- the pre-registered settings (PREREG_GIFTEVAL.md section 3-4); change nothing here after the commit
ARCH = dict(d=256, enc_depth=2, dyn_depth=2, lat_steps=8, mlp=2, drop=0.1)
STEPS = {"short": 3000, "medium": 4000, "long": 5000}
SEEDS = (1, 2, 3)            # seed 1 selects the context length; seeds 1-3 at that length are averaged
PATIENCE, EVAL_EVERY, LR = 8, 100, 1e-3


def all_configs():
    return [(n, "short") for n in SHORT] + [(n, t) for n in MED_LONG for t in ("medium", "long")]


def row_name(name, term, props):
    key = PRETTY.get(name.split("/")[0].lower(), name.split("/")[0].lower())
    freq = name.split("/")[1] if "/" in name else props[key]["frequency"]
    return f"{key}/{freq}/{term}", key


def batch_for(L):
    return 256 if L <= 256 else (128 if L <= 512 else 64)


def metrics():
    from gluonts.ev.metrics import MAE, MAPE, MASE, MSE, MSIS, ND, NRMSE, RMSE, SMAPE, MeanWeightedSumQuantileLoss
    return [MSE(forecast_type="mean"), MSE(forecast_type=0.5), MAE(), MASE(), MAPE(), SMAPE(), MSIS(), RMSE(), NRMSE(), ND(),
            MeanWeightedSumQuantileLoss(quantile_levels=list(QL))]


def fit(entries, H, freq, season, term, device, log):
    """Context length chosen on the holdout with seed 1, then seeds 1-3 at that length (PREREG section 3-4)."""
    Sk = max(1, min(ARCH["lat_steps"], H)); Sk = Sk * -(-H // Sk)
    U = n_calendar(freq)
    min_len = min(len(e["target"]) for e in entries)
    cands = context_candidates(H, season, min_len)
    tried = {}
    for L in cands:
        store = SeriesStore(entries, L, H, freq, Sk)
        m, info = train_one(store, L, H, store.U, STEPS[term], batch_for(L), device, SEEDS[0], lr=LR, patience=PATIENCE,
                            eval_every=EVAL_EVERY, log=log, **ARCH)
        tried[L] = (m, info, store); log(f"  L={L}: holdout pinball {info['best_holdout']:.4f} ({info['params']:,} params)")
    L = min(tried, key=lambda k: tried[k][1]["best_holdout"])
    models, infos = [tried[L][0]], [tried[L][1]]
    for s in SEEDS[1:]:
        m, info = train_one(tried[L][2], L, H, tried[L][2].U, STEPS[term], batch_for(L), device, s, lr=LR, patience=PATIENCE,
                            eval_every=EVAL_EVERY, log=log, **ARCH)
        models.append(m); infos.append(info)
    return AtlasEnsemble(models, freq, device), dict(context_candidates=cands, context_chosen=L, U=U,
                                                     holdout={str(k): v[1]["best_holdout"] for k, v in tried.items()},
                                                     seeds=[dict(seed=s, **i) for s, i in zip(SEEDS, infos)])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["validate", "test"], required=True)
    ap.add_argument("--configs", nargs="*", default=None, help="row names such as ett1/H/short (default: all 97)")
    ap.add_argument("--out", default=None)
    ap.add_argument("--props", default=str(Path(__file__).resolve().parent / "dataset_properties.json"))
    ap.add_argument("--suite", choices=["gifteval", "boomlet"], default="gifteval",
                    help="boomlet: Datadog BOOMLET (32 datasets x short/medium/long), data from env BOOM, --props boomlet_properties.json")
    a = ap.parse_args()

    from dotenv import load_dotenv
    load_dotenv()
    from gift_eval.data import Dataset
    from gluonts.dataset.split import split
    from gluonts.model import evaluate_model
    from gluonts.time_feature import get_seasonality

    props = json.load(open(a.props))
    out = Path(a.out or (f"results/{MODEL_NAME}" if a.mode == "test" else f"validation/{MODEL_NAME}"))
    out.mkdir(parents=True, exist_ok=True)
    csv_path, log_path = out / "all_results.csv", out / "train_log.jsonl"
    done = {r["dataset"] for r in csv.DictReader(open(csv_path))} if csv_path.is_file() else set()
    if not csv_path.is_file():
        with csv_path.open("w", newline="") as f:
            csv.writer(f).writerow(COLS)
    try:
        sha = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=Path(__file__).resolve().parent, text=True).strip()
    except Exception:
        sha = "unknown"
    device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
    log = lambda m: print(m, flush=True)
    log(f"Atlas-TS on GIFT-Eval, mode={a.mode}, device={device}, code commit {sha}")

    if a.suite == "boomlet":                                   # same method; BOOM's own config list and naming
        configs = [(n, t) for n in props for t in ("short", "medium", "long")
                   if not (t != "short" and props[n]["term"] == "short")]
    else:
        configs = all_configs()
    for name, term in configs:
        if a.suite == "boomlet":
            row, key = f"{name}/{props[name]['frequency']}/{term}", name
        else:
            row, key = row_name(name, term, props)
        if a.configs and row not in a.configs:
            continue
        if row in done:
            log(f"skip (done): {row}"); continue
        t0 = time.time()
        kw = {"storage_env_var": "BOOM"} if a.suite == "boomlet" else {}
        probe = Dataset(name=name, term=term, to_univariate=False, **kw)
        ds = Dataset(name=name, term=term, to_univariate=(probe.target_dim > 1), **kw)
        H, freq, season = ds.prediction_length, ds.freq, get_seasonality(ds.freq)
        if a.mode == "test":
            fit_entries = list(ds.validation_dataset)          # train split + one validation horizon (as other entries do)
            test_data = ds.test_data
        else:
            fit_entries = list(ds.training_dataset)            # the validation horizon is never seen in training
            _, tmpl = split(ds.validation_dataset, offset=-H)
            test_data = tmpl.generate_instances(prediction_length=H, windows=1, distance=H)
        log(f"== {row}: series={len(fit_entries)} H={H} freq={freq} season={season} windows={ds.windows}")
        ens, info = fit(fit_entries, H, freq, season, term, device, log)
        pred = make_predictor(ens, batch_size=256 if ens.L <= 256 else 64)
        res = evaluate_model(pred, test_data=test_data, metrics=metrics(), batch_size=512, axis=None, mask_invalid_label=True,
                             allow_nan_forecast=False, seasonality=season)
        row_out = [row, MODEL_NAME] + [float(res[k][0]) for k in RES_KEYS] + [(props[key]["domain"][-1] if isinstance(props[key]["domain"], list) else props[key]["domain"]),
                                                                   props[key]["num_variates"]]
        with csv_path.open("a", newline="") as f:
            csv.writer(f).writerow(row_out)
        info.update(config=row, mode=a.mode, code_commit=sha, nonfinite_replaced=pred.n_nonfinite, seconds=time.time() - t0,
                    MASE=row_out[5], CRPS=row_out[12])
        with log_path.open("a") as f:
            f.write(json.dumps(info, default=float) + "\n")
        if a.mode == "test":                                   # weights of every seed, for the Hugging Face release
            wdir = out / "weights"; wdir.mkdir(exist_ok=True)
            torch.save({"config": row, "cfg": ens.models[0].cfg, "freq": freq, "code_commit": sha,
                        "state_dicts": [{k: v.cpu() for k, v in m.state_dict().items()} for m in ens.models]},
                       wdir / (row.replace("/", "__") + ".pt"))
        log(f"   done {row}: MASE={row_out[5]:.4f} CRPS={row_out[12]:.4f} L={info['context_chosen']} [{time.time() - t0:.0f}s]")
        if device.type == "cuda":
            torch.cuda.empty_cache()


if __name__ == "__main__":
    main()

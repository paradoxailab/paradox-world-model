"""Evaluate Atlas-TS from the saved weights of the submitted run, without retraining.

Each weights file (results/Atlas-TS/weights/<config>.pt, one per configuration) holds the three seed models of the
submitted test run. This script loads them, forecasts the official GIFT-Eval test windows exactly as run_gifteval.py
does, and writes a CSV in the leaderboard format, so the reported numbers can be checked without the run-to-run
variance of training from scratch.

  python eval_from_weights.py --weights <dir with *.pt> --configs bizitobs_application/10S/medium bizitobs_application/10S/long
  (GIFT_EVAL must point at the Salesforce/GiftEval data, as for run_gifteval.py)
"""
import argparse, csv, json, os
from pathlib import Path

import torch

from atlas_ts import AtlasEnsemble, AtlasTS, make_predictor
from run_gifteval import COLS, MODEL_NAME, RES_KEYS, all_configs, metrics, row_name


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--weights", required=True)
    ap.add_argument("--configs", nargs="*", default=None, help="row names (default: every weights file present)")
    ap.add_argument("--out", default="from_weights.csv")
    ap.add_argument("--props", default=str(Path(__file__).resolve().parent / "dataset_properties.json"))
    a = ap.parse_args()
    from dotenv import load_dotenv
    load_dotenv()
    from gift_eval.data import Dataset
    from gluonts.model import evaluate_model
    from gluonts.time_feature import get_seasonality

    props = json.load(open(a.props))
    device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
    rows = []
    for name, term in all_configs():
        row, key = row_name(name, term, props)
        wf = Path(a.weights) / (row.replace("/", "__") + ".pt")
        if (a.configs and row not in a.configs) or not wf.is_file():
            continue
        W = torch.load(wf, map_location="cpu", weights_only=False)
        cfg = dict(W["cfg"])
        models = []
        for sd in W["state_dicts"]:
            m = AtlasTS(**cfg).to(device); m.load_state_dict(sd); m.eval(); models.append(m)
        ens = AtlasEnsemble(models, W["freq"], device)
        probe = Dataset(name=name, term=term, to_univariate=False)
        ds = Dataset(name=name, term=term, to_univariate=(probe.target_dim > 1))
        season = get_seasonality(ds.freq)
        pred = make_predictor(ens, batch_size=256 if ens.L <= 256 else 64)
        res = evaluate_model(pred, test_data=ds.test_data, metrics=metrics(), batch_size=512, axis=None,
                             mask_invalid_label=True, allow_nan_forecast=False, seasonality=season)
        out = [row, MODEL_NAME] + [float(res[k][0]) for k in RES_KEYS] + [props[key]["domain"], props[key]["num_variates"]]
        rows.append(out)
        print(f"{row}: MASE={out[5]:.4f} CRPS={out[12]:.4f} (L={cfg['L']}, {len(models)} seeds, code {W.get('code_commit', '?')[:7]})",
              flush=True)
    with open(a.out, "w", newline="") as f:
        w = csv.writer(f); w.writerow(COLS); w.writerows(rows)


if __name__ == "__main__":
    main()

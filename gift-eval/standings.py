"""Place an all_results.csv on the GIFT-Eval leaderboard: relative MASE and CRPS (each divided by Seasonal Naive per
configuration, geometric mean over the 97), and the rank among all entries and within each model type.

  python standings.py --gift <path to a gift-eval checkout> --ours results/Atlas-TS/all_results.csv
"""
import argparse
import glob
import json
import os

import numpy as np
import pandas as pd

M, C = "eval_metrics/MASE[0.5]", "eval_metrics/mean_weighted_sum_quantile_loss"


def score(df, base):
    common = df.index.intersection(base.index)
    if len(common) < 97:
        return len(common), np.nan, np.nan
    return (len(common), float(np.exp(np.mean(np.log(df.loc[common, M] / base.loc[common, M])))),
            float(np.exp(np.mean(np.log(df.loc[common, C] / base.loc[common, C])))))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gift", required=True)
    ap.add_argument("--ours", required=True)
    ap.add_argument("--name", default="Atlas-TS")
    ap.add_argument("--type", default="deep-learning")
    a = ap.parse_args()
    base = pd.read_csv(os.path.join(a.gift, "results/Seasonal_Naive/all_results.csv")).set_index("dataset")
    rows = []
    for d in sorted(glob.glob(os.path.join(a.gift, "results/*"))):
        f = os.path.join(d, "all_results.csv")
        if not os.path.exists(f) or os.path.basename(d) == a.name:
            continue
        cfg = json.load(open(os.path.join(d, "config.json"))) if os.path.exists(os.path.join(d, "config.json")) else {}
        n, m, c = score(pd.read_csv(f).set_index("dataset"), base)
        rows.append((os.path.basename(d), cfg.get("model_type"), n, m, c, cfg.get("org")))
    n, m, c = score(pd.read_csv(a.ours).set_index("dataset"), base)
    rows.append((a.name + " (ours)", a.type, n, m, c, "ParadoxAI Lab"))
    r = pd.DataFrame(rows, columns=["model", "type", "configs", "MASE", "CRPS", "org"]).dropna(subset=["CRPS"])
    r = r.sort_values("CRPS").reset_index(drop=True); r.index += 1
    me = r[r.model == a.name + " (ours)"]
    if me.empty:
        print(f"ours covers {n} of 97 configurations; no rank until all 97 are done")
        return
    pos = int(me.index[0]); typ = r[r.type == a.type].reset_index(drop=True)
    tpos = int(typ.index[typ.model == a.name + " (ours)"][0]) + 1
    print(f"{a.name}: relative MASE {m:.4f}, CRPS {c:.4f} -> rank {pos} of {len(r)} overall by CRPS; "
          f"{tpos} of {len(typ)} among '{a.type}'")
    pd.set_option("display.width", 200)
    print(r.iloc[max(0, pos - 6):pos + 5].to_string())
    print(f"\nTop of '{a.type}':"); print(typ.head(8).to_string())


if __name__ == "__main__":
    main()

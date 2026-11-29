"""Atlas-WX step 3 check (PREREG_WX §1, §8): coverage of the issued-forecast archive before the system list is frozen.

For every system and month file: runs present against runs expected (00 and 12 UTC), and the share of finite values per
variable and lead band (day 1, days 2-3, days 4-7) over all runs and stations. Writes nwp_coverage.json.

  python nwp_check.py --nwp /content/drive/MyDrive/PWM-WX/nwp --out /content/drive/MyDrive/PWM-WX/stage2
"""
import argparse, glob, json, os

import numpy as np

VARS = ["T", "Td", "WS", "WD", "SLP", "P"]                     # fetch order
BANDS = {"day1": (0, 24), "days2-3": (25, 72), "days4-7": (73, 168)}


def main(a):
    out = {}
    for system in ("ifs", "gfs", "aifs"):
        rows = []
        for f in sorted(glob.glob(os.path.join(a.nwp, system, f"{system}_*.npz"))):
            z = np.load(f)
            V = z["values"]; steps = z["steps"]; runs = z["runs"]
            ym = os.path.basename(f).split("_")[1][:6]
            y, m = int(ym[:4]), int(ym[4:])
            days = (np.datetime64(f"{y + (m == 12)}-{m % 12 + 1:02d}-01") - np.datetime64(f"{y}-{m:02d}-01")).astype(int)
            r = dict(month=ym, runs=int(V.shape[0]), runs_expected=int(2 * days), stations=int(V.shape[2]),
                     steps=int(len(steps)), max_step=int(steps[-1]))
            for b, (l0, l1) in BANDS.items():
                sel = (steps >= l0) & (steps <= l1)
                if not sel.any():
                    continue
                x = V[:, sel]
                r[b] = {v: round(float(np.isfinite(x[..., i]).mean()), 4) for i, v in enumerate(VARS)}
            st_any = np.isfinite(V[..., 0]).any((0, 1))
            r["stations_with_T"] = int(st_any.sum())
            rows.append(r)
            print(system, ym, r["runs"], "/", r["runs_expected"], "runs; T day1",
                  r.get("day1", {}).get("T"), "; stations with T", r["stations_with_T"], flush=True)
        out[system] = rows
    os.makedirs(a.out, exist_ok=True)
    json.dump(out, open(os.path.join(a.out, "nwp_coverage.json"), "w"), indent=1)
    for s, rows in out.items():
        print(f"{s}: {len(rows)} months, runs {sum(r['runs'] for r in rows)} of {sum(r['runs_expected'] for r in rows)}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--nwp", required=True); ap.add_argument("--out", required=True)
    main(ap.parse_args())

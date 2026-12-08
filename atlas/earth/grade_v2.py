"""Grade the PREREG_EARTH_V2 §6 predictions H-1..H-9 from the single 2026 scoring runs (read-only).

    python3 atlas/earth/grade_v2.py --v2 atlas/earth/results_v2/results.json --v1 atlas/earth/results_v2/results_v1_2026.json

Writes atlas/earth/results_v2/PREDICTIONS.md and prints it. Rules are exactly those of PREREG_EARTH_V2 §6 and
addendum 2 (H-8: LOSS cells over the cells present in both runs, excluding cells whose opponent is v1 itself).
"""
import argparse, json, os

NWP = ("ifs", "ifs bc", "gfs", "gfs bc", "aifs", "aifs bc")
P = {"H-1": 0.85, "H-2": 0.55, "H-3": 0.45, "H-4": 0.50, "H-5": 0.60, "H-6": 0.50, "H-7": 0.60, "H-8": 0.80, "H-9": 0.60}
TEXT = {
    "H-1": "Weather day-1 T, rest of world and India: v2 WINs against v1",
    "H-2": "Weather day-1 T, rest of world: v2 WINs against bias-corrected IFS",
    "H-3": "Weather day-1 T, India: v2 WINs against bias-corrected AIFS",
    "H-4": "Weather day-1 SLP, rest of world: no LOSS against any NWP opponent",
    "H-5": "Ocean day-1 wave height: v2 WINs against raw GFS-Wave",
    "H-6": "Sunlight day 1: v2 WINs against bias-corrected GFS DSWRF",
    "H-7": "Weather day-1 T, India: v2 TIEs or LOSES against Atlas-WX Stage 2 (if tested)",
    "H-8": "Across the families v1 and v2 share in 2026, v2 has fewer LOSS cells than v1",
    "H-9": "Air, India, day-1 PM2.5: v2 still WINs against bias-corrected CAMS",
}


def key(r):
    return (r["element"], r["variable"], r["region"], r["band"], r["opponent"])


def cell(R, e, v, reg, b, o):
    return R.get((e, v, reg, b, o))


def fmt(c):
    if c is None:
        return "not scored"
    return f"{c['verdict']} (MAE {c['mae_atlas']:.4g} vs {c['mae_opp']:.4g}, Holm p {c['p_holm']:.2g})"


def grade(v2, v1):
    R = {key(r): r for r in v2["results"]}
    out = {}
    v1o = "Atlas-Earth-10M v1"
    a, b = cell(R, "weather", "T", "rest of world", "day 1", v1o), cell(R, "weather", "T", "India", "day 1", v1o)
    out["H-1"] = (None if a is None or b is None else a["verdict"] == "WIN" and b["verdict"] == "WIN",
                  f"rest of world {fmt(a)}; India {fmt(b)}")
    c = cell(R, "weather", "T", "rest of world", "day 1", "ifs bc")
    out["H-2"] = (None if c is None else c["verdict"] == "WIN", fmt(c))
    c = cell(R, "weather", "T", "India", "day 1", "aifs bc")
    out["H-3"] = (None if c is None else c["verdict"] == "WIN", fmt(c))
    cs = {o: cell(R, "weather", "SLP", "rest of world", "day 1", o) for o in NWP}
    got = {o: c for o, c in cs.items() if c is not None}
    out["H-4"] = (None if not got else all(c["verdict"] != "LOSS" for c in got.values()),
                  "; ".join(f"{o} {c['verdict']}" for o, c in got.items()))
    c = cell(R, "ocean", "WVHT", "rest of world", "day 1", "GFS-Wave")
    out["H-5"] = (None if c is None else c["verdict"] == "WIN", fmt(c))
    c = cell(R, "sunlight (3-h mean)", "SOLARAD", "USA", "day 1", "GFS DSWRF bc")
    out["H-6"] = (None if c is None else c["verdict"] == "WIN", fmt(c))
    s2 = [r for r in v2["results"] if r["opponent"].startswith("Atlas-WX") and r["variable"] == "T"
          and r["region"] == "India" and r["band"] == "day 1"]
    out["H-7"] = (None if not s2 else all(r["verdict"] in ("TIE", "LOSS") for r in s2),
                  "Atlas-WX Stage 2 not tested (addendum 1 §4)" if not s2 else "; ".join(fmt(r) for r in s2))
    if v1 is None:
        out["H-8"] = (None, "v1 2026 scoring run not available")
    else:
        R1 = {key(r): r for r in v1["results"]}
        shared = [k for k in R if k in R1 and not k[4].startswith("Atlas-Earth-10M v1")]
        l2 = sum(R[k]["verdict"] == "LOSS" for k in shared); l1 = sum(R1[k]["verdict"] == "LOSS" for k in shared)
        out["H-8"] = (l2 < l1, f"{len(shared)} shared cells: LOSS v2 {l2}, v1 {l1}")
    c = cell(R, "air", "PM2.5", "India", "day 1", "CAMS (day 1) bc")
    out["H-9"] = (None if c is None else c["verdict"] == "WIN", fmt(c))
    return out


def brier(out):
    s = [(P[h] - (1.0 if ok else 0.0)) ** 2 for h, (ok, _) in out.items() if ok is not None]
    return (sum(s) / len(s), len(s)) if s else (float("nan"), 0)


def main(a):
    v2 = json.load(open(a.v2))
    v1 = json.load(open(a.v1)) if a.v1 and os.path.exists(a.v1) else None
    out = grade(v2, v1)
    L = ["# Atlas-Earth-10M-H: pre-registered predictions, graded once (2026 test)", "",
         "Predictions and probabilities from atlas/PREREG_EARTH_V2.md §6 (fixed before any v2 training); H-8 rule from "
         "addendum 2. Verdicts are those of the single scoring run (results.json).", "",
         "| | Prediction | P | Outcome | Evidence |", "|---|---|---:|---|---|"]
    for h, (ok, ev) in out.items():
        res = "not tested" if ok is None else ("**held**" if ok else "**failed**")
        L.append(f"| {h} | {TEXT[h]} | {P[h]:.2f} | {res} | {ev} |")
    b, n = brier(out)
    held = sum(1 for ok, _ in out.values() if ok); tested = sum(1 for ok, _ in out.values() if ok is not None)
    L += ["", f"{held} of {tested} tested predictions held; Brier score {b:.3f} over {n} (lower is better; "
          f"0.25 = always saying 0.5)."]
    txt = "\n".join(L) + "\n"
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    open(a.out, "w").write(txt)
    print(txt)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--v2", default="atlas/earth/results_v2/results.json")
    ap.add_argument("--v1", default="atlas/earth/results_v2/results_v1_2026.json")
    ap.add_argument("--out", default="atlas/earth/results_v2/PREDICTIONS.md")
    main(ap.parse_args())

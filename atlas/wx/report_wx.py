"""Atlas-WX: the 2025 test written up from score_wx.py's families_2025.json (atlas/PREREG_WX.md §5-§7).

Writes atlas/wx/results/TEST_2025.md (every family, wins and losses), TEST_2025_families.csv (every family x opponent)
and TEST_2025_predictions.json (W3-W8 scored; W9 not tested; W10 waits for the live test). A superlative is never
written here: §6 needs a WIN against every opponent in the 2025 test AND the live test, so families that win everything
in 2025 are listed only as "candidates, pending the live test".

  python report_wx.py --families PWM-WX/score/families_2025.json [--stage2 PWM-WX/stage2/wx_s2_s700.json]
"""
import argparse, csv, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
VARS = [("T", "T (MAE, °C)"), ("Td", "Td (MAE, °C)"), ("WS", "WS (MAE, m/s)"), ("SLP", "SLP (MAE, hPa)"),
        ("P6", "P6 (MAE, mm)"), ("P6_crps", "P6 (CRPS, mm)")]
SHORT = {"T": "T", "Td": "Td", "WS": "WS", "SLP": "SLP", "P6": "P6 MAE", "P6_crps": "P6 CRPS"}
BANDS = ["day1", "days2-3", "days4-7"]
BAND_NAME = {"day1": "Day 1", "days2-3": "Days 2–3", "days4-7": "Days 4–7"}
REGIONS = ["India", "Europe", "North America", "East Asia", "Rest of world"]
OPP_NAME = {"raw_ifs": "IFS", "bc_ifs": "IFS (bias-corr.)", "raw_gfs": "GFS", "bc_gfs": "GFS (bias-corr.)",
            "raw_aifs": "AIFS", "bc_aifs": "AIFS (bias-corr.)", "mos": "MOS", "persistence": "Persistence",
            "climatology": "Climatology"}


def verdict_of(rows, v, band, rg, opp):
    for r in rows:
        if (r["variable"], r["band"], r["region"], r["opponent"]) == (v, band, rg, opp):
            return r["verdict"]
    return "n/a"


def predictions(rows):
    def allwin(v, b, opp):                       # None when a region could not be scored
        vs = [verdict_of(rows, v, b, rg, opp) for rg in REGIONS]
        return None if "n/a" in vs else all(x == "WIN" for x in vs)

    def one(v, b, rg, opp, want_win=True):
        x = verdict_of(rows, v, b, rg, opp)
        return None if x == "n/a" else ((x == "WIN") == want_win)
    out = {
        "W3": dict(text="Day 1, T: WIN against raw ECMWF IFS in all five regions", p=0.85, held=allwin("T", "day1", "raw_ifs")),
        "W4": dict(text="Day 1, T: WIN against bias-corrected IFS in all five regions", p=0.65, held=allwin("T", "day1", "bc_ifs")),
        "W5": dict(text="Day 1, T: WIN against the MOS baseline in all five regions", p=0.40, held=allwin("T", "day1", "mos")),
        "W6": dict(text="Day 1, SLP: not a WIN against bias-corrected IFS in Europe", p=0.55,
                   held=one("SLP", "day1", "Europe", "bc_ifs", want_win=False)),
        "W7": dict(text="Days 4–7, T: WIN against bias-corrected IFS in all five regions", p=0.30, held=allwin("T", "days4-7", "bc_ifs")),
        "W8": dict(text="Day 1, P6 CRPS: WIN against bias-corrected IFS in India", p=0.40,
                   held=one("P6_crps", "day1", "India", "bc_ifs")),
        "W9": dict(text="Day 1, T: WIN against the WeatherNext 2 ensemble mean, if tested", p=0.45, held=None,
                   note="not tested (deviation 2)"),
        "W10": dict(text="Live test agrees with the 2025 test in >= 80% of the families it covers", p=0.70, held=None,
                    note="waits for the live test"),
    }
    return out


def main(a):
    rows = json.load(open(a.families))
    opps = [o for o in OPP_NAME if any(r["opponent"] == o for r in rows)]
    out_dir = a.out or os.path.join(HERE, "results")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "TEST_2025_families.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["variable", "band", "region", "opponent", "verdict", "mean_diff", "ci95_lo", "ci95_hi", "p_holm",
                    "n_pairs", "stations"])
        for r in rows:
            ci = r.get("ci95") or [None, None]
            w.writerow([r["variable"], r["band"], r["region"], r["opponent"], r["verdict"], r.get("mean_diff"), ci[0],
                        ci[1], r.get("p_holm"), r.get("n_pairs"), r.get("stations")])
    tally = {k: sum(r["verdict"] == k for r in rows) for k in ("WIN", "TIE", "LOSS", "n/a")}
    L = ["# Atlas-WX — the 2025 test", "",
         "Rules: [`atlas/PREREG_WX.md`](../../PREREG_WX.md) §4–§6 and the Stage 2 addendum (30 Nov 2026). Model: the "
         "selected 10M core widened to read the issued IFS, GFS and AIFS forecasts (Stage 2, trained on 2024 only). "
         "Test: every frozen station, forecast starts 00 and 12 UTC through 2025, scored once. Each cell compares "
         "Atlas-WX with one opponent on the same station-hours: **WIN** = lower error, Holm-adjusted p < 0.01 and the "
         "station-bootstrap 95% interval excludes 0; **LOSS** the mirror; otherwise **TIE**.", ""]
    if a.stage2 and os.path.exists(a.stage2):
        s2 = json.load(open(a.stage2))
        s0 = (s2.get("val_step0") or {}).get("E2")
        L += [f"Stage 2 training: best validation E2 {s2.get('val_best'):.4f} at step {s2.get('best_step')} of "
              f"{s2.get('steps')}" + (f" (step 0, the widened 10M: {s0:.4f})" if s0 is not None else "") +
              f"; {s2.get('params', 0):,} parameters.", ""]
    L += [f"**All {len(rows)} family × opponent comparisons: {tally['WIN']} WIN, {tally['TIE']} TIE, {tally['LOSS']} "
          f"LOSS, {tally['n/a']} not scorable (no common station-hours).** Every one is in "
          "[`TEST_2025_families.csv`](TEST_2025_families.csv).", ""]
    cand = []
    for v, vname in VARS:
        L += [f"## {vname}", "", "Wins / ties / losses over the opponents; ★ = WIN against every opponent in the family "
              "(a claim candidate, pending the live test).", "",
              "| Region | " + " | ".join(BAND_NAME[b] for b in BANDS) + " |", "|---|" + "---|" * len(BANDS)]
        for rg in REGIONS:
            cells = []
            for b in BANDS:
                vs = [verdict_of(rows, v, b, rg, o) for o in opps]
                scored = [x for x in vs if x != "n/a"]
                if not scored:
                    cells.append("n/a"); continue
                wn, tn, ln = (sum(x == k for x in scored) for k in ("WIN", "TIE", "LOSS"))
                star = " ★" if wn == len(opps) else ""
                if star:
                    cand.append(f"{SHORT[v]}, {BAND_NAME[b]}, {rg}")
                cells.append(f"{wn} / {tn} / {ln}{star}")
            L.append(f"| {rg} | " + " | ".join(cells) + " |")
        L += ["", "<details><summary>Against each opponent</summary>", "",
              "| Region | Band | " + " | ".join(OPP_NAME[o] for o in opps) + " |", "|---|---|" + "---|" * len(opps)]
        for rg in REGIONS:
            for b in BANDS:
                L.append(f"| {rg} | {BAND_NAME[b]} | " + " | ".join(verdict_of(rows, v, b, rg, o) for o in opps) + " |")
        L += ["", "</details>", ""]
    UNIT = {"T": "°C", "Td": "°C", "WS": "m/s", "SLP": "hPa", "P6": "mm", "P6_crps": "mm"}
    L += ["## How large the differences are", "",
          "Mean error difference, Atlas-WX minus the opponent (negative = Atlas-WX better), shown as the range over the "
          "five regions. Every value is in the CSV.", "",
          "| Variable | Band | vs IFS (bias-corr.) | vs AIFS (bias-corr.) | vs MOS | vs raw IFS |", "|---|---|---|---|---|---|"]
    for v, vname in VARS:
        for b in BANDS:
            cells = []
            for o in ("bc_ifs", "bc_aifs", "mos", "raw_ifs"):
                ds = [r["mean_diff"] for r in rows if (r["variable"], r["band"], r["opponent"]) == (v, b, o)
                      and r.get("mean_diff") is not None]
                cells.append(f"{min(ds):+.3f} to {max(ds):+.3f}" if ds else "n/a")
            L.append(f"| {SHORT[v]} ({UNIT[v]}) | {BAND_NAME[b]} | " + " | ".join(cells) + " |")
    L += ["", "## Claim candidates (2025 test only)", "",
          "§6 allows a superlative only where Atlas-WX WINs against every opponent in the 2025 test **and** the live "
          "test. None is claimed yet. Families that win against every opponent in 2025:", ""]
    L += [f"- {c}" for c in cand] or ["- none"]
    P = predictions(rows)
    L += ["", "## Predictions (§7)", "", "| | Prediction | P | Outcome |", "|---|---|---:|---|"]
    for k, p in P.items():
        o = p.get("note", "not scorable (no common station-hours)") if p["held"] is None else ("held" if p["held"] else "**failed**")
        L.append(f"| {k} | {p['text']} | {p['p']:.2f} | {o} |")
    L += ["", "W1, W2, W11–W13 (Stage 1) are in [`STAGE1.md`](STAGE1.md).", "",
          "## Notes", "",
          "- **MOS fallback.** As coded before the test (`score_wx.py`), MOS falls back to bias-corrected IFS at a "
          "station and lead with fewer than 120 training rows in 2024. Indian 6 h precipitation reports are sparse, so "
          "there MOS equals bias-corrected IFS (identical rows in the CSV).",
          "- **Thin cells.** India P6 rests on about 10,000 station-hours at 95 stations; AIFS's archive starts later "
          "than IFS's and GFS's, so its comparisons cover fewer station-hours (see `n_pairs`). Ten cells have no common "
          "station-hours and are not scored.",
          "- **Same inputs for everyone.** Raw, bias-corrected and MOS opponents read the same issued runs as Atlas-WX "
          "(the freshest 00/12 UTC run issued at least 6 h before each start), through the same interpolation.",
          "- **Not tested:** WeatherNext 2, GraphCast and other ML weather models (deviation 2). No superlative is "
          "claimed; §6 also needs the live test.", ""]
    open(os.path.join(out_dir, "TEST_2025.md"), "w").write("\n".join(L))
    json.dump(P, open(os.path.join(out_dir, "TEST_2025_predictions.json"), "w"), indent=1)
    print(json.dumps(dict(tally=tally, candidates=len(cand), predictions={k: p["held"] for k, p in P.items()})))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--families", required=True); ap.add_argument("--stage2", default="")
    ap.add_argument("--out", default="")
    main(ap.parse_args())

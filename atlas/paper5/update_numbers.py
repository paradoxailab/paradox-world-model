"""Daily numbers for the threshold paper (atlas/paper5): writes live.tex, ledger.tex and models.tex from committed
records only. Never edit those three files by hand.

What it reads (each part switches from "pending" to numbers by itself once its result file is committed):
  - Atlas-WX live test (atlas/PREREG_WX.md): forecasts committed on branch wx-live-log before their weather happened,
    and missed 00/12 UTC starts since 3 Dec 2026. No interim score is computed. When the single end-of-test scoring is
    committed as atlas/wx/results/LIVE_TEST.json ({"wins", "ties", "losses", "agree_frac", ...}), its totals appear.
  - Atlas-Earth-10M-H (v2): its 2026 totals (atlas/earth/results_v2/results.json).
  - Atlas-Earth-10M-A (v3): training validation (results_v3/*_hist.json), the exploratory India check
    (results_v3/val_india/val_india_v3.json), seed replicates (results_v3/replicates/seed<N>/val_india_v3.json and
    *_hist.json), and the single Dec 2026 - Feb 2027 test once results_v3/test/results.json exists.
  - Prediction ledger (ledger.json, every pre-registered prediction with its probability and outcome). Outcomes still
    pending are filled from results_v3/test/PREDICTIONS.json ({"A-1": {"held": true|false|null, "note": ...}}) and
    atlas/wx/results/LIVE_TEST_predictions.json (same format, for W10) when those files exist.
  - Model inventory: the family summary table of MODELS_ALL.md.

  python update_numbers.py            # then: latexmk -pdf main.tex
"""
import datetime as dt, glob, json, math, os, re, subprocess
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
EARTH = os.path.join(REPO, "atlas", "earth")
R3 = os.path.join(EARTH, "results_v3")
FIRST = dt.datetime(2026, 12, 3, 0)


def git(*a):
    return subprocess.run(["git", "-C", REPO, *a], capture_output=True, text=True).stdout


def tex(s):
    """Escape plain text for LaTeX (ledger text comes from JSON)."""
    for a, b in (("\\", r"\textbackslash{}"), ("&", r"\&"), ("%", r"\%"), ("$", r"\$"), ("#", r"\#"), ("_", r"\_"),
                 ("{", r"\{"), ("}", r"\}"), ("~", r"\textasciitilde{}"), ("^", r"\^{}"), ("<=", r"$\le$"),
                 (">=", r"$\ge$"), (">", r"$>$"), ("<", r"$<$"), ("|", r"$|$"), ("–", "--"), ("≤", r"$\le$"),
                 ("−", "-")):
        s = s.replace(a, b)
    return s


def live_status(now):
    git("fetch", "-q", "origin", "wx-live-log")
    subj = git("log", "--format=%s", "origin/wx-live-log")
    starts = sorted({dt.datetime.strptime(m, "%Y%m%dT%H") for m in re.findall(r"manifest_(\d{8}T\d{2})", subj)})
    last_due = now - dt.timedelta(hours=3)
    last_due = last_due.replace(minute=0, second=0, microsecond=0, hour=0 if last_due.hour < 12 else 12)
    due, t = [], FIRST
    while t <= last_due and t < FIRST + dt.timedelta(days=90):
        due.append(t); t += dt.timedelta(hours=12)
    missed = [d for d in due if d not in starts]
    p = os.path.join(REPO, "atlas", "wx", "results", "LIVE_TEST.json")
    if os.path.exists(p):
        d = json.load(open(p))
        score = (f"The live test has been scored once: {d.get('wins', '?')} WIN, {d.get('ties', '?')} TIE and "
                 f"{d.get('losses', '?')} LOSS; it agreed with the 2025 test in {100 * d.get('agree_frac', float('nan')):.0f}\\% "
                 f"of the families it covers.")
    else:
        score = "No score of the live test has been computed; it is scored once, after its last forecast (2 March 2027)."
    return starts, due, missed, score


def v2_status():
    v2 = os.path.join(EARTH, "results_v2", "results.json")
    if not os.path.exists(v2):
        return "Its single 2026 scoring run is pending."
    R = json.load(open(v2))["results"]
    oth = [r for r in R if not r["opponent"].startswith("Atlas-Earth-10M v1")]
    c = Counter(r["verdict"] for r in oth)
    c1 = Counter(r["verdict"] for r in R if r["opponent"] == "Atlas-Earth-10M v1")
    s = (f"Atlas-Earth-10M-H was scored once on 2026: against the other systems {c['WIN']} WIN, {c['TIE']} TIE "
         f"and {c['LOSS']} LOSS of {len(oth)} comparisons; against v1 on the same site-hours {c1['WIN']} WIN, "
         f"{c1['TIE']} TIE and {c1['LOSS']} LOSS (the losses: India temperature, dew point and pressure).")
    p1 = os.path.join(os.path.dirname(v2), "results_v1_2026.json")
    if os.path.exists(p1):
        d = Counter(r["verdict"] for r in json.load(open(p1))["results"])
        s += f" The frozen v1, scored once on the same 2026 data, had {d['WIN']} WIN, {d['TIE']} TIE and {d['LOSS']} LOSS."
    return s


def best(path):
    h = json.load(open(path))
    return min(h, key=lambda r: r["mean"])


def v3_macros():
    M = {}
    a, c = os.path.join(R3, "earth10mA_hist.json"), os.path.join(R3, "earth10mC_hist.json")
    if os.path.exists(a) and os.path.exists(c):
        A, C = best(a), best(c)
        M.update(VThreeValMean=f"{A['mean']:.5f}", VThreeValStep=f"{A['step']:,}", CtrlValMean=f"{C['mean']:.5f}",
                 CtrlValStep=f"{C['step']:,}", VThreeValWx=f"{A['weather']:.4f}", CtrlValWx=f"{C['weather']:.4f}",
                 VThreeValMaxDiff=f"{max(abs(A[k] - C[k]) / C[k] for k in A if k not in ('step', 'mean')) * 100:.1f}")
    v = os.path.join(R3, "val_india", "val_india_v3.json")
    if os.path.exists(v):
        d = json.load(open(v)); I, W = d["India"], d["rest of world (400 random)"]
        for key, src in (("India", I), ("World", W)):
            for var in ("T", "Td"):
                m = src[var]["MAE"]
                for k, nm in (("v1", "One"), ("v2", "Two"), ("control", "Ctrl"), ("v3", "Three")):
                    M[f"Val{key}{var}{nm}"] = f"{m[k]:.3f}"
                b = src[var]["v3 - Control C"]
                M[f"Val{key}{var}Diff"] = f"{b['mean']:+.3f}"; M[f"Val{key}{var}Lo"] = f"{b['lo']:+.3f}"
                M[f"Val{key}{var}Hi"] = f"{b['hi']:+.3f}"
        M["ValIndiaTBiasTwo"] = f"{I['T']['mean error (F-O)']['v2']:+.2f}"
        M["ValIndiaTBiasThree"] = f"{I['T']['mean error (F-O)']['v3']:+.2f}"
        bw = I["T"]["stations: v3 better / worse than Control C"]
        M["ValIndiaStBetter"], M["ValIndiaStWorse"] = str(bw[0]), str(bw[1])
        nw = I["T"]["NWP (paired with v3)"]["AIFS bc"]
        M["ValIndiaAifsBc"], M["ValIndiaAifsBcVthree"] = f"{nw['MAE']:.3f}", f"{nw['v3_MAE_same_hours']:.3f}"
    # seed replicates (PREREG_EARTH_V3 addendum 6)
    reps = sorted(glob.glob(os.path.join(R3, "replicates", "seed*", "val_india_v3.json")))
    if reps:
        parts = []
        for f in reps:
            seed = re.search(r"seed(\d+)", f).group(1)
            b = json.load(open(f))["India"]["T"]["v3 - Control C"]
            parts.append(f"seed {seed}: {b['mean']:+.3f}\\,$^\\circ$C [{b['lo']:+.3f}, {b['hi']:+.3f}]")
        M["ReplicateStatus"] = ("Seed replicates (validation, India day-1 T, v3 $-$ Control C): seed 901: "
                                f"{M.get('ValIndiaTDiff', '?')}\\,$^\\circ$C; " + "; ".join(parts) + ".")
    else:
        M["ReplicateStatus"] = ("Two seed replicates of v3 and Control C (seeds 902 and 903, registered in an addendum "
                                "before they trained) are in training; they will show whether this gain exceeds "
                                "seed-to-seed variation.")
    t = os.path.join(R3, "test", "results.json")
    if os.path.exists(t):
        R = json.load(open(t))["results"]; c = Counter(r["verdict"] for r in R)
        M["VThreeTestStatus"] = (f"v3 was scored once on 1 Dec 2026 -- 28 Feb 2027: {c['WIN']} WIN, {c['TIE']} TIE and "
                                 f"{c['LOSS']} LOSS of {len(R)} weather comparisons.")
    else:
        M["VThreeTestStatus"] = ("Its test, 1 December 2026 -- 28 February 2027 (weather, 8,791 stations), is scored "
                                 "once after the last day; no error of any system in that period has been computed.")
    return M


def ledger():
    L = json.load(open(os.path.join(HERE, "ledger.json")))
    over = {}
    for f in (os.path.join(R3, "test", "PREDICTIONS.json"),
              os.path.join(REPO, "atlas", "wx", "results", "LIVE_TEST_predictions.json")):
        if os.path.exists(f):
            over.update(json.load(open(f)))
    for r in L:
        o = over.get(r["id"])
        if o is not None and r["outcome"] == "pending":
            r["outcome"] = {True: "held", False: "failed", None: "not tested"}[o.get("held")]
            r["note"] = o.get("note", r["note"])
    c = Counter(r["outcome"] for r in L)
    g = [(r["p"], r["outcome"] == "held") for r in L if r["p"] is not None and r["outcome"] in ("held", "failed")]
    brier = sum((p - y) ** 2 for p, y in g) / len(g)
    exp = sum(p for p, _ in g); obs = sum(y for _, y in g)
    rows, study = [], None
    for r in L:
        if r["study"] != study:
            study = r["study"]
            rows.append(f"\\multicolumn{{5}}{{l}}{{\\textbf{{{tex(study)}}} \\hfill \\texttt{{{tex(r['source'])}}}}}\\\\")
        p = "--" if r["p"] is None else f"{r['p']:.2f}"
        out = {"held": "held", "failed": "\\textbf{failed}", "pending": "\\emph{pending}", "not tested": "not tested"}[r["outcome"]]
        rows.append(f"{r['id']} & {tex(r['text'])} & {p} & {out} & {tex(r['note'])}\\\\")
    body = "\n".join(rows)
    T = ("% generated by update_numbers.py from ledger.json; do not edit\n"
         "{\\footnotesize\n\\begin{longtable}{@{}p{0.06\\textwidth}p{0.52\\textwidth}rlp{0.2\\textwidth}@{}}\n"
         "\\toprule\nID & Prediction (as registered, shortened) & $P$ & Outcome & Note\\\\\n\\midrule\n\\endhead\n"
         f"{body}\n\\bottomrule\n\\end{{longtable}}}}\n")
    open(os.path.join(HERE, "ledger.tex"), "w").write(T)
    return dict(LedgerTotal=len(L), LedgerHeld=c["held"], LedgerFailed=c["failed"], LedgerPending=c["pending"],
                LedgerNotTested=c["not tested"], LedgerGraded=len(g), LedgerGradedP=len(g),
                LedgerBrier=f"{brier:.3f}", LedgerExpected=f"{exp:.1f}", LedgerObserved=obs)


def models():
    s = open(os.path.join(REPO, "MODELS_ALL.md")).read()
    tot = re.search(r"\*\*(\d+) models\*\* in (\d+) families", s)
    rows = []
    for line in s.split("## Summary by family")[1].split("\n## ")[0].splitlines():
        m = re.match(r"\| \[([^\]]+)\]\([^)]*\) \| (\d+) \| ([^|]+) \| ([^|]+) \| ([^|]+) \|", line)
        if m:
            fam, n, par, what, st = (x.strip() for x in m.groups())
            rows.append(f"{tex(fam)} & {n} & {tex(par).replace('–', '--')} & {tex(st)}\\\\")
    T = ("% generated by update_numbers.py from MODELS_ALL.md; do not edit\n{\\small\n\\begin{tabular}{@{}p{0.42\\textwidth}rlp{0.33\\textwidth}@{}}\n"
         "\\toprule\nFamily & Models & Parameters & Status\\\\\n\\midrule\n" + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}}\n")
    open(os.path.join(HERE, "models.tex"), "w").write(T)
    return dict(ModelsTotal=tot.group(1) if tot else "?", ModelFamilies=tot.group(2) if tot else "?")


def main():
    now = dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)
    starts, due, missed, score = live_status(now)
    fmt = lambda d: d.strftime("%-d %b %Y, %H UTC")
    M = dict(LiveUpdated=f"{now:%-d %B %Y}", LiveCommitted=len(starts), LiveDue=len(due), LiveMissed=len(missed),
             LiveMissedList="; ".join(fmt(d) for d in missed) or "none", LiveFirst=fmt(starts[0]) if starts else "none",
             LiveLast=fmt(starts[-1]) if starts else "none", LiveScoreStatus=score, VTwoStatus=v2_status())
    M.update(v3_macros()); M.update(ledger()); M.update(models())
    L = [f"% generated by update_numbers.py at {now:%Y-%m-%d %H:%M} UTC from committed records; do not edit"]
    L += [f"\\newcommand{{\\{k}}}{{{v}}}" for k, v in M.items()]
    open(os.path.join(HERE, "live.tex"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()

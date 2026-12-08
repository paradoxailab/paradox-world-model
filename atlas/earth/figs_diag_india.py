"""Figure for the post-hoc India diagnostic (results_v2/diag_india/*.json)."""
import json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "results_v2", "diag_india")
M = json.load(open(os.path.join(D, "diag_india_nwp.json")))["monthly"]
P1 = json.load(open(os.path.join(D, "diag_india.json")))
months = sorted({k.split(" | ")[0] for k in M})
x = np.arange(len(months))
INK, MUTED, GRID = "#1a1a1a", "#5c5c5c", "#e6e6e6"
COL = {"ifs": "#2a78d6", "gfs": "#a3a3a3", "aifs": "#e0672d"}
fig, (a1, a2) = plt.subplots(2, 1, figsize=(10, 7.4), dpi=200, sharex=True, gridspec_kw=dict(height_ratios=[1.25, 1]))
for s in ("ifs", "gfs", "aifs"):
    y = [M[f"{m} | India | {s}"]["T"]["bias_06_12utc"] for m in months]
    a1.plot(x, y, color=COL[s], lw=2.4 if s == "aifs" else 1.6, label=s.upper(), marker="o", ms=3.5)
a1.axhline(0, color="#8a8a8a", lw=1)
cut = months.index("2026-05")
for ax in (a1, a2):
    ax.axvline(cut + 11 / 31, color=INK, lw=1, ls="--"); ax.yaxis.grid(True, color=GRID); ax.set_axisbelow(True)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
tr0, tr1 = months.index("2024-02"), months.index("2025-08")
a1.axvspan(tr0 - .5, tr1 + .5, color="#f2f2f2", zorder=0)
a1.text((tr0 + tr1) / 2, 0.75, "v2 training window", ha="center", fontsize=10, color=MUTED)
a1.text(cut - 0.4, 0.62, "12 May 2026:\nAIFS Single v2\n+ IFS 50r1", fontsize=9.5, color=INK, ha="right")
a1.set_ylabel("Afternoon T bias at Indian\nstations, 06-12 UTC (°C)")
a1.legend(frameon=False, loc="lower left", ncol=3)
a1.set_title("Raw NWP temperature bias at the 112 Indian stations (forecast − observed)", loc="left", fontsize=11.5, color=MUTED)
bym = P1["India 2026 T by month"]
mm = [months.index(f"2026-{int(k):02d}") for k in bym]
d = [v[1] - v[0] for v in bym.values()]
a2.bar(mm, d, color=["#de3e40" if v > 0 else "#0aa827" for v in d], width=0.7)
a2.axhline(0, color="#8a8a8a", lw=1)
a2.text(months.index("2025-10"), 0.25, "Sep-Dec 2025 (validation):\nv2 0.837 vs v1 1.007 °C,\nv2 17% better", ha="center", fontsize=9.5, color=MUTED)
a2.set_ylabel("v2 − v1 day-1 T MAE,\nIndia 2026 (°C)")
a2.set_title("Atlas-Earth-10M-H minus v1 at the same stations (positive = v2 worse)", loc="left", fontsize=11.5, color=MUTED)
a2.set_xticks(x[::3]); a2.set_xticklabels(months[::3], rotation=0, fontsize=9)
fig.suptitle("v2's India regression lines up with a shift in AIFS's bias at Indian stations",
             x=0.02, ha="left", fontsize=14, fontweight="bold", color=INK)
fig.text(0.02, 0.005, "Post-hoc diagnostic; changes no scored result. Source: atlas/earth/results_v2/diag_india/ · ParadoxAI Lab",
         fontsize=8.5, color=MUTED)
fig.tight_layout(rect=(0, 0.02, 1, 0.97)); fig.savefig(os.path.join(D, "india_aifs_shift.png")); print("ok")

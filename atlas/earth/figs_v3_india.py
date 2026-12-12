"""Figure for the exploratory India validation check (read-only; from results_v3/val_india/val_india_v3.json).

    python3 atlas/earth/figs_v3_india.py
"""
import json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(HERE, "results_v3", "val_india")
d = json.load(open(os.path.join(R, "val_india_v3.json")))
INK, MUTED, GRID = "#1a1a1a", "#5c5c5c", "#e6e6e6"
COL = {"v1": "#a3a3a3", "v2": "#de3e40", "Control C": "#d9822b", "v3": "#2a6fdb"}
plt.rcParams.update({"font.size": 12, "axes.edgecolor": "#bdbdbd", "axes.labelcolor": MUTED,
                     "xtick.color": MUTED, "ytick.color": MUTED})
fig, axes = plt.subplots(1, 2, figsize=(12, 4.8), dpi=200)
for ax, (var, unit) in zip(axes, (("T", "°C"), ("Td", "°C"))):
    m = d["India"][var]["MAE"]
    names = ["v1", "v2", "Control C", "v3"]; vals = [m["v1"], m["v2"], m["control"], m["v3"]]
    bars = ax.bar(names, vals, color=[COL[n] for n in names], width=0.6, edgecolor="white", linewidth=2)
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.015, f"{v:.3f}", ha="center", color=INK, fontsize=11)
    ax.set_title(f"India day-1 {'temperature' if var == 'T' else 'dew point'} error (MAE, {unit})", color=INK, loc="left")
    ax.set_ylim(0, max(vals) * 1.18); ax.grid(axis="y", color=GRID); ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
fig.suptitle("Atlas-Earth, 112 Indian stations, validation Sep-Nov 2026 (exploratory; not the test)", color=INK,
             x=0.01, ha="left", fontsize=14)
fig.text(0.01, 0.005, "Same site-hours for all four models. v3 and Control C chose their checkpoint on this period; "
         "v1 and v2 did not. The test (Dec 2026-Feb 2027) is scored once after 28 Feb 2027.", color=MUTED, fontsize=9.5)
fig.tight_layout(rect=(0, 0.04, 1, 0.94))
fig.savefig(os.path.join(R, "india_validation.png"))
print("wrote", os.path.join(R, "india_validation.png"))

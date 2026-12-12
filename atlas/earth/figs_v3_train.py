"""Validation curves of Atlas-Earth-10M-A (v3) and Control C (read-only; from atlas/earth/results_v3/*_hist.json).

Validation is 2026-09-01 -> 2026-11-30. It selects the checkpoint; it is not the test.

    python3 atlas/earth/figs_v3_train.py
"""
import json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(HERE, "results_v3")
OUT = os.path.join(R, "figs"); os.makedirs(OUT, exist_ok=True)
INK, MUTED, GRID = "#1a1a1a", "#5c5c5c", "#e6e6e6"
RUNS = [("earth10mA", "v3 (bias-adaptive guidance)", "#2a6fdb"), ("earth10mC", "Control C (v2 recipe, same data)", "#d9822b")]
plt.rcParams.update({"font.size": 12, "axes.edgecolor": "#bdbdbd", "axes.labelcolor": MUTED,
                     "xtick.color": MUTED, "ytick.color": MUTED})

fig, axes = plt.subplots(1, 2, figsize=(12, 4.8), dpi=200)
for ax, key, title in ((axes[0], "mean", "Mean over the 6 elements"), (axes[1], "weather", "Weather only")):
    for tag, label, col in RUNS:
        h = json.load(open(os.path.join(R, f"{tag}_hist.json")))
        x = [r["step"] / 1000 for r in h]; y = [r[key] for r in h]
        ax.plot(x, y, color=col, linewidth=2, label=label)
        b = min(h, key=lambda r: r["mean"])
        ax.plot([b["step"] / 1000], [b[key]], "o", color=col, markersize=8, markeredgecolor="white", markeredgewidth=2)
    ax.set_title(title, color=INK, loc="left", fontsize=13)
    ax.set_xlabel("training step (thousands)"); ax.set_ylabel("validation error (standardised)")
    ax.grid(axis="y", color=GRID); ax.spines[["top", "right"]].set_visible(False)
axes[0].legend(frameon=False, loc="upper right")
fig.suptitle("Atlas-Earth v3 vs Control C: validation (Sep-Nov 2026), dot = selected checkpoint", color=INK,
             x=0.01, ha="left", fontsize=14)
fig.text(0.01, 0.005, "Validation only. The test (Dec 2026-Feb 2027, weather) is scored once after 2027-02-28.",
         color=MUTED, fontsize=10)
fig.tight_layout(rect=(0, 0.03, 1, 0.95))
fig.savefig(os.path.join(OUT, "v3_vs_C_validation.png"))
print("wrote", os.path.join(OUT, "v3_vs_C_validation.png"))

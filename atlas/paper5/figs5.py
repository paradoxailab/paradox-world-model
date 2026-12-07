"""Figures for the threshold paper (atlas/paper5). Every number is copied from a committed result file:
atlas/THRESHOLD_FUNCTIONS.md §5 (WEATHER-5K data threshold and size x data grid), atlas/wx/results/STAGE1.md,
atlas/earth/results/results.json. Curves drawn here are refits for display only; the registered fits are in the text."""
import json, os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import curve_fit

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "figures")
INK, MUTED, GRID = "#0b0b0b", "#5c5c5c", "#e7e7e7"
plt.rcParams.update({"font.family": "DejaVu Serif", "font.size": 8, "axes.edgecolor": "#c2c2c2"})


def style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(colors=MUTED, length=2); ax.grid(True, color=GRID, lw=0.6); ax.set_axisbelow(True)


# ---- Figure 1: the data threshold at 1M parameters (WEATHER-5K, WB1-T) ------------------------------------------
n = np.array([260912, 521824, 1037976, 2070280, 4140560, 8281120, 16562240], float)
E = np.array([0.3376, 0.3246, 0.3129, 0.3041, 0.2971, 0.2934, 0.2929])
fit_on = n <= 2070280
B = lambda x, c, a, al: c + a * (x / 1e6) ** (-al)
pB, _ = curve_fit(B, n[fit_on], E[fit_on], p0=(0.28, 0.03, 0.3), maxfev=20000)
fig, ax = plt.subplots(figsize=(3.25, 2.2), dpi=300)
xs = np.logspace(np.log10(2e5), np.log10(2.2e7), 200)
ax.plot(xs, B(xs, *pB), color="#2a6fdb", lw=1.2, label="floor + power law (fit: 4 smallest)")
ax.scatter(n[fit_on], E[fit_on], s=14, color=INK, zorder=3, label="measured, in fit")
ax.scatter(n[~fit_on], E[~fit_on], s=18, facecolor="white", edgecolor=INK, lw=1, zorder=3, label="measured, held out")
ax.axvline(4.7e6, color=MUTED, lw=0.8, ls="--"); ax.text(4.9e6, 0.306, r"$n^*(5\%)\approx4.7$M", color=MUTED, fontsize=7)
ax.set_xscale("log"); ax.set_xlabel("training station-days $n$"); ax.set_ylabel("validation error $E$")
style(ax); ax.legend(frameon=False, fontsize=6, loc="lower left")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig_data_threshold.pdf")); plt.close(fig)

# ---- Figure 2: size x data grid (WEATHER-5K) --------------------------------------------------------------------
shares = np.array([1 / 64, 1 / 16, 1 / 4, 1.0])
grid = {"0.1M": [0.3406, 0.3321, 0.3270, 0.3294], "0.3M": [0.3361, 0.3163, 0.3072, 0.3058],
        "1M": [0.3376, 0.3129, 0.2971, 0.2929], "3M": [0.3403, 0.3151, 0.2947, 0.2874], "10M": [0.3414, 0.3168, 0.2949, 0.2824]}
cols = ["#bdbdbd", "#9e9e9e", "#2a6fdb", "#7a4fd1", "#0b0b0b"]
fig, ax = plt.subplots(figsize=(3.25, 2.2), dpi=300)
for (k, v), c in zip(grid.items(), cols):
    ax.plot(shares, v, marker="o", ms=3, lw=1.1, color=c, label=k)
ax.set_xscale("log", base=2); ax.set_xticks(shares); ax.set_xticklabels(["1/64", "1/16", "1/4", "all"])
ax.set_xlabel("share of WEATHER-5K training days"); ax.set_ylabel("validation error $E$")
style(ax); ax.legend(frameon=False, fontsize=6, ncol=5, loc="upper right", columnspacing=0.8, handlelength=1.4)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig_size_data.pdf")); plt.close(fig)

# ---- Figure 3: Atlas-Earth-10M 2025 results by element ------------------------------------------------------------
R = json.load(open(os.path.join(HERE, "..", "earth", "results", "results.json")))["results"]
order = ["weather", "air", "ocean", "sealevel", "sunlight (3-h mean)", "uscrn", "rivers", "slow"]
lab = {"weather": "Weather", "air": "Air quality", "ocean": "Ocean", "sealevel": "Sea level", "sunlight (3-h mean)": "Sunlight",
       "uscrn": "Soil", "rivers": "Rivers", "slow": "Slow indices*"}
cnt = {e: {"WIN": 0, "TIE": 0, "LOSS": 0} for e in order}
for r in R:
    v = r["verdict"].split()[0]
    if v in cnt[r["element"]]:
        cnt[r["element"]][v] += 1
fig, ax = plt.subplots(figsize=(3.25, 2.1), dpi=300)
y = np.arange(len(order))[::-1]
for yy, e in zip(y, order):
    left = 0
    for k, c in (("WIN", "#0aac23"), ("TIE", "#a3a3a3"), ("LOSS", "#dc3c3d")):
        ax.barh(yy, cnt[e][k], left=left, color=c, height=0.62, edgecolor="white", lw=1)
        left += cnt[e][k]
ax.set_yticks(y); ax.set_yticklabels([lab[e] for e in order])
ax.set_xlabel("comparisons (WIN / TIE / LOSS)"); style(ax); ax.grid(axis="y", visible=False)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig_earth.pdf")); plt.close(fig)
print("display refit, form B on 4 shares: c=%.4f a=%.4f alpha=%.3f" % tuple(pB))

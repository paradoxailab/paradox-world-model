"""Figures for the Atlas-Earth-10M-H 2026 test (read-only; from atlas/earth/results_v2/results.json).

    python3 atlas/earth/figs_v2.py
"""
import collections, json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(HERE, "results_v2", "results.json")))["results"]
OUT = os.path.join(HERE, "results_v2", "figs"); os.makedirs(OUT, exist_ok=True)
COL = {"WIN": "#0aa827", "TIE": "#a3a3a3", "LOSS": "#de3e40"}
INK, MUTED, GRID = "#1a1a1a", "#5c5c5c", "#e6e6e6"
NAMES = [("weather", "Weather"), ("air", "Air quality"), ("ocean", "Ocean"), ("sealevel", "Sea level"),
         ("sunlight (3-h mean)", "Sunlight"), ("uscrn", "Soil & surface (USCRN)"), ("rivers", "Rivers")]
plt.rcParams.update({"font.size": 12, "axes.edgecolor": "#bdbdbd", "axes.labelcolor": MUTED,
                     "xtick.color": MUTED, "ytick.color": MUTED})


def by_element(rows, title, sub, fn):
    cnt = {e: collections.Counter(r["verdict"] for r in rows if r["element"] == e) for e, _ in NAMES}
    fig, ax = plt.subplots(figsize=(10, 5.2), dpi=200)
    y = list(range(len(NAMES)))[::-1]
    for yi, (e, _) in zip(y, NAMES):
        left = 0
        for v in ("WIN", "TIE", "LOSS"):
            n = cnt[e][v]
            if n:
                ax.barh(yi, n, left=left, color=COL[v], height=0.58, edgecolor="white", linewidth=2)
                if n >= 3:
                    ax.text(left + n / 2, yi, str(n), ha="center", va="center", fontsize=11, fontweight="bold",
                            color="white" if v != "TIE" else INK)
                left += n
        ax.text(left + 0.8, yi, f"{cnt[e]['WIN']} W · {cnt[e]['TIE']} T · {cnt[e]['LOSS']} L", va="center",
                fontsize=11, color=MUTED)
    ax.set_yticks(y); ax.set_yticklabels([n for _, n in NAMES])
    ax.xaxis.grid(True, color=GRID); ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.set_xlabel("Comparisons against opponents (paired tests, Holm p < 0.01)")
    tot = collections.Counter(r["verdict"] for r in rows)
    fig.suptitle(f"{title}: {tot['WIN']} WIN · {tot['TIE']} TIE · {tot['LOSS']} LOSS ({len(rows)} comparisons)",
                 x=0.02, ha="left", fontsize=15, fontweight="bold", color=INK)
    ax.set_title(sub, loc="left", fontsize=11.5, color=MUTED)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=COL[v], label=v) for v in COL], loc="lower right", ncol=3, frameon=False)
    fig.text(0.02, 0.01, "Source: atlas/earth/results_v2/results.json · ParadoxAI Lab", fontsize=9, color=MUTED)
    fig.tight_layout(rect=(0, 0.03, 1, 0.97)); fig.savefig(os.path.join(OUT, fn)); plt.close(fig)


others = [r for r in R if not r["opponent"].startswith("Atlas-Earth-10M v1")]
by_element(others, "Atlas-Earth-10M-H, 2026 test",
           "9.94M parameters, warm-started from v1, NWP-guided. v1 comparisons shown separately.",
           "earth_2026_by_element.png")

# v2 vs v1: change in MAE on the same site-hours, one bar per family (raw v1 as opponent)
v1 = [r for r in R if r["opponent"] == "Atlas-Earth-10M v1"]
lab = {"sunlight (3-h mean)": "sunlight", "sealevel": "sea level", "uscrn": "USCRN"}
rows = sorted(v1, key=lambda r: (r["mae_atlas"] - r["mae_opp"]) / r["mae_opp"])
fig, ax = plt.subplots(figsize=(10, 11), dpi=200)
for i, r in enumerate(rows[::-1]):
    pct = 100 * (r["mae_atlas"] - r["mae_opp"]) / r["mae_opp"]
    ax.barh(i, pct, color=COL[r["verdict"]], height=0.7)
    ax.text(pct + (0.6 if pct >= 0 else -0.6), i, (f"{pct:+.1f}%" if abs(pct) < 1 else f"{pct:+.0f}%"), va="center", ha="left" if pct >= 0 else "right",
            fontsize=8.5, color=MUTED)
ax.set_yticks(range(len(rows)))
ax.set_yticklabels([f"{lab.get(r['element'], r['element'])}{'' if r['variable'] == 'level' else ' ' + r['variable']} · {r['region']} · {r['band']}"
                    for r in rows[::-1]], fontsize=8.5)
ax.axvline(0, color="#8a8a8a", lw=1); ax.xaxis.grid(True, color=GRID); ax.set_axisbelow(True)
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
ax.tick_params(axis="y", length=0)
ax.set_xlabel("Change in MAE, v2 vs v1, same site-hours (negative = v2 better)")
c = collections.Counter(r["verdict"] for r in v1)
fig.suptitle(f"v2 against v1 on 2026: {c['WIN']} WIN · {c.get('TIE', 0)} TIE · {c['LOSS']} LOSS",
             x=0.02, ha="left", fontsize=15, fontweight="bold", color=INK)
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=COL[v], label=v) for v in COL], loc="lower left", ncol=3, frameon=False)
fig.text(0.02, 0.005, "Source: atlas/earth/results_v2/results.json · ParadoxAI Lab", fontsize=9, color=MUTED)
fig.tight_layout(rect=(0, 0.015, 1, 0.97)); fig.savefig(os.path.join(OUT, "v2_vs_v1_2026.png")); plt.close(fig)
print("figures in", OUT)

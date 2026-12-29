"""Cycle analysis (exploratory). Only cycle numbers and lengths are used, never dates.
Usage: python src/cycle.py  -> results/cycle.md, figures/cycle.png
"""
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats

BLUE, ORANGE, INK, INK2 = "#257de0", "#f47230", "#1f1f1f", "#6b6b6b"
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": "#ececec", "axes.axisbelow": True, "figure.dpi": 150,
                     "axes.titleweight": "bold", "axes.titlelocation": "left", "axes.edgecolor": "#bdbdbd",
                     "xtick.color": INK2, "ytick.color": INK2, "axes.labelcolor": INK2})

cy = pd.read_csv("data/processed/cycles.csv")
valid = cy[~cy.tracking_gap]
c = valid[valid.exam_data_available].copy()
c["n"] = range(1, len(c) + 1)
withx, without = c[c.exams_during_cycle > 0], c[c.exams_during_cycle == 0]
mw = stats.mannwhitneyu(withx.length_days, without.length_days)
rho = stats.spearmanr(c.exams_during_cycle, c.deviation_days.abs())

lines = ["# Cycle analysis (exploratory)", "",
         f"All tracked cycles: median length {valid.length_days.median():.0f} days, "
         f"range {valid.length_days.min()}-{valid.length_days.max()} days (n = {len(valid)}). "
         "Gaps longer than 45 days are missing logs, not real cycles, and are removed.", "",
         f"Cycles that overlap with my exam data: n = {len(c)}.", "",
         "| | cycles with midterms/finals | cycles without |", "|---|---|---|",
         f"| number of cycles | {len(withx)} | {len(without)} |",
         f"| mean length (days) | {withx.length_days.mean():.1f} | {without.length_days.mean():.1f} |", "",
         f"Mann-Whitney p = {mw.pvalue:.2f}. Spearman (number of exams vs. |deviation|): "
         f"ρ = {rho.statistic:.2f}, p = {rho.pvalue:.2f}.", "",
         "**Takeaway:** my cycle is quite regular and I don't see an effect of exam load on cycle length. "
         "With only 12 cycles this is exploratory: \"no effect found\", not \"no effect\"."]
open("results/cycle.md", "w").write("\n".join(lines) + "\n")

fig, ax = plt.subplots(figsize=(8, 3.8))
med = valid.length_days.median()
ax.axhline(med, color=INK2, lw=1, ls="--")
ax.text(len(c) + 0.6, med, f"median\n{med:.0f} d", va="center", ha="left", color=INK2, fontsize=9)
cols = [ORANGE if x > 0 else BLUE for x in c.exams_during_cycle]
ax.bar(c.n, c.length_days, color=cols, width=0.6)
for _, r in c[c.exams_during_cycle > 0].iterrows():
    ax.text(r.n, r.length_days + 0.6, f"{int(r.exams_during_cycle)} exams", ha="center", fontsize=8, color=INK)
ax.set_ylim(0, 42); ax.set_xlim(0.4, len(c) + 1.6); ax.set_xticks(c.n, [str(i) for i in c.n])
ax.set_xlabel("Cycle (in order, no dates)"); ax.set_ylabel("Length (days)")
ax.set_title("Cycle length: orange = cycles with midterms/finals")
ax.grid(axis="x", visible=False)
fig.tight_layout(); fig.savefig("figures/cycle.png"); plt.close()
print("\n".join(lines))

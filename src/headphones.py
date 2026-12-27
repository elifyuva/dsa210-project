"""Headphone deep dive: do I listen longer, more often, or louder before exams?
Usage: python src/headphones.py  -> results/headphones.md, figures/headphones_breakdown.png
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

d = pd.read_csv("data/processed/daily.csv", parse_dates=["date"]).set_index("date")
s = d[d.term != "Break"]
w = s.exam_window == 1
use = s.headphone_min > 0

share_w, share_o = use[w].mean() * 100, use[~w].mean() * 100
p_share = stats.chi2_contingency(pd.crosstab(w, use))[1]
mw, mo = s[w & use].headphone_min, s[~w & use].headphone_min
p_min = stats.mannwhitneyu(mw, mo).pvalue
dbw, dbo = s[w].headphone_db.dropna(), s[~w].headphone_db.dropna()
p_db = stats.mannwhitneyu(dbw, dbo).pvalue
long_w, long_o = (s[w].headphone_min > 120).mean() * 100, (s[~w].headphone_min > 120).mean() * 100

lines = ["# Headphone deep dive", "",
         "Exam window = exam (midterm/final) today or in the next 3 days. Semester days only.", "",
         "| | Exam window | Other days | Test | p |", "|---|---|---|---|---|",
         f"| Days with any headphone use | {share_w:.0f}% | {share_o:.0f}% | chi-square | {p_share:.2g} |",
         f"| Minutes on days I used them | {mw.mean():.0f} | {mo.mean():.0f} | Mann-Whitney | {p_min:.2g} |",
         f"| Days with more than 2 hours | {long_w:.0f}% | {long_o:.0f}% | | |",
         f"| Average level (dB) | {dbw.mean():.1f} | {dbo.mean():.1f} | Mann-Whitney | {p_db:.2g} |", "",
         "**Takeaway:** before exams I don't listen louder. I put my headphones on more often and keep them on longer. "
         "Before exams I usually listen to music while studying or watch TikTok in my breaks, "
         "so this probably includes both focusing and escaping. The data can't tell these two apart."]
open("results/headphones.md", "w").write("\n".join(lines) + "\n")

fig, axes = plt.subplots(1, 3, figsize=(11, 3.6))
labels = ["Other days", "Exam window"]
for ax, vals, title, fmt in [
        (axes[0], [share_o, share_w], "Days with headphones (%)", "{:.0f}%"),
        (axes[1], [mo.mean(), mw.mean()], "Minutes on days used", "{:.0f}"),
        (axes[2], [dbo.mean(), dbw.mean()], "Average level (dB)", "{:.1f}")]:
    ax.bar(labels, vals, color=[BLUE, ORANGE], width=0.55)
    for i, v in enumerate(vals):
        ax.text(i, v, fmt.format(v), ha="center", va="bottom", color=INK, fontweight="bold")
    ax.set_title(title, fontsize=11); ax.grid(axis="x", visible=False)
axes[2].set_ylim(0, 80)
fig.suptitle("Longer and more often, not louder", x=0.01, ha="left", fontweight="bold")
fig.tight_layout(); fig.savefig("figures/headphones_breakdown.png"); plt.close()
print("\n".join(lines))

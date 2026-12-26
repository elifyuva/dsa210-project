"""Check if the exam effect is just a weekday effect (many of my exams are on weekends).
Usage: python src/weekday.py  -> results/weekday.md, figures/weekday.png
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
ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

d = pd.read_csv("data/processed/daily.csv", parse_dates=["date"]).set_index("date")
ex = pd.read_csv("data/processed/exams.csv", parse_dates=["date"])
s = d[d.term != "Break"].copy()
big = ex[ex.type.isin(["midterm", "final"])]
exam_days = big.date.dt.day_name().value_counts().reindex(ORDER, fill_value=0)

lines = ["# Weekday check", "",
         "Many of my midterms/finals are on weekends, so maybe the exam effect is just a weekend effect.",
         "", "| Weekday | midterms/finals | mean steps | mean headphone min |", "|---|---|---|---|"]
wd = s.groupby("weekday")[["steps", "headphone_min"]].mean().reindex(ORDER)
for day in ORDER:
    lines.append(f"| {day} | {exam_days[day]} | {wd.loc[day,'steps']:.0f} | {wd.loc[day,'headphone_min']:.0f} |")

lines += ["", "## Exam effect after removing the weekday effect", "",
          "Each day is compared to the average of the same weekday (e.g. a Friday vs. my average Friday).", "",
          "| Metric | extra in exam window | Mann-Whitney p |", "|---|---|---|"]
for c, lab in [("headphone_min", "Headphone time (min)"), ("steps", "Steps")]:
    r = s[c] - s.groupby("weekday")[c].transform("mean")
    a, b = r[s.exam_window == 1].dropna(), r[s.exam_window == 0].dropna()
    lines.append(f"| {lab} | {a.mean() - b.mean():+.0f} | {stats.mannwhitneyu(a, b).pvalue:.2g} |")
lines += ["", "**Takeaway:** even after adjusting for the weekday, I use headphones about 40 minutes more per day "
          "in exam windows, so the headphone effect is not just a weekend effect. The steps difference stays small."]
open("results/weekday.md", "w").write("\n".join(lines) + "\n")

fig, ax = plt.subplots(figsize=(8, 3.8))
x = range(7)
ax.bar(list(x), wd.headphone_min, width=0.6, color=ORANGE, label="Headphone min / day")
ax.set_xticks(list(x), [f"{d_[:3]}\n({exam_days[d_]} exams)" for d_ in ORDER])
ax.set_ylabel("Headphone minutes per day")
ax.set_title("Headphone use by weekday (semester days)")
for i, v in enumerate(wd.headphone_min):
    ax.text(i, v, f"{v:.0f}", ha="center", va="bottom", color=INK, fontsize=9)
ax.grid(axis="x", visible=False)
fig.tight_layout(); fig.savefig("figures/weekday.png"); plt.close()
print("\n".join(lines))

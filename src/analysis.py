"""EDA + hypothesis tests. Usage: python src/analysis.py
Reads data/processed/*.csv, writes figures/*.png and results/results.md
"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats

BLUE, ORANGE, GRAY, INK, INK2 = "#257de0", "#f47230", "#c9c9c9", "#1f1f1f", "#6b6b6b"
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#bdbdbd", "axes.labelcolor": INK2, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.grid": True, "grid.color": "#ececec",
                     "grid.linewidth": 0.8, "axes.axisbelow": True, "figure.dpi": 150,
                     "axes.titleweight": "bold", "axes.titlesize": 13, "axes.titlelocation": "left"})
os.makedirs("figures", exist_ok=True); os.makedirs("results", exist_ok=True)

d = pd.read_csv("data/processed/daily.csv", parse_dates=["date"]).set_index("date")
ex = pd.read_csv("data/processed/exams.csv", parse_dates=["date"])
cy = pd.read_csv("data/processed/cycles.csv")
sem = d[d.term != "Break"]
out = []

def compare(a, b, label, unit=""):
    a, b = a.dropna(), b.dropna()
    t = stats.ttest_ind(a, b, equal_var=False)
    u = stats.mannwhitneyu(a, b, alternative="two-sided")
    out.append(f"| {label} | {a.mean():.1f}{unit} (n={len(a)}) | {b.mean():.1f}{unit} (n={len(b)}) "
               f"| {t.pvalue:.4f} | {u.pvalue:.4f} |")
    return u.pvalue

HDR = "| Metric | Group A | Group B | Welch t-test p | Mann–Whitney p |\n|---|---|---|---|---|"

# ---------- H1 / H4: exam window vs other semester days ----------
out += ["## H1 & H4 – Exam window (exam today or within 3 days) vs. other semester days", "", HDR]
for c, lab, u in [("steps", "Daily steps", ""), ("flights", "Flights climbed", ""),
                  ("distance_km", "Walking distance", " km"), ("headphone_min", "Headphone time", " min")]:
    compare(sem[sem.exam_window == 1][c], sem[sem.exam_window == 0][c], lab, u)

# ---------- H2: 3 days before vs 3 days after an exam ----------
before = sem[(sem.days_to_exam >= 1) & (sem.days_to_exam <= 3)]
after = sem[(sem.days_since_exam >= 1) & (sem.days_since_exam <= 3) & (sem.days_to_exam > 3)]
out += ["", "## H2 – 3 days before an exam vs. 3 days after (no other exam coming)", "", HDR]
for c, lab, u in [("steps", "Daily steps", ""), ("headphone_min", "Headphone time", " min")]:
    compare(before[c], after[c], lab, u)

# ---------- H3: periods ----------
out += ["", "## H3 – Differences between terms and breaks (Kruskal–Wallis)", "",
        "| Metric | " + " | ".join(sorted(d.term.unique())) + " | p |", "|---|" + "---|" * (d.term.nunique() + 1)]
for c in ["steps", "headphone_min"]:
    groups = [g[c].dropna() for _, g in d.groupby("term")]
    p = stats.kruskal(*groups).pvalue
    out.append(f"| {c} | " + " | ".join(f"{g.mean():.0f}" for g in groups) + f" | {p:.2g} |")

# ---------- H5: heart (only days the watch was worn) ----------
w = sem[sem.watch_worn == 1]
out += ["", "## H5 – Heart metrics on days the Apple Watch was worn", "", HDR]
compare(w[w.exam_window == 1].resting_hr, w[w.exam_window == 0].resting_hr, "Resting heart rate", " bpm")
compare(w[w.exam_window == 1].hrv_sdnn, w[w.exam_window == 0].hrv_sdnn, "HRV (SDNN)", " ms")

# ---------- H6: cycle ----------
c6 = cy[(~cy.tracking_gap) & cy.exam_data_available]
rho = stats.spearmanr(c6.exams_during_cycle, c6.deviation_days.abs())
out += ["", "## H6 – Exams during a cycle vs. |deviation| from my median cycle length", "",
        f"Spearman ρ = {rho.statistic:.2f}, p = {rho.pvalue:.3f}, n = {len(c6)} cycles. "
        f"Median cycle length {cy.loc[~cy.tracking_gap,'length_days'].median():.0f} days "
        f"(SD {cy.loc[~cy.tracking_gap,'length_days'].std():.1f})."]
open("results/results.md", "w").write("# Hypothesis test results\n\n" + "\n".join(out) + "\n")

# ================= FIGURES =================
# 1. headphone time: exam window vs other (strip + mean)
fig, ax = plt.subplots(figsize=(7, 4.2))
for i, (flag, col, lab) in enumerate([(0, BLUE, "Other semester days"), (1, ORANGE, "Exam window")]):
    v = sem[sem.exam_window == flag].headphone_min.dropna()
    x = np.random.default_rng(1).normal(i, 0.08, len(v))
    ax.scatter(x, v, s=14, color=col, alpha=0.45, edgecolor="none")
    ax.plot([i - 0.25, i + 0.25], [v.mean()] * 2, color=INK, lw=2.5)
    ax.text(i + 0.3, v.mean(), f"{v.mean():.0f} min", va="center", color=INK, fontweight="bold")
ax.set_xticks([0, 1], ["Other semester days", "Exam window\n(exam within 3 days)"])
ax.set_xlim(-0.6, 1.8); ax.set_ylabel("Headphone listening per day (min)")
ax.set_title("I almost double my headphone time when an exam is close")
fig.tight_layout(); fig.savefig("figures/headphones_exam_window.png"); plt.close()

# 2. event study: mean metric by days relative to nearest exam
rel = []
for day in sem.index:
    dt_, ds = sem.at[day, "days_to_exam"], sem.at[day, "days_since_exam"]
    r = -dt_ if (pd.notna(dt_) and (pd.isna(ds) or dt_ <= ds)) else ds
    rel.append(r)
sem2 = sem.assign(rel=rel)
sem2 = sem2[(sem2.rel >= -7) & (sem2.rel <= 7) & (sem2.finals_approx == 0)]
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
for ax, c, lab, col in [(axes[0], "headphone_min", "Headphone time (min)", ORANGE), (axes[1], "steps", "Steps", BLUE)]:
    g = sem2.groupby("rel")[c].agg(["mean", "sem"])
    ax.fill_between(g.index, g["mean"] - g["sem"], g["mean"] + g["sem"], color=col, alpha=0.15, lw=0)
    ax.plot(g.index, g["mean"], color=col, lw=2, marker="o", ms=5)
    ax.axvline(0, color=INK2, lw=1, ls="--"); ax.text(0.2, ax.get_ylim()[1], "exam day", color=INK2, va="top")
    ax.set_xlabel("Days relative to exam (negative = before)"); ax.set_title(lab)
fig.suptitle("What happens around an exam (mean ± standard error)", x=0.01, ha="left", fontweight="bold")
fig.tight_layout(); fig.savefig("figures/around_exam.png"); plt.close()

# 3. timeline: weekly steps & headphones with exams marked
wk = d[["steps", "headphone_min"]].resample("W").mean()
fig, axes = plt.subplots(2, 1, figsize=(12, 5.5), sharex=True)
for ax, c, lab, col in [(axes[0], "steps", "Steps / day (weekly mean)", BLUE), (axes[1], "headphone_min", "Headphone min / day (weekly mean)", ORANGE)]:
    for name, g in d[d.term != "Break"].groupby("term"):
        ax.axvspan(g.index.min(), g.index.max(), color="#f3f3f3", lw=0)
    ax.plot(wk.index, wk[c], color=col, lw=2)
    big = ex[ex.type.isin(["midterm", "final"])]
    ax.scatter(big.date, [ax.get_ylim()[0]] * len(big), marker="|", s=120, color=INK, zorder=3)
    ax.set_ylabel(lab, fontsize=9)
axes[0].set_title("16 months of my life: grey = semesters, ticks = midterms/finals")
fig.tight_layout(); fig.savefig("figures/timeline.png"); plt.close()

# 4. term comparison
order = ["Fall 2025", "Spring 2026", "Fall 2026", "Break"]
m = d.groupby("term")[["steps", "headphone_min"]].mean().reindex(order)
fig, axes = plt.subplots(1, 2, figsize=(10, 3.8))
for ax, c, lab, col in [(axes[0], "steps", "Mean steps / day", BLUE), (axes[1], "headphone_min", "Mean headphone min / day", ORANGE)]:
    ax.bar(m.index, m[c], color=col, width=0.6)
    for i, v in enumerate(m[c]): ax.text(i, v, f"{v:.0f}", ha="center", va="bottom", color=INK)
    ax.set_title(lab); ax.grid(axis="x", visible=False)
fig.tight_layout(); fig.savefig("figures/terms.png"); plt.close()

# 5. cycle
fig, ax = plt.subplots(figsize=(6.5, 4))
ax.scatter(c6.exams_during_cycle, c6.deviation_days, s=60, color=BLUE, edgecolor="white", lw=1.5)
ax.axhline(0, color=INK2, lw=1)
ax.set_xlabel("Midterms/finals during the cycle"); ax.set_ylabel("Days longer (+) / shorter (−)\nthan my median cycle")
ax.set_title(f"Exams vs. cycle length (Spearman ρ = {rho.statistic:.2f}, p = {rho.pvalue:.2f})")
fig.tight_layout(); fig.savefig("figures/cycle.png"); plt.close()
print(open("results/results.md").read())

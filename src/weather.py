"""Add Open-Meteo daily weather (Sabancı Tuzla campus) and check if weather explains the exam effect.
Usage: python src/weather.py  -> results/weather.md, figures/weather.png
Weather source: Open-Meteo Historical Weather API (archive-api.open-meteo.com), lat 40.89, lon 29.38.
"""
import numpy as np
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

w = pd.read_csv("data/external/weather_open_meteo.csv", skiprows=3, parse_dates=["time"])
w.columns = ["date", "temp_c", "rain_mm", "daylight_s"]
w["daylight_h"] = w.daylight_s / 3600
w["rainy"] = (w.rain_mm >= 1).astype(int)
d = pd.read_csv("data/processed/daily.csv", parse_dates=["date"])
d = d.merge(w[["date", "temp_c", "rain_mm", "daylight_h", "rainy"]], on="date", how="left")
s = d[d.term != "Break"].dropna(subset=["temp_c"]).copy()

def ols(y, X):
    """Plain OLS with classic standard errors (statsmodels is not available in my setup)."""
    X = np.column_stack([np.ones(len(X)), X]); b, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ b; dof = len(y) - X.shape[1]
    se = np.sqrt(np.diag(resid @ resid / dof * np.linalg.inv(X.T @ X)))
    p = 2 * stats.t.sf(np.abs(b / se), dof)
    return b, p

wd = pd.get_dummies(s.weekday, drop_first=True).astype(float)
tm = pd.get_dummies(s.term, drop_first=True).astype(float)
lines = ["# Does weather explain the exam effect?", "",
         "Exam periods are mostly in winter, so maybe cold or rainy days are the real reason.",
         "Weather: Open-Meteo daily data for the Sabancı campus area (mean temperature, rain, daylight).", "",
         "## Simple correlations (semester days, Spearman)", "",
         "| | temperature | rain | daylight |", "|---|---|---|---|"]
for c, lab in [("headphone_min", "Headphone min"), ("steps", "Steps")]:
    r = [stats.spearmanr(s[c], s[v]) for v in ["temp_c", "rain_mm", "daylight_h"]]
    lines.append(f"| {lab} | " + " | ".join(f"ρ={x.statistic:.2f} (p={x.pvalue:.2g})" for x in r) + " |")

lines += ["", "## Exam effect with and without weather (linear regression, also controls for weekday and term)", "",
          "| Outcome | exam window effect, no weather | p | exam window effect, with weather | p |", "|---|---|---|---|---|"]
for c, lab, u in [("headphone_min", "Headphone min/day", " min"), ("steps", "Steps/day", "")]:
    base = pd.concat([s[["exam_window"]], wd, tm], axis=1).values
    full = pd.concat([s[["exam_window", "temp_c", "rain_mm", "daylight_h"]], wd, tm], axis=1).values
    b0, p0 = ols(s[c].values, base); b1, p1 = ols(s[c].values, full)
    lines.append(f"| {lab} | {b0[1]:+.0f}{u} | {p0[1]:.2g} | {b1[1]:+.0f}{u} | {p1[1]:.2g} |")
lines += ["", "**Takeaway:** weather is not the explanation. My headphone time has almost no relation to "
          "temperature, rain or daylight, and the exam effect stays the same (about +44 min/day) after adding weather. "
          "Weather does matter for steps: I walk more on warmer days and less on rainy days, and once weekday, term "
          "and weather are controlled, the small steps difference in exam windows is no longer significant."]
open("results/weather.md", "w").write("\n".join(lines) + "\n")

# figure: headphone minutes vs temperature, exam window highlighted
fig, ax = plt.subplots(figsize=(7, 4.2))
for flag, col, lab in [(0, BLUE, "Other semester days"), (1, ORANGE, "Exam window")]:
    g = s[s.exam_window == flag]
    ax.scatter(g.temp_c, g.headphone_min, s=16, color=col, alpha=0.55, edgecolor="white", lw=0.5, label=lab)
ax.set_xlabel("Mean temperature (°C)"); ax.set_ylabel("Headphone minutes per day")
ax.set_title("Headphone time vs. temperature: no clear link")
ax.legend(frameon=False)
fig.tight_layout(); fig.savefig("figures/weather.png"); plt.close()
print("\n".join(lines))

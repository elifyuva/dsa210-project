"""Combine daily health metrics with my exam calendar into an analysis-ready table.

Usage: python src/build_dataset.py <private_dir> <out_dir>
Reads  private_dir/daily_health.csv, private_dir/exams_raw.csv, private_dir/cycle_starts.csv
Writes out_dir/exams.csv, out_dir/daily.csv, out_dir/cycles.csv (anonymized)
"""
import sys
import numpy as np
import pandas as pd

priv, out = sys.argv[1], sys.argv[2]

# ---- exams ---------------------------------------------------------------
ex = pd.read_csv(f"{priv}/exams_raw.csv", parse_dates=["date"])
ex = ex[ex["type"] != "deadline"][["date", "course", "type"]]
ex["course"] = ex["course"].replace({"312": "IE312", "CS": "CS201", "ENS": "ENS", "HUM": "HUM201"})
# IE305: quiz every Friday 14:30 since the start of Fall 2026 (not all entered in my calendar)
fridays = pd.date_range("2026-10-02", "2026-12-25", freq="W-FRI")
ex = pd.concat([ex, pd.DataFrame({"date": fridays, "course": "IE305", "type": "quiz"})])
ex = ex.drop_duplicates().sort_values("date").reset_index(drop=True)
ex.to_csv(f"{out}/exams.csv", index=False, date_format="%Y-%m-%d")

# ---- terms (start of classes from the academic calendar; end = last exam of term) ----
TERMS = [("Fall 2025", "2025-09-29", "2026-01-15"),
         ("Spring 2026", "2026-02-16", "2026-06-07"),
         ("Fall 2026", "2026-09-28", "2027-01-16")]

d = pd.read_csv(f"{priv}/daily_health.csv", parse_dates=["date"]).set_index("date")
d["term"] = "Break"
for name, s, e in TERMS:
    d.loc[s:e, "term"] = name
d["weekday"] = d.index.day_name()

big = ex[ex["type"].isin(["midterm", "final"])]["date"].sort_values().values
allx = ex["date"].sort_values().values
def days_to_next(dates, day):
    nxt = dates[dates >= np.datetime64(day)]
    return (nxt[0] - np.datetime64(day)).astype("timedelta64[D]").astype(int) if len(nxt) else np.nan
def days_since_last(dates, day):
    prv = dates[dates <= np.datetime64(day)]
    return (np.datetime64(day) - prv[-1]).astype("timedelta64[D]").astype(int) if len(prv) else np.nan

d["days_to_exam"] = [days_to_next(big, x) for x in d.index]
d["days_since_exam"] = [days_since_last(big, x) for x in d.index]
d["exam_day"] = d.index.isin(pd.to_datetime(big)).astype(int)
# exam window: an exam (midterm/final) today or in the next 3 days
d["exam_window"] = (d["days_to_exam"] <= 3).astype(int)
# Fall 2025 finals are not in my calendar; I only know they were between 2 and 15 Jan 2026,
# so the whole final period is treated as an exam window (flagged as approximate).
FALL25_FINALS = ("2026-01-02", "2026-01-15")
d["finals_approx"] = 0
d.loc[FALL25_FINALS[0]:FALL25_FINALS[1], ["exam_window", "finals_approx"]] = 1
# workload: number of assessments (incl. quizzes) in the next 7 days
counts = ex.groupby("date").size().reindex(d.index, fill_value=0)
d["assessments_next7"] = counts[::-1].rolling(7, min_periods=1).sum()[::-1].astype(int)
d.to_csv(f"{out}/daily.csv", float_format="%.2f")

# ---- cycles: anonymized (no dates), with exam load in the 28 days before each start ----
cs = pd.read_csv(f"{priv}/cycle_starts.csv", parse_dates=["cycle_start"])["cycle_start"].sort_values()
rows = []
for i in range(1, len(cs)):
    start, prev = cs.iloc[i], cs.iloc[i - 1]
    load = ex[(ex["date"] > prev) & (ex["date"] <= start) & ex["type"].isin(["midterm", "final"])].shape[0]
    rows.append({"cycle": i, "length_days": (start - prev).days, "exams_during_cycle": load,
                 "exam_data_available": bool(prev >= pd.Timestamp("2025-10-01"))})
cy = pd.DataFrame(rows)
# gaps longer than 45 days mean I simply did not log a period -> not a real cycle
cy["tracking_gap"] = cy["length_days"] > 45
cy["deviation_days"] = cy["length_days"] - cy.loc[~cy["tracking_gap"], "length_days"].median()
cy.to_csv(f"{out}/cycles.csv", index=False)
print(ex.groupby(["course", "type"]).size().to_string())
print(d["term"].value_counts().to_string())
print(cy.describe().round(1).to_string())

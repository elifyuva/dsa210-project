"""Parse an Apple Health export.xml into a daily table.

Usage: python src/parse_health.py <export.xml> <out_dir>
Outputs (in out_dir):
  daily_health.csv  - one row per day
  cycle_starts.csv  - first day of each menstrual period (kept private, not committed)
"""
import sys, collections, datetime as dt
import xml.etree.ElementTree as ET
import pandas as pd

xml_path, out_dir = sys.argv[1], sys.argv[2]

SUM_IPHONE = {  # summed per day, iPhone source only (phone is carried every day)
    "HKQuantityTypeIdentifierStepCount": "steps",
    "HKQuantityTypeIdentifierDistanceWalkingRunning": "distance_km",
    "HKQuantityTypeIdentifierFlightsClimbed": "flights",
}
MEAN_WATCH = {  # averaged per day, Apple Watch (worn irregularly)
    "HKQuantityTypeIdentifierRestingHeartRate": "resting_hr",
    "HKQuantityTypeIdentifierHeartRateVariabilitySDNN": "hrv_sdnn",
}
HEADPHONE = "HKQuantityTypeIdentifierHeadphoneAudioExposure"
MENSTRUAL = "HKCategoryTypeIdentifierMenstrualFlow"

def parse_ts(s):
    return dt.datetime.strptime(s, "%Y-%m-%d %H:%M:%S %z")

sums = collections.defaultdict(float)
means = collections.defaultdict(list)
hp_min = collections.defaultdict(float)
hp_db = collections.defaultdict(float)   # duration-weighted dB
watch_hr_days = set()
flow_days = set()

for _, el in ET.iterparse(xml_path):
    if el.tag != "Record":
        continue
    t, src = el.get("type"), el.get("sourceName") or ""
    day = el.get("startDate")[:10]
    is_watch = "Watch" in src
    if t in SUM_IPHONE and not is_watch:
        sums[(day, SUM_IPHONE[t])] += float(el.get("value"))
    elif t in MEAN_WATCH:
        means[(day, MEAN_WATCH[t])].append(float(el.get("value")))
    elif t == HEADPHONE:
        mins = (parse_ts(el.get("endDate")) - parse_ts(el.get("startDate"))).total_seconds() / 60
        hp_min[day] += mins
        hp_db[day] += mins * float(el.get("value"))
    elif t == "HKQuantityTypeIdentifierHeartRate" and is_watch:
        watch_hr_days.add(day)
    elif t == MENSTRUAL and el.get("value") != "HKCategoryValueMenstrualFlowNone":
        flow_days.add(day)
    el.clear()

rows = collections.defaultdict(dict)
for (d, k), v in sums.items():
    rows[d][k] = v
for (d, k), v in means.items():
    rows[d][k] = sum(v) / len(v)
for d, m in hp_min.items():
    rows[d]["headphone_min"] = m
    rows[d]["headphone_db"] = hp_db[d] / m if m else None
for d in watch_hr_days:
    rows[d]["watch_worn"] = 1

df = pd.DataFrame.from_dict(rows, orient="index").sort_index()
df.index = pd.to_datetime(df.index)
df.index.name = "date"
full = pd.date_range(df.index.min(), df.index.max(), freq="D")
df = df.reindex(full)
df.index.name = "date"
df["watch_worn"] = df["watch_worn"].fillna(0).astype(int)
for c in ["steps", "flights", "headphone_min"]:
    df[c] = df[c].fillna(0)
df.to_csv(f"{out_dir}/daily_health.csv", float_format="%.2f")

# cycle starts: a flow day with no flow on the previous 5 days
fd = sorted(pd.to_datetime(list(flow_days)))
starts = [d for i, d in enumerate(fd) if i == 0 or (d - fd[i - 1]).days > 5]
pd.DataFrame({"cycle_start": starts}).to_csv(f"{out_dir}/cycle_starts.csv", index=False)
print(df.describe().T.round(1))
print("cycle starts:", len(starts))

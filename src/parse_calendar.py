"""Extract exams/quizzes/deadlines from an Apple Calendar .ics export.

Usage: python src/parse_calendar.py <calendar.ics> <out_csv>
Only academic events are kept; personal events and locations are dropped.
"""
import re, sys
import pandas as pd

ics, out = sys.argv[1], sys.argv[2]
text = open(ics, encoding="utf-8").read().replace("\r\n", "\n").replace("\n ", "")
events = []
for block in text.split("BEGIN:VEVENT")[1:]:
    summ = re.search(r"^SUMMARY:(.*)$", block, re.M)
    start = re.search(r"^DTSTART[^:]*:(\d{8})", block, re.M)
    if summ and start:
        events.append((pd.to_datetime(start.group(1)), summ.group(1).strip()))

def kind(title):
    t = title.replace("İ", "I").lower()
    if "final" in t: return "final"
    if "midterm" in t or "exam" in t: return "midterm"
    if "quiz" in t: return "quiz"
    if "deadline" in t: return "deadline"
    return None

rows = []
for d, title in events:
    k = kind(title)
    if k:
        course = re.match(r"([A-Za-zİı]+\s?\d{3})", title)
        rows.append({"date": d.date(), "type": k,
                     "course": course.group(1).upper().replace(" ", "") if course else title.split()[0].upper(),
                     "title": title})
df = pd.DataFrame(rows).sort_values("date").drop_duplicates(["date", "title"])
df.to_csv(out, index=False)
print(df.to_string(index=False))

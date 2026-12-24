# Data

All data in this project is my own personal data.

| Source | What it contains | Period |
|---|---|---|
| Apple Health export (iPhone) | Daily steps, walking distance, flights climbed, headphone listening time and level | Sep 2025 – Dec 2026 |
| Apple Health export (Apple Watch) | Resting heart rate, heart rate variability (worn regularly only Sep 2025 – Jan 2026) | Sep 2025 – Nov 2026 |
| Apple Health cycle tracking | Menstrual cycle start dates | Mar 2024 – Dec 2026 |
| Apple Calendar export | My exam, quiz and deadline dates | Oct 2025 – Jan 2027 |
| Sabancı University academic calendar (public) | Semester, holiday and final-exam periods | 2025 – 2027 |

## Privacy

Raw exports (`export.xml`, `.ics`) never leave my computer and are excluded by `.gitignore`.
Only processed, anonymized tables are committed to `data/processed/`:

- Daily metrics are aggregated per day; no timestamps, locations or device details.
- Calendar events are reduced to date, course code and type (quiz / midterm / final / deadline).
- Menstrual cycle data is shared only as cycle numbers and length deviations, never as calendar dates.

## Reproducing

```bash
python src/parse_health.py path/to/export.xml data/private
python src/parse_calendar.py path/to/calendar.ics data/private/exams_raw.csv
```

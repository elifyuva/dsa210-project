# Do Exams Show Up in My Body?
### A personal data study of how exam periods change my movement, listening habits, heart and cycle

**DSA 210 – Introduction to Data Science · Term Project · Elif Yuva**

---

## Motivation

As an Industrial Engineering student who also works and leads student teams, exam weeks feel like a completely different mode of life. But do they actually change how I live, or does it only feel that way?

Instead of asking myself, I ask my phone and my watch. Apple Health has silently recorded my daily movement, headphone use, heart and cycle for over a year, and my calendar knows exactly when every exam and quiz was. This project brings the two together.

## Data

| Source | Used for |
|---|---|
| iPhone (Apple Health) – every day, Sep 2025 – Dec 2026 | Steps, walking distance, flights climbed, headphone listening time and volume |
| Apple Watch (Apple Health) – regularly worn Sep 2025 – Jan 2026 | Resting heart rate, heart rate variability (HRV) |
| Cycle tracking (Apple Health) | Menstrual cycle length |
| My Apple Calendar | Dates of every exam, quiz and deadline |
| Sabancı University academic calendar | Semester, holiday and final periods |

All raw data stays on my computer; only anonymized daily tables are shared. See [`data/README.md`](data/README.md).

## Research Questions & Hypotheses

1. **Movement:** Do I move less during exam weeks?
   *H1: Mean daily steps in exam weeks are lower than in non-exam weeks.*
2. **Before vs. after:** Is my behaviour different in the days before an exam compared to the days after?
   *H2: Activity in the 3 days before an exam differs from the 3 days after.*
3. **Rhythm of the year:** Are semester, holiday and summer periods different?
   *H3: Mean daily activity differs between semester, exam, holiday and summer periods.*
4. **Escape into headphones:** Do I listen to more (or louder) audio when exams are close?
   *H4: Daily headphone listening time is higher in exam weeks.*
5. **Stress physiology (Fall 2025, Apple Watch):** Does my body show stress before exams?
   *H5: Resting heart rate is higher and HRV is lower in the days before an exam.*
6. **Cycle:** Does a dense exam period shift my cycle?
   *H6: Cycles following weeks with more exams deviate more from my typical cycle length (exploratory).*

## Methods

- Parsing the Apple Health XML export and calendar `.ics` file into daily tables (`src/`)
- Exploratory data analysis: time series, weekly heatmaps, distributions
- Hypothesis testing: two-sample t-tests / Mann–Whitney U, ANOVA / Kruskal–Wallis, correlation
- Honest limitations: one person, observational data, irregular Apple Watch use

## Project Structure

```
├── data/
│   ├── README.md        # data sources & privacy
│   └── processed/       # anonymized daily tables
├── src/                 # parsing scripts
├── notebooks/           # EDA & hypothesis tests
└── figures/             # charts used in this README
```

## Results

*Coming soon: EDA and hypothesis test results will be added here.*

## Limitations

- **n = 1:** findings describe me, not students in general.
- **Correlation, not causation:** exam weeks also differ in weather, sleep and workload.
- **Apple Watch** was not worn every day; heart metrics are analysed only for the period it was worn regularly.
- **Cycle analysis** has few observations (~25 cycles) and is exploratory.

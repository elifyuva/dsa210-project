# Do Exams Show Up in My Body?

DSA 210 Term Project, Fall 2026 | Elif Yuva

## Why this project?

I'm a third-year Industrial Engineering student at Sabancı. Next to my classes, I work part-time as a marketing communications intern, I lead the university's social media team and I handle sponsorships for a student club. So my weeks are already full, and exam weeks make everything even more packed.

I always had the feeling that I become a different person during exam periods, but I never checked if this is actually true. Then I realized my phone has been recording my steps and headphone use every day, and my calendar has all my exam dates. So I decided to use my own data to find out what really changes in my daily life when exams come.

Some things I expected (like moving less) turned out to be wrong, and some things I didn't expect turned out to be very clear. That's what this project is about.

## Data

All data is my own.

| Source | What I used |
|---|---|
| iPhone, Apple Health (every day, Sep 2025 to Dec 2026) | steps, walking distance, flights climbed, headphone listening time |
| Apple Watch, Apple Health (worn regularly only Sep 2025 to Jan 2026) | resting heart rate, heart rate variability (HRV) |
| Cycle tracking, Apple Health | cycle length |
| My Apple Calendar | dates of my exams and quizzes |
| Sabancı academic calendar | term start dates, final exam periods |

Raw data stays on my computer. Only anonymized daily tables are in this repo, see [data/README.md](data/README.md).

Terms are named like the university does: "Fall 2025" means Sep 2025 to Jan 2026 (its finals are in January 2026).

## Hypotheses

- **H1:** I walk less in exam periods (exam today or in the next 3 days).
- **H2:** The 3 days before an exam are different from the 3 days after.
- **H3:** My activity is different between terms and breaks.
- **H4:** I use headphones more in exam periods.
- **H5:** My resting heart rate goes up and HRV goes down before exams (Apple Watch days only).
- **H6:** My cycle length changes when there are more exams during that cycle.

## Methods

- `src/parse_health.py` and `src/parse_calendar.py` read the Apple Health export and my calendar file
- `src/build_dataset.py` makes one row per day and adds exam features (days to next exam, exam window, etc.)
- `src/analysis.py` makes the plots and runs the tests (Welch t-test, Mann-Whitney U, Kruskal-Wallis, Spearman)

## Results

Work in progress. First test results are in [results/results.md](results/results.md).

## Limitations

- It's only me (n = 1), so the results are about me, not students in general.
- This is observational data, so I can't say exams *cause* these changes.
- I didn't wear my Apple Watch every day, so the heart part has less data.
- Fall 2025 final dates are not in my calendar, I only know they were between 2 and 15 January 2026.
- I have only about 12 cycles that overlap with my exam data, so H6 is exploratory.

## Repo structure

```
data/processed/   anonymized daily tables
src/              scripts
figures/          plots
results/          test results
```

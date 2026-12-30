# Do Exams Show Up in My Body?

DSA 210 Term Project, Fall 2026 | Elif Yuva

## Why this project?

I'm a third-year Industrial Engineering student at Sabancı. Next to my classes, I work part-time as a marketing communications intern, I lead the university's social media team. So my weeks are already full, and exam weeks make everything even more packed.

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
- `src/analysis.py` makes the main plots and runs the tests (Welch t-test, Mann-Whitney U, Kruskal-Wallis, Spearman)
- `src/robustness.py`, `src/weekday.py`, `src/weather.py` check other explanations (window size, weekday, weather)
- `src/headphones.py` and `src/cycle.py` look closer at headphone use and my cycle
- Weather comes from the [Open-Meteo](https://open-meteo.com/) historical weather API

## Results

### 1. Headphones: the clearest finding (H4 supported)

![Headphone use around exams](figures/around_exam.png)

When an exam is 3 days away or less, I use headphones about **102 minutes a day instead of 57**. It peaks the day before the exam (around 130 minutes) and drops right after.

![Longer and more often, not louder](figures/headphones_breakdown.png)

It's not that I listen louder (63 dB in both cases). I put them on more often (93% of exam-window days vs 78%) and keep them on longer (110 vs 72 minutes on days I use them). Before exams I usually listen to music while studying or watch TikTok in my breaks, so this probably includes both focusing and escaping.

I checked if something else could explain this:
- **Window size:** the effect stays for 1, 3, 5 and 7 day windows ([robustness.md](results/robustness.md))
- **Weekends:** most of my exams are on weekends, but the effect stays after adjusting for weekday, about +41 min ([weekday.md](results/weekday.md))
- **Weather:** headphone time has almost no relation to temperature, rain or daylight, and the effect stays at about +44 min after adding weather ([weather.md](results/weather.md))

### 2. Movement: no real change (H1 not supported, H2 only holds for headphones)

I expected to move less before exams, but I don't. Steps were slightly higher in exam windows, but this difference disappears after controlling for weekday, term and weather. Weather matters more for my steps than exams: I walk more on warmer days and less on rainy days.

### 3. Terms and breaks (H3 supported)

![Terms](figures/terms.png)

My activity is clearly different between terms and breaks. Fall 2025 was my most active term and also the one with the most headphone use.

### 4. Heart (H5 not supported)

On days I wore my Apple Watch, resting heart rate and HRV were almost the same in exam windows and other days. Because I didn't wear the watch regularly, this means "no effect found", not "no effect".

### 5. Cycle (H6 not supported, exploratory)

![Cycle](figures/cycle.png)

My cycle is quite regular (median 29 days). Cycles with midterms/finals were about as long as cycles without them (30.4 vs 30.0 days, n = 12). Too few cycles for a strong conclusion.

### Summary

| Hypothesis | Result |
|---|---|
| H1: less walking in exam periods | not supported |
| H2: before vs after an exam | different for headphones, not for steps |
| H3: terms vs breaks | supported |
| H4: more headphones in exam periods | **strongly supported** |
| H5: heart stress before exams | not supported (limited data) |
| H6: exams change cycle length | not supported (exploratory) |

A note on multiple tests: I ran many tests, so a few weak results could be luck. The headphone result has very small p-values (around 0.00001) and survives every check, so I'm confident about that one. I treat the weaker results with caution.

All test details: [results/](results/)

## Limitations

- It's only me (n = 1), so the results are about me, not students in general.
- This is observational data, so I can't say exams *cause* these changes.
- I didn't wear my Apple Watch every day, so the heart part has less data.
- Fall 2025 final dates are not in my calendar, I only know they were between 2 and 15 January 2026.
- I have only about 12 cycles that overlap with my exam data, so H6 is exploratory.

## Repo structure

```
data/processed/   anonymized daily tables
data/external/    public weather data
src/              scripts
figures/          plots
results/          test results
```

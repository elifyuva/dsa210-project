# Robustness check: exam window size

Exam window = an exam (midterm/final) today or within the next k days. Fall 2025 final period (2-15 Jan 2026) always counts as exam window. Only semester days are used. p-values are Mann-Whitney U.

| k (days) | exam-window days | headphone min (window vs other) | p | steps (window vs other) | p | flights (window vs other) | p |
|---|---|---|---|---|---|---|---|
| 1 | 63 | 114 vs 60 | 3e-06 | 5758 vs 5679 | 0.38 | 11 vs 9 | 0.14 |
| 3 | 97 | 102 vs 57 | 8.7e-08 | 5980 vs 5565 | 0.033 | 11 vs 9 | 0.0076 |
| 5 | 126 | 96 vs 53 | 1.9e-08 | 5955 vs 5517 | 0.027 | 11 vs 9 | 0.0036 |
| 7 | 146 | 92 vs 52 | 2.8e-08 | 5925 vs 5490 | 0.045 | 10 vs 9 | 0.048 |

**Takeaway:** the headphone effect stays strong for every window size and gets bigger the closer the exam is (92 min with a 7-day window, 114 min with a 1-day window). The steps difference is small and changes with the window, so I don't treat it as a real effect.

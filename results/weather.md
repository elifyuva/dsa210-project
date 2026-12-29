# Does weather explain the exam effect?

Exam periods are mostly in winter, so maybe cold or rainy days are the real reason.
Weather: Open-Meteo daily data for the Sabancı campus area (mean temperature, rain, daylight).

## Simple correlations (semester days, Spearman)

| | temperature | rain | daylight |
|---|---|---|---|
| Headphone min | ρ=-0.06 (p=0.28) | ρ=-0.06 (p=0.3) | ρ=-0.07 (p=0.25) |
| Steps | ρ=0.20 (p=0.0004) | ρ=-0.12 (p=0.036) | ρ=0.05 (p=0.39) |

## Exam effect with and without weather (linear regression, also controls for weekday and term)

| Outcome | exam window effect, no weather | p | exam window effect, with weather | p |
|---|---|---|---|---|
| Headphone min/day | +43 min | 7.2e-06 | +44 min | 7.7e-06 |
| Steps/day | +396 | 0.24 | +337 | 0.31 |

**Takeaway:** weather is not the explanation. My headphone time has almost no relation to temperature, rain or daylight, and the exam effect stays the same (about +44 min/day) after adding weather. Weather does matter for steps: I walk more on warmer days and less on rainy days, and once weekday, term and weather are controlled, the small steps difference in exam windows is no longer significant.

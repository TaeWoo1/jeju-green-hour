# Jeju Green Hour

**Can we flag negative electricity prices two days ahead?**

I analyzed 922 days of Jeju wholesale prices and validated our team’s forecasts. In a 345-day historical replay, the noon model caught **39 of 56 Green Days**, missed **17** and raised **8 false alarms**.

Our team won **우수상 (Excellence Award)** at the 2026 Jeju AX Hackathon.

[Patterns](#price-patterns) · [Model](#model-design) · [Results](#forecast-validation) · [May](#two-days-in-may) · [Code](#check-the-math)

## Price patterns

[![Negative intervals by start hour in Jeju. The 11 am, noon and 1 pm hours accounted for 403, 494 and 346 intervals.](assets/hourly-mobile.svg)](hourly.svg)

**Why midday?** From 11 am to 2 pm KST, I found 1,243 of the 1,802 negative 15-minute intervals in the archive.

I counted a **Green Day** when at least 4 of those 12 intervals fell strictly below zero. That’s an hour in total. The intervals can be scattered, so an alert can’t guarantee a continuous hour for a job.

[![Green Days as a share of observed dates by month. March had 30 of 62, August 1 of 92, and September 0 of 89.](assets/season-mobile.svg)](season.svg)

Nearly half the March dates qualified, compared with just one in August. I used rates because the months covered different numbers of days. This seasonal pattern led me to include calendar variables alongside weather forecasts.

<details>
<summary>Data coverage and full-size charts</summary>

I grouped 88,512 quarter-hourly observations of Jeju’s real-time system marginal price (SMP) from the Korea Power Exchange. The archive covers 922 complete days from June 1, 2024 through December 18, 2026. Nine dates are missing.

The hourly chart above shows the five hours around noon. Its 69% figure uses all 24 hours. The monthly chart pools dates across years. I used the full archive to describe these patterns and restricted my predictor analysis to dates before 2026.

[All 24 hours](hourly.svg) · [Monthly rates](season.svg)

</details>

## Model design

**Why two stages?** Counting zero prices would increase the number of qualifying days from 130 to 165. In the 577 days before 2026, 95 days met the broader definition and only 74 met the strict one.

1. Estimate whether at least four intervals will be at or below zero.
2. Among those low-price days, estimate whether at least four will be strictly negative.

I used regularized logistic regression to limit overfitting. The second stage trained on the broader set of low-price days. At prediction time, both stages used forecasts. I used the combined score to rank days for alerts, without treating it as a calibrated probability.

**Why test weather forecasts?** In the earlier data, Green Days had higher median forecasts for both sunlight and wind in western Jeju.

- Solar irradiance was **626 vs 450 W/m²**.
- Wind speed was **28.2 vs 21.7 km/h**.

I compared Green Days with other days and kept calendar variables in the model to account for seasonality.

## Forecast validation

I evaluated one score per target date at **noon KST, two days ahead**. In the 2026 replay, 39 of 47 alerts were correct. The model missed 17 of 56 Green Days.

[![345 days. 39 hits, 8 false alarms, 17 misses and 281 correct rejections. Precision 83.0%, recall 69.6%.](assets/outcomes-mobile.svg)](outcomes.svg)

**How I set the cutoff.** I used monthly walk-forward validation on 359 dates in 2025, fitting only on earlier observations. I chose a cutoff that allowed 19 false alarms among 302 non-events.

**How I tested it.** Training ended in December 2025. I carried the cutoff forward and compared saved scores against prices on 345 available dates through December 18, 2026. I also used 2026 data for model selection, so this comparison is exploratory.

### Did more weather information help?

**One fewer false alarm came with three more missed days.** The ensemble model caught two new events and lost five earlier hits.

| Metric | Base | Ensemble |
| --- | ---: | ---: |
| Hits | 42 | 39 |
| False alarms | 9 | 8 |
| Misses | 14 | 17 |
| Precision | 82.4% | 83.0% |
| Recall | 75.0% | 69.6% |
| AP | 0.8385 | 0.8602 |

The ensemble added summaries of 31 weather forecasts, including how much the forecasts disagreed. Both models used the same 345 dates and target. Each had its own cutoff selected under the same 2025 false-alarm budget.

Average precision (AP) measures ranking across thresholds. The ensemble ranked days better in this sample. At the selected cutoffs, the base model caught more events. An operator who finds missed opportunities expensive might prefer it.

## Two days in May

**Both days qualified. Only May 17 triggered an alert.** The noon model’s cutoff was about 45.1%. Each block below represents 15 minutes.

[![The May 17 score was 48.9% with 120 minutes below zero. May 18 scored 15.7% with 105 minutes below zero.](assets/two-days-mobile.svg)](two-days.svg)

Within the window, prices first went negative at 11 am on May 17 and noon on May 18. These traces show what the model missed. They can’t explain why.

<details>
<summary>Why did the profile demo flag May 18?</summary>

The separate historical demo recalculated four scores during the day, two days ahead. Its May 18 score rose from 36% at 8 am to 61% at 11 am and ended at 64%, above its 60% cutoff. The evaluation above used a different model with one noon score per day.

![The separate four-update demo crosses its 60% threshold for May 18.](assets/jeju-green-hour.gif)

</details>

## What I would test next

I could confirm that the relevant ECMWF weather files were public before noon on **91 of 345 dates**. Availability on the remaining dates is unresolved. A forecast timestamp alone can’t show when a live system received the data.

For a prospective test, I would freeze the model and cutoff, log input arrival times and record every alert before prices were known. I would track late inputs separately from missed events.

An operator could use alerts to review staffing and tariffs before scheduling flexible work. Actual savings depend on the facility’s tariff.

## Check the math

[Python example](evaluate.py) · [Tests](test_evaluate.py)

Run from the repository root with Python 3.9 or newer. Both scripts use the standard library.

```sh
python3 evaluate.py
python3 test_evaluate.py
```

The example checks precision and recall from aggregate counts. Rebuilding the models or verifying average precision requires the team’s private data and per-day scores.

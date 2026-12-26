# Jeju Green Hour

**Can we flag days with negative electricity prices two days in advance?**

In a historical replay for Jeju, South Korea, the noon model caught **39 of 56 days with at least an hour of negative midday prices**. It raised eight false alarms. A facility operator could use the warning to review staffing and tariffs before scheduling flexible work.

Our team won the **Excellence Award (우수상)** at the 2026 Jeju AX Hackathon. I analyzed wholesale prices and validated the forecasts.

[Price patterns](#price-patterns) · [Model design](#model-design) · [Forecast validation](#forecast-validation) · [Two days in May](#two-days-in-may) · [Check the math](#check-the-math)

## Price patterns

I grouped 88,512 quarter-hourly observations of Jeju’s real-time system marginal price (SMP) by hour. The Korea Power Exchange data in our archive cover 922 complete days from June 1, 2024 to December 18, 2026. Nine dates are missing.

![Of 1,802 negative intervals, 1,243 fell between 11 am and 2 pm KST. The noon hour accounted for 494.](hourly.svg)

**A three-hour window captured 69% of the negative intervals.** I counted a *Green Day* when at least four of the twelve intervals from 11 am to 2 pm KST were strictly negative. That adds up to an hour, possibly spread across the window. An alert cannot tell an operator when to start a continuous one-hour job.

![Green Days by month. March had 30 of 62 days, August 1 of 92, and September 0 of 89.](season.svg)

Nearly half of the March dates qualified (30/62), compared with just one August date (1/92). I compared rates because the months have unequal coverage. These charts describe the full archive. For the next step, I examined predictors using only dates before 2026.

## Model design

**When does a low price become a negative price?** Counting zero as well would raise the number of qualifying days from 130 to 165. That distinction shaped the forecast.

| Question | Evidence from 577 days before 2026 | Modeling choice |
|---|---|---|
| How common were these events? | 95 days had at least four intervals at or below zero. Only 74 met the stricter definition. | Model the broader event first, then estimate which of those days cross below zero often enough. |
| How did the forecasts differ? | Median solar irradiance was 626 W/m² on Green Days and 450 W/m² on other days. Median wind speed was 28.2 vs 21.7 km/h. | Test forecast weather alongside calendar variables. Compare the results with and without ensemble information. |

These weather values come from daytime forecasts for western Jeju. I included calendar variables because the differences could partly reflect seasonality.

With only 74 strict events in the earlier data, I evaluated a two-stage model using regularized logistic regression to limit overfitting. The second stage trained on the broader set of low-price days. At prediction time, both stages used forecast inputs. The combined score ranks days for alerts. I did not interpret it as a calibrated probability.

## Forecast validation

I set the decision time at **noon KST, two days before each target date**. I kept the dates in order so later observations could not enter earlier training sets.

1. **Choose the threshold.** For 359 dates in 2025, I moved forward one month at a time, fitting on earlier data. I selected a cutoff that allowed 19 false alarms among 302 non-events.
2. **Replay 2026.** I carried the cutoff forward and compared the saved scores with actual prices on 345 available dates through December 18. The training data ended in December 2025.
3. **Count both errors.** An unnecessary alert costs preparation time. A missed day leaves an opportunity unseen.

![Of 345 days, 39 were hits, 8 false alarms, 17 misses and 281 correct rejections. Precision was 83.0% and recall was 69.6%.](outcomes.svg)

**Eight of the 47 alerts were false alarms.** Following the alerts alone would have missed 17 of 56 Green Days. Electricity bills depend on the facility’s tariff, so I did not infer savings from wholesale prices.

### Did more weather information help?

I compared two versions on the same 345 dates and the same strict target. The second version adds summaries of 31 weather forecasts, including how much they disagree. Each variant used its own cutoff selected under the same 2025 false-alarm budget.

| Noon model | Average precision | Hits | False alarms | Misses |
|---|---:|---:|---:|---:|
| Before adding ensemble forecasts | 0.8385 | 42 | 9 | 14 |
| With ensemble forecasts | 0.8602 | 39 | 8 | 17 |

Average precision measures ranking across thresholds. The ensemble ranked days better in this sample, yet it caught two new events and lost five earlier hits at the selected cutoffs. **One fewer false alarm came with three more misses.** A facility that finds missed opportunities expensive might prefer the earlier model.

## Two days in May

![The noon model flagged May 17 with a score of 48.9% and missed May 18 with 15.7%. Their prices were negative for 120 and 105 minutes respectively.](two-days.svg)

Each block represents 15 minutes. Within this window, the first negative price appeared at 11 am on May 17 and noon on May 18. Both days qualified. Only May 17 triggered an alert. The traces show what the model missed, but they cannot explain why.

<details>
<summary>Why does the GitHub profile replay flag May 18?</summary>

The profile shows a separate demo that recalculates four scores during the day, two days ahead. Its May 18 score rose from 36% at 8 am to 61% at 11 am and ended at 64%, above its 60% cutoff. The model evaluated here issued one noon score against a cutoff of about 45.1%. The two exercises used different models and schedules.

![Separate historical replay of the May 18 demo. The score crosses its 60% threshold.](assets/jeju-green-hour.gif)

</details>

## What I would test next

I also used 2026 data during model selection, so these results are exploratory. I could verify that the relevant ECMWF weather forecast files were public before noon on 91 of 345 evaluation dates. The remaining dates have unresolved timing. A historical forecast timestamp alone cannot prove when a live system received the data.

For a prospective test, I would freeze the model and cutoff, log when each forecast arrived, and record every alert before prices were known. I would track late inputs separately from missed Green Days.

## Check the math

[Python example](evaluate.py) · [Tests](test_evaluate.py)

From the repository root, run with Python 3.9 or newer. Both scripts use the standard library.

```sh
python3 evaluate.py
python3 test_evaluate.py
```

The example checks precision and recall from the aggregate counts. Rebuilding the models or checking their rankings requires the team’s private data and per-day scores.

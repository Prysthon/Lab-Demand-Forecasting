# Modeling Baseline Report

## Objective

Build and evaluate a first regression model for next-day laboratory demand.

Target:

- `exams_count_next_day`

Official model for the current project stage:

- `LinearRegression`

This model is intentionally simple because it is easy to explain in a
presentation.

## How To Run

Create processed data:

```bash
uv run python scripts/process_data.py
```

Train and evaluate the baseline:

```bash
uv run python scripts/train.py
```

Generated metric files:

- `reports/model_metrics.csv`
- `reports/model_metrics.json`

## Evaluation Setup

The project uses time-based splits only:

- train: `2019-01-01` to `2020-06-24`
- validation: `2020-06-25` to `2020-10-18`
- test: `2020-10-19` to `2021-02-11`

The baseline comparison predicts tomorrow using the same weekday from the
previous week:

- `exams_count_lag_7`

The linear regression model uses the engineered calendar, lag, rolling, demand,
and laboratory features from `data/processed/modeling_data.csv`.

Negative predictions are clipped to zero during evaluation because demand
cannot be negative.

Important operational assumption: the current feature set includes same-day
demand fields such as `exams_count`, so this baseline assumes the forecast is
created after the current day's activity is available.

## Latest Metrics

| model | split | rows | MAE | RMSE | R2 | WAPE |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| exams_count_lag_7 | validation | 13,688 | 17.89 | 29.13 | 0.283 | 0.782 |
| linear_regression | validation | 13,688 | 13.36 | 20.46 | 0.647 | 0.584 |
| exams_count_lag_7 | test | 13,688 | 19.22 | 32.64 | 0.278 | 0.827 |
| linear_regression | test | 13,688 | 14.92 | 23.65 | 0.621 | 0.642 |

## Interpretation

The linear regression model improves clearly over the naive weekly baseline.
The test WAPE of about `0.64` means the total absolute error is still around
64% of total actual demand, so this should be presented as an initial baseline,
not as a production-ready forecast.

The exploratory improvement notebook shows that tree-based boosting can improve
performance, but the official model remains `LinearRegression` for now to keep
the presentation simple and explainable.

## Readiness

Ready for:

- project presentation;
- local reproducible training demo;
- baseline comparison discussion.

Not yet ready for full production deployment without:

- a saved model artifact and loading path;
- an inference script or service endpoint;
- automated tests;
- business acceptance thresholds;
- monitoring and retraining plan.

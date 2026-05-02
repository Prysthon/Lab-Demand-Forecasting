# Project Status Report

## Project

Lab Demand Forecasting

## Current Objective

Build a regression system to predict next-day laboratory demand.

Primary target:

- `exams_count_next_day`: number of exams per laboratory on the next day.

Secondary target for later experiments:

- `total_testing_cost_next_day`: total testing cost per laboratory on the next day.

## Business Framing

The project supports operational planning for laboratories. Better demand
forecasts can help allocate staff, equipment, supplies, and capacity by lab and
date.

## Current State

The repository has been reorganized into an MLE-style structure:

- `data/raw/`: local raw CSV files, ignored by Git.
- `data/processed/`: generated datasets, ignored by Git.
- `src/`: reusable source code.
- `scripts/`: scriptable entrypoints.
- `notebooks/`: exploration and explanation only.
- `reports/`: project reports and summaries.
- `models/`: future trained model artifacts.
- `references/`: public reference documentation.

Environment management is handled with `uv`.

## Implemented So Far

### Data Loading

Implemented in `src/data/loaders.py`.

`read_transactional_data()`:

- reads `data/raw/transactional_data.csv`;
- handles semicolon-separated raw data;
- parses date columns;
- converts decimal comma costs to numeric values;
- renames raw columns to clean `snake_case` names.

### Daily Aggregation

Implemented in `src/data/aggregation.py`.

`build_lab_daily_demand()` aggregates transactional exam rows by:

- `lab_id`
- `service_date`

Generated columns:

- `exams_count`
- `total_testing_cost`
- `unique_patients`
- `unique_services`
- `unique_items`
- `exams_count_next_day`
- `total_testing_cost_next_day`

The pipeline completes the lab/date calendar and fills missing demand days with
zero demand.

### Feature Engineering

Implemented in `src/features/time_series.py`.

Current features:

- calendar features: day of week, day of month, week, month, quarter, weekend;
- lag features for exam count and total cost;
- rolling mean features for exam count and total cost.

The lag and rolling features use only prior observations to reduce leakage risk.

### Processing Pipeline

Implemented in `src/pipelines/make_dataset.py`.

Entrypoint:

```bash
uv run python scripts/process_data.py
```

Generated local outputs:

- `data/processed/lab_daily_demand.csv`
- `data/processed/modeling_data.csv`

Latest observed output sizes:

- daily demand rows: `91,332`
- modeling rows: `91,214`
- labs: `118`
- date range: `2019-01-01` to `2021-02-12`

### Notebook

Implemented:

- `notebooks/01-data-understanding-and-processing.ipynb`

Purpose:

- explain what the pipeline does;
- show how each function works;
- inspect raw and processed data;
- keep reusable logic out of the notebook.

## Modeling Direction

This is a regression problem.

First target:

- predict `exams_count_next_day`.

Recommended first benchmark:

- naive baseline: predict tomorrow using demand from the same weekday in the
  previous week, equivalent to `exams_count_lag_7`.

Recommended first ML model:

- `LinearRegression` as a simple baseline.

Next model candidates:

- `RandomForestRegressor`
- `XGBRegressor`
- `LGBMRegressor`

## Evaluation Plan

Use time-based splits only. Do not use random train/test splits.

Suggested split:

- train: early historical period;
- validation: later historical period;
- test: final holdout period.

Metrics:

- MAE
- RMSE
- R2
- WAPE

The naive baseline should be evaluated before ML models.

## Next Development Step

Implement the first training module and script:

- load `data/processed/modeling_data.csv`;
- create a time-based split;
- evaluate the naive `exams_count_lag_7` baseline;
- train `LinearRegression`;
- compare metrics;
- save metrics under `reports/`;
- later save trained model artifacts under `models/`.

Candidate files:

- `src/models/metrics.py`
- `src/models/baselines.py`
- `src/models/train.py`
- `scripts/train.py`

## Current Assessment

The project is in a strong early MLE shape. It already has a reproducible
environment, a clean source-code structure, generated datasets kept out of Git,
an explainable notebook, and a scriptable data pipeline.

The most important next risk is leakage. Every modeling step should preserve
time order and ensure that future information is not used in features.

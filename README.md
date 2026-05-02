# Lab Demand Forecasting

Production-style machine learning project for laboratory demand forecasting.

The repository is organized for scriptable DS/MLE workflows: notebooks are kept
for exploration, while reusable code, feature engineering, training, and
pipelines live under `src/` and `scripts/`.

## Project Goal

Predict next-day laboratory demand to support staffing, equipment planning, and
operational capacity decisions.

Primary target:

- `exams_count_next_day`: number of exams per laboratory on the next day.

Secondary target for later experiments:

- `total_testing_cost_next_day`: total testing cost per laboratory on the next
  day.

The first modeling phase will aggregate transactions by laboratory and service
date, create lag and rolling-window features, and compare models against a
naive previous-week baseline.

## Modeling Principles

- Use time-based splits only. Do not use random train/test splits.
- Compare every model against a naive operational baseline.
- Track MAE, RMSE, R2, and WAPE.
- Keep training workflows scriptable and reproducible.
- Avoid leakage when creating lag, rolling, and target-shifted features.

## Project Structure

```text
├── .env.example          <- Example environment variables
├── .gitignore            <- Files and directories ignored by Git
├── pyproject.toml        <- Project metadata and Python dependencies
├── README.md             <- Main project documentation
|
├── data
│   ├── raw               <- Original local data files, not versioned
│   └── processed         <- Processed datasets, not versioned
|
├── models                <- Trained models and model artifacts
|
├── notebooks             <- Exploratory notebooks only
|
├── references            <- Data dictionaries and project reference material
|
├── reports
│   └── figures           <- Generated plots and report figures
|
├── scripts
│   ├── process_data.py   <- Data processing entrypoint
│   └── train.py          <- Training entrypoint
|
└── src                   <- Reusable project code
    ├── data              <- Data loading and validation code
    ├── features          <- Feature engineering code
    ├── models            <- Model definitions and utilities
    ├── pipelines         <- Pipeline orchestration code
    ├── config.py         <- Central project paths and configuration
    └── plots.py          <- Plotting helpers
```

## Environment Setup

This project uses `uv` for fast, reproducible Python environment management.

Install `uv` if needed:

```bash
curl -Ls https://astral.sh/uv/install.sh | sh
```

Create and activate the virtual environment:

```bash
uv venv
source .venv/bin/activate
```

Install project dependencies:

```bash
uv sync
```

Copy the environment variable template if local configuration is needed:

```bash
cp .env.example .env
```

## Data

Place raw CSV files in `data/raw/`:

- `data/raw/transactional_data.csv`
- `data/raw/test_data.csv`
- `data/raw/DemographicData_ZCTAs.csv`
- `data/raw/EconomicData_ZCTAs.csv`
- `data/raw/df_geocode.csv`

Raw and processed data are intentionally ignored by Git.

## Data Processing

Create the first processed datasets from the raw transactional file:

```bash
uv run python scripts/process_data.py
```

The same processing pipeline can also be run as a module:

```bash
uv run python -m src.pipelines.make_dataset
```

This writes:

- `data/processed/lab_daily_demand.csv`
- `data/processed/modeling_data.csv`

## Training

Train and evaluate the first regression baseline:

```bash
uv run python scripts/train.py
```

The current official model is `LinearRegression`, compared against the naive
weekly baseline `exams_count_lag_7`. Model evaluation uses a time-based
train/validation/test split and clips negative demand predictions to zero.
The baseline assumes forecasts are produced after the current day's activity is
available, so current-day demand features can be used to predict next-day
demand.

This writes:

- `reports/model_metrics.csv`
- `reports/model_metrics.json`

## MLE Rules

- Keep notebooks for exploration only.
- Put reusable code in `src/`.
- Make training and batch workflows scriptable through `scripts/`.
- Store trained artifacts in `models/`.
- Use central configuration for paths and project settings.

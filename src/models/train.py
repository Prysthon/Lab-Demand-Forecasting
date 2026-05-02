"""Training pipeline for the first regression baseline."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from src import config
from src.models.baselines import evaluate_lag_baseline
from src.models.metrics import regression_metrics


TARGET_COL = "exams_count_next_day"
DATE_COL = "service_date"
CATEGORICAL_FEATURES = ["lab_id"]
MODEL_NAME = "linear_regression"
EXCLUDED_FEATURES = {
    DATE_COL,
    TARGET_COL,
    "total_testing_cost_next_day",
}


def load_modeling_data(path: Path = config.MODELING_DATA) -> pd.DataFrame:
    """Load the processed modeling table."""
    data = pd.read_csv(path, parse_dates=[DATE_COL])
    return data.sort_values([DATE_COL, "lab_id"]).reset_index(drop=True)


def time_based_split(
    data: pd.DataFrame,
    validation_size: float = 0.15,
    test_size: float = 0.15,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Split data into train, validation, and test sets using date order."""
    if validation_size <= 0 or test_size <= 0:
        raise ValueError("validation_size and test_size must be positive.")
    if validation_size + test_size >= 1:
        raise ValueError("validation_size + test_size must be less than 1.")

    unique_dates = pd.Series(data[DATE_COL].sort_values().unique())
    validation_start_index = int(
        len(unique_dates) * (1 - validation_size - test_size)
    )
    test_start_index = int(len(unique_dates) * (1 - test_size))
    validation_start = unique_dates.iloc[validation_start_index]
    test_start = unique_dates.iloc[test_start_index]

    train = data[data[DATE_COL] < validation_start].copy()
    validation = data[
        (data[DATE_COL] >= validation_start) & (data[DATE_COL] < test_start)
    ].copy()
    test = data[data[DATE_COL] >= test_start].copy()

    return train, validation, test


def get_feature_columns(data: pd.DataFrame) -> list[str]:
    """Return leakage-safe feature columns for the first linear model."""
    return [column for column in data.columns if column not in EXCLUDED_FEATURES]


def build_linear_regression_pipeline(feature_columns: list[str]) -> Pipeline:
    """Build the preprocessing and LinearRegression pipeline."""
    numeric_features = [
        column for column in feature_columns if column not in CATEGORICAL_FEATURES
    ]

    preprocessor = ColumnTransformer(
        transformers=[
            (
                "categorical",
                Pipeline(
                    steps=[
                        ("imputer", SimpleImputer(strategy="most_frequent")),
                        (
                            "one_hot",
                            OneHotEncoder(handle_unknown="ignore", sparse_output=False),
                        ),
                    ]
                ),
                CATEGORICAL_FEATURES,
            ),
            (
                "numeric",
                Pipeline(steps=[("imputer", SimpleImputer(strategy="median"))]),
                numeric_features,
            ),
        ]
    )

    return Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("model", LinearRegression()),
        ]
    )


def evaluate_model(
    model: Pipeline,
    data: pd.DataFrame,
    feature_columns: list[str],
    split: str,
) -> dict[str, float | int | str]:
    """Evaluate a trained model on one split."""
    predictions = model.predict(data[feature_columns])
    predictions = np.clip(predictions, 0, None)
    metrics = regression_metrics(data[TARGET_COL], predictions)

    return {
        "model": MODEL_NAME,
        "split": split,
        "n_rows": len(data),
        **metrics,
    }


def run(
    input_path: Path = config.MODELING_DATA,
    metrics_csv_path: Path = config.MODEL_METRICS_CSV,
    metrics_json_path: Path = config.MODEL_METRICS_JSON,
) -> pd.DataFrame:
    """Train and evaluate the first regression baseline."""
    data = load_modeling_data(input_path)
    train, validation, test = time_based_split(data)

    feature_columns = get_feature_columns(data)
    model = build_linear_regression_pipeline(feature_columns)
    model.fit(train[feature_columns], train[TARGET_COL])

    rows = []
    for split_name, split_data in (
        ("validation", validation),
        ("test", test),
    ):
        baseline_metrics = evaluate_lag_baseline(split_data)
        baseline_metrics["split"] = split_name
        rows.append(baseline_metrics)
        rows.append(evaluate_model(model, split_data, feature_columns, split_name))

    metrics = pd.DataFrame(rows)[
        ["model", "split", "n_rows", "mae", "rmse", "r2", "wape"]
    ]
    metrics["split"] = pd.Categorical(
        metrics["split"],
        categories=["validation", "test"],
        ordered=True,
    )
    metrics = metrics.sort_values(["split", "model"])

    metrics_csv_path.parent.mkdir(parents=True, exist_ok=True)
    metrics.to_csv(metrics_csv_path, index=False)
    metrics_json_path.write_text(
        json.dumps(metrics.to_dict(orient="records"), indent=2),
        encoding="utf-8",
    )

    print(f"Train rows: {len(train):,}")
    print(f"Validation rows: {len(validation):,}")
    print(f"Test rows: {len(test):,}")
    print(f"Saved metrics to {metrics_csv_path}")
    print(metrics.to_string(index=False))

    return metrics

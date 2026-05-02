"""Simple benchmark models for lab demand forecasting."""

import pandas as pd

from src.models.metrics import regression_metrics


def evaluate_lag_baseline(
    data: pd.DataFrame,
    target_col: str = "exams_count_next_day",
    prediction_col: str = "exams_count_lag_7",
) -> dict[str, float | int | str]:
    """Evaluate the weekly seasonal naive baseline."""
    required_columns = {target_col, prediction_col}
    missing_columns = required_columns.difference(data.columns)
    if missing_columns:
        missing = ", ".join(sorted(missing_columns))
        raise ValueError(f"Missing required columns: {missing}")

    evaluation_data = data.dropna(subset=[target_col, prediction_col])
    metrics = regression_metrics(
        evaluation_data[target_col],
        evaluation_data[prediction_col],
    )

    return {
        "model": prediction_col,
        "n_rows": len(evaluation_data),
        **metrics,
    }

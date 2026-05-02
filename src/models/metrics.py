"""Regression metrics for demand forecasting models."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error


def regression_metrics(
    y_true: pd.Series | np.ndarray,
    y_pred: pd.Series | np.ndarray,
) -> dict[str, float]:
    """Compute the standard regression metrics used in the project."""
    y_true_array = np.asarray(y_true)
    y_pred_array = np.asarray(y_pred)

    absolute_error_sum = np.abs(y_true_array - y_pred_array).sum()
    actual_sum = np.abs(y_true_array).sum()
    wape = np.nan if actual_sum == 0 else absolute_error_sum / actual_sum

    return {
        "mae": mean_absolute_error(y_true_array, y_pred_array),
        "rmse": root_mean_squared_error(y_true_array, y_pred_array),
        "r2": r2_score(y_true_array, y_pred_array),
        "wape": wape,
    }

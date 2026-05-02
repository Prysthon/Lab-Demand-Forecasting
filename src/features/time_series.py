"""Time-series feature engineering for lab-level demand forecasting."""

import pandas as pd


def add_calendar_features(data: pd.DataFrame) -> pd.DataFrame:
    """Add calendar features derived from the service date."""
    featured = data.copy()
    date = featured["service_date"]

    featured["day_of_week"] = date.dt.dayofweek
    featured["day_of_month"] = date.dt.day
    featured["week_of_year"] = date.dt.isocalendar().week.astype("int64")
    featured["month"] = date.dt.month
    featured["quarter"] = date.dt.quarter
    featured["is_weekend"] = featured["day_of_week"].isin([5, 6]).astype("int64")

    return featured


def add_lag_features(
    data: pd.DataFrame,
    group_col: str = "lab_id",
    target_cols: tuple[str, ...] = ("exams_count", "total_testing_cost"),
    lags: tuple[int, ...] = (1, 7, 14, 30),
) -> pd.DataFrame:
    """Add leakage-safe lag features within each laboratory."""
    featured = data.sort_values([group_col, "service_date"]).copy()

    for target_col in target_cols:
        grouped = featured.groupby(group_col)[target_col]
        for lag in lags:
            featured[f"{target_col}_lag_{lag}"] = grouped.shift(lag)

    return featured


def add_rolling_features(
    data: pd.DataFrame,
    group_col: str = "lab_id",
    target_cols: tuple[str, ...] = ("exams_count", "total_testing_cost"),
    windows: tuple[int, ...] = (7, 14, 30),
) -> pd.DataFrame:
    """Add rolling means using only previous observations."""
    featured = data.sort_values([group_col, "service_date"]).copy()

    for target_col in target_cols:
        shifted = featured.groupby(group_col)[target_col].shift(1)
        for window in windows:
            featured[f"{target_col}_rolling_mean_{window}d"] = (
                shifted.groupby(featured[group_col])
                .rolling(window=window, min_periods=1)
                .mean()
                .reset_index(level=0, drop=True)
            )

    return featured


def build_modeling_frame(daily_demand: pd.DataFrame) -> pd.DataFrame:
    """Create the first supervised learning table for next-day demand."""
    data = add_calendar_features(daily_demand)
    data = add_lag_features(data)
    data = add_rolling_features(data)

    return data.dropna(subset=["exams_count_next_day"]).reset_index(drop=True)

"""Aggregation routines for laboratory demand data."""

import pandas as pd


def build_lab_daily_demand(
    transactions: pd.DataFrame,
    complete_calendar: bool = True,
) -> pd.DataFrame:
    """Aggregate exam transactions by laboratory and service date."""
    required_columns = {
        "patient_id",
        "service_id",
        "service_date",
        "lab_id",
        "cod_item",
        "testing_cost",
    }
    missing_columns = required_columns.difference(transactions.columns)
    if missing_columns:
        missing = ", ".join(sorted(missing_columns))
        raise ValueError(f"Missing required columns: {missing}")

    data = transactions.dropna(subset=["lab_id", "service_date"]).copy()
    data["service_date"] = data["service_date"].dt.floor("D")

    daily = (
        data.groupby(["lab_id", "service_date"], as_index=False)
        .agg(
            exams_count=("cod_item", "size"),
            total_testing_cost=("testing_cost", "sum"),
            unique_patients=("patient_id", "nunique"),
            unique_services=("service_id", "nunique"),
            unique_items=("cod_item", "nunique"),
        )
        .sort_values(["lab_id", "service_date"])
        .reset_index(drop=True)
    )

    if complete_calendar:
        daily = _complete_lab_calendar(daily)

    daily["exams_count_next_day"] = daily.groupby("lab_id")["exams_count"].shift(-1)
    daily["total_testing_cost_next_day"] = daily.groupby("lab_id")[
        "total_testing_cost"
    ].shift(-1)

    return daily


def _complete_lab_calendar(daily: pd.DataFrame) -> pd.DataFrame:
    """Fill missing lab/date combinations with zero demand."""
    date_range = pd.date_range(
        daily["service_date"].min(),
        daily["service_date"].max(),
        freq="D",
    )
    labs = daily["lab_id"].dropna().sort_values().unique()
    calendar = pd.MultiIndex.from_product(
        [labs, date_range],
        names=["lab_id", "service_date"],
    ).to_frame(index=False)

    completed = calendar.merge(daily, on=["lab_id", "service_date"], how="left")
    count_columns = ["exams_count", "unique_patients", "unique_services", "unique_items"]
    completed[count_columns] = completed[count_columns].fillna(0).astype("int64")
    completed["total_testing_cost"] = completed["total_testing_cost"].fillna(0.0)

    return completed.sort_values(["lab_id", "service_date"]).reset_index(drop=True)

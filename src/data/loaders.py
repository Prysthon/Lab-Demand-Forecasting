"""Data loading utilities for raw project files."""

from pathlib import Path

import pandas as pd

from src import config


TRANSACTIONAL_COLUMNS = {
    "Patient Id": "patient_id",
    "Gender": "gender",
    "Date of birth": "date_of_birth",
    "Date of service": "service_date",
    "Service Id": "service_id",
    "Lab Id": "lab_id",
    "CodItem": "cod_item",
    "Testing Cost": "testing_cost",
}


def read_transactional_data(
    path: Path = config.TRANSACTIONAL_DATA,
    nrows: int | None = None,
) -> pd.DataFrame:
    """Read and lightly clean the raw transactional data."""
    data = pd.read_csv(
        path,
        sep=";",
        dtype={
            "Patient Id": "string",
            "Gender": "string",
            "Date of birth": "string",
            "Date of service": "string",
            "Service Id": "string",
            "Lab Id": "string",
            "CodItem": "string",
            "Testing Cost": "string",
        },
        nrows=nrows,
    )

    data = data.rename(columns=TRANSACTIONAL_COLUMNS)
    data["service_date"] = pd.to_datetime(data["service_date"], errors="coerce")
    data["date_of_birth"] = pd.to_datetime(
        data["date_of_birth"],
        dayfirst=True,
        errors="coerce",
    )
    data["testing_cost"] = pd.to_numeric(
        data["testing_cost"].str.replace(",", ".", regex=False),
        errors="coerce",
    )

    return data

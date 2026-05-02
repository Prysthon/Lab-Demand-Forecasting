"""Pipeline for creating processed modeling datasets."""

from pathlib import Path

from src import config
from src.data.aggregation import build_lab_daily_demand
from src.data.loaders import read_transactional_data
from src.features.time_series import build_modeling_frame


def run(
    transactional_path: Path = config.TRANSACTIONAL_DATA,
    daily_output_path: Path = config.LAB_DAILY_DEMAND_DATA,
    modeling_output_path: Path = config.MODELING_DATA,
) -> None:
    """Create processed daily demand and modeling datasets."""
    transactions = read_transactional_data(transactional_path)
    daily_demand = build_lab_daily_demand(transactions)
    modeling_data = build_modeling_frame(daily_demand)

    daily_output_path.parent.mkdir(parents=True, exist_ok=True)
    daily_demand.to_csv(daily_output_path, index=False)
    modeling_data.to_csv(modeling_output_path, index=False)

    print(f"Saved daily demand data to {daily_output_path}")
    print(f"Saved modeling data to {modeling_output_path}")
    print(f"Daily demand rows: {len(daily_demand):,}")
    print(f"Modeling rows: {len(modeling_data):,}")


def main() -> None:
    """Run the processed dataset creation pipeline."""
    run()


if __name__ == "__main__":
    main()

from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = PROJECT_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"

# Local raw data files. These files are intentionally not versioned.
TRANSACTIONAL_DATA = RAW_DATA_DIR / "transactional_data.csv"
TEST_DATA = RAW_DATA_DIR / "test_data.csv"
DEMOGRAPHIC_DATA = RAW_DATA_DIR / "DemographicData_ZCTAs.csv"
ECONOMIC_DATA = RAW_DATA_DIR / "EconomicData_ZCTAs.csv"
GEOCODE_DATA = RAW_DATA_DIR / "df_geocode.csv"

LAB_DAILY_DEMAND_DATA = PROCESSED_DATA_DIR / "lab_daily_demand.csv"
MODELING_DATA = PROCESSED_DATA_DIR / "modeling_data.csv"

MODELS_DIR = PROJECT_DIR / "models"

REPORTS_DIR = PROJECT_DIR / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"
MODEL_METRICS_CSV = REPORTS_DIR / "model_metrics.csv"
MODEL_METRICS_JSON = REPORTS_DIR / "model_metrics.json"

# Data Dictionary

Data files should be stored under `data/raw/` and are not versioned in Git.
Processed datasets should be written to `data/processed/`.

## `transactional_data.csv`

| Column | Description | Expected type |
| --- | --- | --- |
| `Patient Id` | Anonymized patient identifier. | String |
| `Gender` | Patient gender. | Categorical |
| `Date of birth` | Patient date of birth. | Datetime |
| `Date of service` | Service date. | Date |
| `Service Id` | Service or visit identifier. | String |
| `Lab Id` | Laboratory identifier. | String |
| `CodItem` | Test or item code. | String |
| `Testing Cost` | Test cost. | Numeric |

## `test_data.csv`

| Column | Description | Expected type |
| --- | --- | --- |
| `CodItem` | Test or item code. | String |
| `Desc Item` | Test or item description. | String |
| `Category` | Item category. | Categorical |
| `Family` | Item family. | Categorical |
| `Speciality` | Related medical specialty. | Categorical |
| `Testing Cost` | Test cost. | Numeric |

## Auxiliary ZCTA Data

- `DemographicData_ZCTAs.csv`: demographic variables by ZCTA.
- `EconomicData_ZCTAs.csv`: household income bands by ZCTA.
- `df_geocode.csv`: laboratory addresses, coordinates, and ZIP codes.

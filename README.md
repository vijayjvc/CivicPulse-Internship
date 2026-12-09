# CivicPulse – VUVL Service Analytics

## Project Overview

CivicPulse is an internship project that analyses VUVL electricity service complaint/docket records. It provides a data preparation and validation pipeline, monthly data ingestion, centralized service metrics, and an interactive Streamlit dashboard.

The project uses the supplied VUVL monthly docket exports covering November 2025 to October 2026.

## Project Features

- Monthly CSV ingestion into a DuckDB warehouse.
- Data preparation and quality validation.
- Reconciliation of input, loaded, and set-aside records.
- Centralized service metric calculations.
- Interactive dashboard with month, complaint category, and subdivision filters.
- Automated tests using pytest.
- GitHub Actions continuous integration.

## Technology Stack

- Python 3.11+
- Pandas
- Polars
- DuckDB
- Pandera
- Streamlit
- Pytest
- Git and GitHub Actions

## Project Structure

```text
CivicPulse_Internship_Submission/
│
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── data/
│   ├── clean/
│   ├── quarantine/
│   └── warehouse.duckdb
│
├── pipeline/
│   ├── load_monthly.py
│   ├── measures.py
│   ├── prepare_data.py
│   ├── profile_quality.py
│   ├── run_metrics.py
│   └── validate_data.py
│
├── sql/
│   └── complaint_metrics.sql
│
├── tests/
│   ├── test_measures.py
│   └── test_quality.py
│
├── app.py
├── Makefile
├── requirements.txt
└── README.md
```

Local datasets, generated outputs, and other supporting files may not be committed to GitHub because of privacy and repository-exclusion rules.

## Setup and Installation

### 1. Clone the repository

```bash
git clone https://github.com/vijayjvc/CivicPulse-Internship.git
cd CivicPulse-Internship
```

### 2. Create a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 4. Verify dependencies

```powershell
python -m pip check
```

## Monthly Data Ingestion

The ingestion pipeline loads monthly VUVL CSV files into the DuckDB warehouse.

### Load the default configured source file

```powershell
make ingest
```

### Load a different monthly CSV file

```powershell
make ingest SOURCE_FILE="C:/path/to/VUVL_dockets_2025_12.csv"
```

The ingestion process records the number of rows read, loaded, and set aside. It also checks row-count reconciliation:

`Rows read = Rows loaded + Rows set aside`

Duplicate docket records and records with invalid close-date conditions are set aside according to the implemented validation logic.

The monthly run log stores the ingestion results.

## Data Preparation and Validation

Run the preparation and validation targets:

```powershell
make validate
```

This executes:

1. `pipeline/prepare_data.py`
2. `pipeline/validate_data.py`

## Centralized Service Metrics

Reusable metric calculations are maintained in `pipeline/measures.py`.

The current metrics include:

- **Volume:** Eligible docket count.
- **Median time to close:** Median closure duration in hours.
- **P90 time to close:** 90th percentile closure duration in hours.
- **Open backlog:** Count of open and in-progress records.
- **On-time closure share:** Implemented with the required area classification input; not currently reported by the dashboard because approved urban/rural classification data is unavailable.

## Run the Streamlit Dashboard

The dashboard reads the local `cleaned_dockets_privacy_safe.csv` file from the project root.

This privacy-safe dataset must be available locally before starting the dashboard. It is not automatically downloaded by the dashboard.

Run:

```powershell
make dashboard
```

Alternatively:

```powershell
python -m streamlit run app.py
```

The dashboard provides filters for:

- Month
- Complaint category
- Subdivision

It displays eligible dockets, closed cases, open/in-progress backlog, median time to close, P90 time to close, and complaint summaries.

## Automated Testing

Run the automated test suite:

```powershell
make test
```

Or:

```powershell
python -m pytest -v
```

The tests cover centralized metric calculations, data-quality validation, and monthly ingestion row reconciliation.

## Continuous Integration

GitHub Actions runs the automated pytest suite when changes are pushed to configured branches or pull requests are opened against configured target branches.

Workflow configuration:

`.github/workflows/ci.yml`

The CI workflow currently uses Python 3.11.

## Data Quality and Business Limitations

The following items require further confirmation or source data before production or client-grade acceptance:

1. The BRD states that the 12 supplied source files contain 36,518 rows.
2. Duplicate docket IDs require appropriate handling and review. The current monthly loader sets duplicate records aside rather than silently treating all repeated IDs as valid.
3. Approved urban/rural subdivision classification is not available. Therefore, on-time closure share is not currently reported by the dashboard.
4. The planned-shutdown list has not been provided.
5. Many no-supply records have blank feeder codes. The client must confirm how these records should be assigned to feeder events.
6. The BRD raises a question about whether `CLOSED_AT` accurately represents actual restoration time. Median and P90 time-to-close values are therefore provisional.
7. The August 2026 export was identified as structurally different and requires IT confirmation before production ingestion.
8. Consumer names and phone numbers are excluded from the privacy-safe analytical dataset and dashboard.

## Privacy and Security

- Consumer names and phone numbers are not displayed in the dashboard.
- Raw and sensitive datasets should not be committed to the public Git repository.
- Local database files and generated data outputs should remain excluded according to `.gitignore`.
- Only approved privacy-safe datasets should be used for dashboard demonstrations.

## Project Status

CivicPulse is an internship analytics prototype and initial data-quality assessment. Its metrics and findings are subject to the business-rule clarifications and source-data confirmations listed above.

It is not a signed-off regulatory statement or a production-certified service-level reporting system.
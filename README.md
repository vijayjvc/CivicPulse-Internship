# CivicPulse – VUVL Service Analytics

## 1. Project Overview

CivicPulse – VUVL Service Analytics is an internship project developed for a simulated Vidarbha Urja Vitaran Limited (VUVL) use case.

The project analyses electricity service complaint/docket records covering November 2025 to October 2026. It provides a reproducible data preparation and validation pipeline, monthly data ingestion into DuckDB, operational metrics, SQL-based analysis, and an interactive Streamlit dashboard.

The solution focuses on complaint volumes, closure status, restoration-duration observations, subdivision performance, and outstanding complaint backlog.

This is an analytical internship prototype, not a production-certified regulatory reporting system.

## 2. Project Features

- Monthly VUVL complaint-data ingestion into a DuckDB warehouse.
- Data preparation and validation using Python, Pandas, Polars and Pandera.
- Validated analytical dataset stored in Parquet format.
- Separation of invalid records into quarantine outputs.
- Monthly source-file and warehouse reconciliation.
- Centralized operational metric calculations.
- SQL-based monthly, category, subdivision and daily backlog analysis.
- Interactive Streamlit dashboard with month, complaint-category and subdivision filters.
- Daily complaints logged and closed trends.
- End-of-day backlog and backlog-ageing analysis.
- Daily reporting by complaint nature and subdivision.
- Downloadable daily category and subdivision report.
- Automated regression tests using pytest.
- GitHub Actions continuous integration.

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.11+ | Application and pipeline development |
| Pandas | Data preparation and dashboard processing |
| Polars | Data processing |
| DuckDB | Analytical warehouse and SQL execution |
| Parquet | Validated analytical storage |
| Pandera | Data validation |
| Streamlit | Interactive dashboard |
| Pytest | Automated testing |
| Git and GitHub | Source-code management |
| GitHub Actions | Continuous integration |

## 4. Project Structure

```text
CivicPulse_Internship_Submission/
│
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── documentation/
│   ├── CivicPulse VUVL Technical Design Document_Reviewed.docx
│   ├── CivicPulse VUVL Decision Log_Reviewed.docx
│   └── CivicPulse VUVL Release Notes_Reviewed.docx
│
├── evidence/
│
├── pipeline/
│   ├── load_monthly.py
│   ├── measures.py
│   ├── prepare_data.py
│   ├── profile_quality.py
│   ├── run_metrics.py
│   └── validate_data.py
│
├── report/
├── reports/
│
├── sql/
│   ├── daily_backlog_metrics_by_dimension.sql
│   └── week4_findings_queries.sql
│
├── tests/
│
├── app.py
├── Makefile
├── requirements.txt
└── README.md
```

Local datasets, generated outputs, and database files are excluded from the public repository where applicable. The exact contents of local data folders depend on the execution environment.

## 5. Setup and Installation

### 5.1 Clone the repository

```bash
git clone https://github.com/vijayjvc/CivicPulse-Internship.git
cd CivicPulse-Internship
```

### 5.2 Create a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 5.3 Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 5.4 Verify dependencies

```powershell
python -m pip check
```

## 6. Monthly Data Ingestion

The monthly ingestion pipeline loads supplied VUVL CSV files into a DuckDB warehouse.

The loader records ingestion information, including source-file details and the number of rows read, accepted and set aside.

Run the configured default source:

```powershell
python pipeline/load_monthly.py
```

Alternatively, use the Makefile target:

```powershell
make ingest
```

To load another monthly CSV:

```powershell
make ingest SOURCE_FILE="C:/path/to/VUVL_dockets_2025_12.csv"
```

The ingestion process checks row-count reconciliation:

`Rows read = Rows loaded + Rows set aside`

Duplicate docket records and records failing the implemented validation conditions are set aside according to the loader's rules.

The monthly run log records the ingestion results.

## 7. Data Preparation and Validation

The preparation and validation workflow creates the validated analytical dataset.

Run:

```powershell
python pipeline/prepare_data.py
python pipeline/validate_data.py
```

Alternatively:

```powershell
make validate
```

The implemented business validation rules include:

1. CLOSED complaints must have a CLOSED_AT timestamp.
2. CLOSED_AT must not precede LOGGED_AT.
3. OPEN and IN PROGRESS complaints may have a missing CLOSED_AT timestamp.

Invalid records are separated into quarantine outputs rather than silently included in the validated analytical dataset.

The dashboard uses:

`data/clean/validated_dockets.parquet`

The validated dataset must be generated locally before launching the dashboard.

## 8. Centralized Service Metrics

Reusable metric calculations are maintained in:

`pipeline/measures.py`

The current measures include:

- **Volume:** Eligible docket count.
- **Median time to close:** Median elapsed duration in hours.
- **P90 time to close:** 90th percentile elapsed duration in hours.
- **Open backlog:** Eligible OPEN and IN PROGRESS complaints.
- **Closure rate:** Eligible CLOSED complaints divided by eligible complaints.
- **Outstanding rate:** Eligible OPEN and IN PROGRESS complaints divided by eligible complaints.

Restoration-duration calculations use logged and closed timestamps. Until the business confirms that CLOSED_AT represents actual restoration time, these values should be interpreted as provisional time-to-close measures.

## 9. Verified Analytical Snapshot

The verified Week 4 analytical snapshot is:

| Measure | Value |
|---|---:|
| Validated records | 35,147 |
| Eligible records | 30,428 |
| Excluded from eligible analysis | 4,719 |
| Eligible CLOSED | 27,864 |
| Eligible OPEN | 1,574 |
| Eligible IN PROGRESS | 990 |
| Eligible outstanding | 2,564 |
| Closure rate | 91.57% |
| Outstanding rate | 8.43% |
| Median restoration duration | 10.28 hours |

These are descriptive analytical results for the available dataset. They do not establish regulatory compliance or confirmed SLA breaches.

The separate 12-month warehouse ingestion reconciliation read 36,518 source rows, accepted 35,147 records and set aside 1,371 records. These figures describe a different processing stage from the preparation and validation snapshot above and must not be combined.

## 10. Run the Streamlit Dashboard

The dashboard reads the validated Parquet dataset:

`data/clean/validated_dockets.parquet`

It also executes the daily dimension SQL file:

`sql/daily_backlog_metrics_by_dimension.sql`

Ensure that the required local data files have been generated before starting the dashboard.

Run:

```powershell
python -m streamlit run app.py
```

Alternatively:

```powershell
make dashboard
```

The dashboard provides the following capabilities:

### KPI summary

- Eligible dockets.
- Closed complaints.
- Open and in-progress complaints.
- Median time to close.
- P90 time to close.

### Operational breakdowns

- Monthly complaint volume.
- Subdivision complaint volume.
- Complaint-category summaries.

### Daily operational reporting

- Complaints logged by day.
- Complaints closed by day.
- End-of-day outstanding backlog.
- Backlog ageing bands:
  - Under 24 hours.
  - 24 to 72 hours.
  - Over 72 hours.

### Daily category and subdivision reporting

The dashboard displays daily measures grouped by complaint nature and subdivision, including logged, closed and outstanding counts and backlog-ageing categories.

A CSV download is available for the filtered daily category and subdivision report.

The dashboard uses the eligible population and applies the selected month, complaint-category and subdivision filters to its displayed results.

## 11. Automated Testing

Run the regression test suite:

```powershell
python -m pytest -v
```

Alternatively:

```powershell
make test
```

The verified local regression test run reported 23 passing tests.

Testing covers implemented data-quality rules, metric calculations and project functionality.

## 12. Continuous Integration

GitHub Actions runs the configured automated test workflow.

Workflow configuration:

`.github/workflows/ci.yml`

The verified CivicPulse CI workflow run #33 completed successfully for commit `45885a6`, which contains the format-aware monthly loader correction.

The workflow result confirms the configured CI test job passed. It does not represent production deployment or formal client acceptance.

## 13. Data Quality and Business Limitations

The following limitations and dependencies remain relevant:

1. The BRD identifies 36,518 rows across the 12 supplied monthly source files.
2. The preparation/validation snapshot contains 35,147 validated records and 303 quarantined records.
3. The separate warehouse ingestion set aside 1,371 records. These counts represent different processing stages.
4. Rural/urban classification for subdivisions has not been confirmed. Therefore, rural-versus-urban service performance cannot currently be established.
5. Restoration targets are available in the supplied targets file, but their applicability requires confirmation against approved area classification and consumer-category rules.
6. Agricultural-consumer applicability to the rural standard requires business clarification.
7. The planned-shutdown register has not been confirmed as available.
8. Many no-supply complaints have blank feeder codes, limiting feeder-event attribution.
9. The business definition for grouping multiple related feeder complaints into one event and determining event restoration remains open.
10. CLOSED_AT is used as a provisional time-to-close endpoint until its equivalence to actual restoration time is confirmed.
11. The August 2026 source-format variation requires appropriate source confirmation.
12. These findings are descriptive and should not be interpreted as confirmed regulatory SLA breaches.

## 14. Privacy and Security

- Consumer names and phone numbers are not displayed in the dashboard.
- Raw or sensitive source data must not be committed to the public repository.
- Local databases, generated Parquet files and source CSV files are excluded through repository ignore rules where applicable.
- Environment files and credentials must not be committed.
- Only approved privacy-safe information should be used in demonstrations and screenshots.

## 15. Repository

GitHub repository:

https://github.com/vijayjvc/CivicPulse-Internship

Working development branch:

`setup/project-bootstrap`

The repository includes the project source code, pipeline scripts, SQL analysis, dashboard application, tests, evidence and project documentation.

## 16. Project Status and Conclusion

CivicPulse demonstrates an end-to-end electricity complaint analytics prototype, including monthly ingestion, data validation, analytical storage, SQL-based reporting, operational metrics, an interactive dashboard and automated testing.

The Week 4 work includes analytical findings, daily backlog reporting, warehouse reconciliation and supporting project documentation.

The project remains an internship prototype. Further business clarification, reference data and deployment work are required before it can be treated as a production-grade regulatory reporting solution.
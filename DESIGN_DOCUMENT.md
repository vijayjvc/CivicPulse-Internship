

\# CivicPulse – VUVL Service Analytics

\## Technical Design Document



\### 1. Project Overview



CivicPulse is a service analytics solution developed for the simulated Vidarbha Urja Vitaran Limited (VUVL) use case.



The solution processes monthly electricity complaint docket files, validates records, calculates operational metrics, and presents service performance through a Streamlit dashboard.



\### 2. Objectives



\- Process 12 monthly complaint files from November 2025 to October 2026.

\- Validate and clean complaint records.

\- Maintain accepted and set-aside records.

\- Calculate complaint, closure, backlog, and restoration metrics.

\- Support daily and monthly operational reporting.

\- Provide dashboard visualizations and downloadable data.



\### 3. Technology Stack



| Component | Technology |

|---|---|

| Programming language | Python |

| Data processing | Pandas, Polars |

| Data validation | Pandera |

| Database | DuckDB |

| Dashboard | Streamlit |

| Query language | SQL |

| Testing | Pytest |

| Version control | Git and GitHub |

| CI | GitHub Actions |



\### 4. Solution Architecture



The solution follows this processing flow:



1\. Monthly CSV source files are received.

2\. The preparation pipeline processes and cleans the data.

3\. Validation rules identify accepted and invalid records.

4\. Accepted records are stored in Parquet and DuckDB, depending on the workflow.

5\. SQL queries calculate operational metrics.

6\. The Streamlit dashboard displays KPIs, trends, and analytical tables.

7\. Findings are documented in the final report.



\### 5. Data Processing and Validation



The monthly loader processes each source file and records:

\- Rows read.

\- Rows loaded.

\- Rows set aside.

\- Rejection reasons.

\- Load status.



The validation process checks:

\- Closed complaints must have a closure timestamp.

\- Closure timestamps cannot precede logged timestamps.

\- Open and in-progress complaints may have missing closure timestamps.

\- Duplicate docket records are identified.

\- Personal name and contact fields are excluded from the analytical warehouse.



\### 6. Data Model and Reporting



The solution uses complaint-level records with reporting dimensions including:

\- Reporting date and month.

\- Complaint nature.

\- Subdivision.

\- Complaint status.

\- Feeder, where available.

\- Restoration duration.



SQL reporting includes:

\- Daily complaint and closure metrics.

\- Daily end-of-day backlog.

\- Backlog age bands.

\- Daily reporting by nature and subdivision.

\- Monthly operational statements.



\### 7. Dashboard Design



The Streamlit dashboard provides:

\- Complaint volume and operational KPIs.

\- Complaint status distribution.

\- Monthly trends.

\- Daily logged and closed complaint trends.

\- Backlog trends and age analysis.

\- Subdivision and complaint-nature analysis.

\- Detailed reporting tables and CSV downloads.



\### 8. Testing and Quality Assurance



Testing is performed using Pytest.



Completed verification includes:

\- Existing automated test suite.

\- Daily backlog metric tests.

\- Daily dimension reporting tests.

\- Monthly operational statement tests.

\- All 12 monthly source-file load verification.

\- April 2026 versus October 2026 statement immutability check.

\- November 2025 repeat-load idempotency check.

\- GitHub Actions CI verification.



\### 9. Data Quality and Known Limitations



The 12 source files contain 36,518 raw rows.



The all-month loader verification reported:

\- 34,863 accepted rows.

\- 1,655 set-aside rows.



The following require client clarification:

\- Confirmation that CLOSED\_AT represents actual restoration time.

\- Missing feeder assignment for event grouping.

\- Definition of event restoration based on "most dockets closed".

\- Official urban/rural subdivision classification.

\- Applicable agricultural consumer restoration standard.

\- August 2026 source-file format difference.



The planned shutdown register and official monthly report format were not available in the local source folder during verification.



\### 10. Security and Data Handling



\- Original source files are preserved.

\- Personal names and contact information are excluded from the analytical warehouse.

\- Set-aside records are retained for audit and review.

\- Missing subdivision values are retained as Unallocated.

\- Unconfirmed business rules are not assumed.



\### 11. Conclusion



CivicPulse provides a repeatable data-processing and service analytics workflow for the VUVL complaint dataset.



The monthly ingestion checks, repeat-load test, reporting tests, and CI checks have passed. Final BRD compliance remains subject to resolution of the documented client questions and completion of the remaining acceptance checks.




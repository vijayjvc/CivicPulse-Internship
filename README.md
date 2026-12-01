# CivicPulse – Internship Prototype

## Included
- `cleaned_dockets_privacy_safe.csv`: analytical docket extract; consumer names and phone numbers removed.
- `monthly_summary.csv`, `complaint_category_summary.csv`, `subdivision_summary.csv`: summary tables.
- `data_quality_audit.csv`: row counts and quality observations.
- `app.py`: Streamlit dashboard prototype.

## Run
Install Python 3.11+ and packages:
`pip install streamlit pandas`
Place `app.py` and `cleaned_dockets_privacy_safe.csv` in the same folder, then run:
`streamlit run app.py`

## Important limitations (must be resolved before client-grade acceptance)
1. The BRD states 36,518 source rows; all 12 files total 36,518.
2. Duplicate docket IDs are collapsed using first occurrence for this prototype. Review duplicate groups before production because some repeated IDs may have differing attributes.
3. Urban/rural subdivision mapping is not present in the supplied materials. Therefore SLA compliance cannot be responsibly calculated.
4. Planned-shutdown list is not included in the uploaded archive.
5. About half of no-supply records have blank feeder codes; the BRD says the client must decide how these are assigned to events.
6. The BRD identifies closure time as a potentially unreliable proxy for restoration time; confirm with client.
7. The August 2026 export is flagged in the BRD as structurally different and requires IT confirmation before production load.
8. No consumer names or phone numbers are included in the analytical export or dashboard.

This is an internship prototype and an initial analysis, not a signed-off regulatory statement.

# CivicPulse Week 4 – final working package

## Contents
- `report/findings.md` – editable findings report draft.
- `report/change_request.md` – storm-day reporting change request, pending client clarification.
- `sql/week4_findings_queries.sql` – DuckDB queries for number-to-source traceability.

## Install into the project
Copy the `report` and `sql` folders into the root of `CivicPulse_Internship_Submission`, merging with existing folders if present.

Expected paths:
- `report/findings.md`
- `report/change_request.md`
- `sql/week4_findings_queries.sql`

## Verify SQL
From the project root, run the SQL using DuckDB (Python example):
```powershell
python -c "import duckdb; c=duckdb.connect(); print(c.execute(\"SELECT COUNT(*) FROM read_parquet('data/clean/validated_dockets.parquet')\").fetchone())"
```
To execute the complete script, use DuckDB's CLI if installed, or execute statements from Python. Confirm each output matches the findings report before final submission.

## Important limits
- The Resources section in the portal showed that programme resources are locked. This draft follows the visible Week 4 requirements and should be aligned to the official template if it becomes available.
- Do not claim rural-vs-urban SLA performance without verified area classification and approved thresholds.
- Do not implement storm-day exclusions until the client confirms the effective date, declaration source, geography, time window and scope.
- The assistant cannot push files to your local Git repository or submit them to the internship portal. Follow the Git commands in the chat after reviewing the files.

# CivicPulse – VUVL Service Analytics
## Week 4 Findings Report

**Analysis period:** November 2025–October 2026  
**Analytical source:** `data/clean/validated_dockets.parquet`  
**Prepared for:** Prakash Deshmukh, Chief Engineer, Consumer Services, Vidarbha Urja Vitaran Limited (VUVL)

---

## 1. Answer to the client's question

The available docket data does **not currently establish whether rural consumers wait longer than the applicable restoration standard, or which rural locations are affected**, because a verified rural/urban classification for all subdivisions is not available.

The Business Requirements Document (BRD) specifies category- and area-specific restoration thresholds. For NO SUPPLY complaints, the standard is 4 hours for urban consumers and 24 hours for rural consumers. Other category thresholds are specified in the supplied targets file. However, without an approved subdivision-level rural/urban mapping, these thresholds cannot be reliably applied to the docket records to calculate rural SLA compliance.

The data does identify operational priorities: Dharampeth has the largest eligible outstanding backlog (226), Umred has the highest subdivision median closure duration (24.515 hours), and Saoner has the highest 90th-percentile duration (166.801 hours). These are investigation priorities, not evidence of rural-versus-urban SLA non-compliance.

## 2. Executive summary

The validated dataset contains **35,147** records. Applying the existing eligibility flag retains **30,428** records (86.57%) for analysis and excludes **4,719** records.

Among eligible records, **27,864** are CLOSED, **1,574** are OPEN and **990** are IN PROGRESS. The outstanding backlog is therefore **2,564** records (OPEN plus IN PROGRESS), the closure rate is **91.57%**, and the outstanding rate is **8.43%**.

The largest complaint category is **NO SUPPLY**, with **22,027** records (72.39% of eligible complaints) and **1,825** outstanding records (71.18% of the eligible backlog).

**July 2026** is the peak month in the supplied series, with **4,928** eligible complaints and **371** outstanding complaints. Its monthly median restoration duration is **16.830 hours**.

Backlog volume and restoration duration identify different operational priorities. Dharampeth has the highest outstanding count (**226**), while Umred has the highest subdivision median (**24.515 hours**) and Saoner has the highest P90 (**166.801 hours**). These statistics describe eligible closed complaints with valid `restore_hours`; they do not by themselves establish regulatory breaches.

## 3. Scope and methodology

- The analysis uses the validated Parquet dataset at `data/clean/validated_dockets.parquet`.
- Eligibility is determined by the existing `eligible` field. The report does not independently redefine eligibility.
- Outstanding complaints are defined as eligible records with status `OPEN` or `IN PROGRESS`.
- Closure rate is eligible CLOSED records divided by all eligible records.
- Restoration-duration summaries use eligible CLOSED records with non-null, non-negative `restore_hours`.
- Monthly and category totals are based on eligible records.
- The supplied monthly, category and subdivision aggregations each reconcile to **30,428** eligible records and **2,564** outstanding records.
- Reproducible DuckDB SQL is provided in `sql/week4_findings_queries.sql`. Run it from the project root against the validated Parquet file to reproduce the principal tables and checks.

## 4. Overall complaint profile

| Measure | Result |
|---|---:|
| Validated records | 35,147 |
| Eligible records | 30,428 |
| Excluded records | 4,719 |
| Eligible CLOSED | 27,864 |
| Eligible OPEN | 1,574 |
| Eligible IN PROGRESS | 990 |
| Eligible outstanding (OPEN + IN PROGRESS) | 2,564 |
| Closure rate | 91.57% |
| Outstanding rate | 8.43% |

The validated dataset contains 52 test records and 4,667 out-of-scope records among the excluded population. The preceding validation run quarantined 303 invalid-close records before producing the validated dataset; the `invalid_close` flag count in the validated dataset is zero.

## 5. Monthly trend findings

| Month | Eligible total | CLOSED | Outstanding | Median restore (hours) |
|---|---:|---:|---:|---:|
| 2025-11 | 1,878 | 1,701 | 177 | 9.370 |
| 2025-12 | 1,752 | 1,594 | 158 | 8.340 |
| 2026-01 | 1,910 | 1,731 | 179 | 8.310 |
| 2026-02 | 1,785 | 1,606 | 179 | 7.920 |
| 2026-03 | 1,891 | 1,699 | 192 | 9.150 |
| 2026-04 | 1,810 | 1,650 | 160 | 8.010 |
| 2026-05 | 2,178 | 1,985 | 193 | 7.580 |
| 2026-06 | 3,224 | 2,974 | 250 | 9.220 |
| 2026-07 | 4,928 | 4,557 | 371 | 16.830 |
| 2026-08 | 4,097 | 3,803 | 294 | 9.550 |
| 2026-09 | 3,173 | 2,918 | 255 | 12.005 |
| 2026-10 | 1,802 | 1,646 | 156 | 8.895 |

July 2026 has the highest complaint volume and outstanding count in the supplied monthly series. Its median restoration duration is also the highest monthly median shown. The available aggregates identify the peak but do not establish its cause.

## 6. Complaint-category findings

| Category | Eligible total | Outstanding | Share of eligible |
|---|---:|---:|---:|
| NO SUPPLY | 22,027 | 1,825 | 72.39% |
| VOLTAGE | 3,488 | 308 | 11.46% |
| METER | 2,307 | 199 | 7.58% |
| TRANSFORMER | 1,136 | 105 | 3.73% |
| LINE SNAPPED | 848 | 77 | 2.79% |
| STREET LIGHT | 622 | 50 | 2.04% |

The six categories returned by the supplied aggregation sum to the full eligible population. NO SUPPLY represents 72.39% of eligible complaints and 71.18% of the outstanding backlog, making it the largest workload category for focused review.

## 7. Subdivision findings

| Subdivision | Eligible total | CLOSED | Outstanding | Median restore (hours) | P90 restore (hours) |
|---|---:|---:|---:|---:|---:|
| DHARAMPETH | 2,434 | 2,208 | 226 | 5.250 | 49.124 |
| NANDANVAN | 2,150 | 1,950 | 200 | 5.465 | 42.165 |
| UMRED | 2,433 | 2,234 | 199 | 24.515 | 135.425 |
| SITABULDI | 2,101 | 1,903 | 198 | 5.050 | 45.150 |
| BUTIBORI | 2,886 | 2,692 | 194 | 15.850 | 44.790 |
| MAHAL | 1,945 | 1,767 | 178 | 4.930 | 39.630 |
| TRIMURTI NAGAR | 2,118 | 1,943 | 175 | 6.450 | 32.920 |
| KATOL | 2,121 | 1,954 | 167 | 21.070 | 125.561 |
| MANEWADA | 1,600 | 1,434 | 166 | 5.180 | 47.755 |
| HINGNA | 2,110 | 1,946 | 164 | 20.170 | 129.405 |
| GANDHIBAGH | 2,017 | 1,855 | 162 | 5.300 | 41.288 |
| SADAR | 1,992 | 1,833 | 159 | 5.020 | 41.024 |
| SAONER | 1,786 | 1,648 | 138 | 18.120 | 166.801 |
| KAMPTEE | 1,500 | 1,367 | 133 | 13.450 | 115.672 |
| UNALLOCATED | 1,235 | 1,130 | 105 | 9.860 | 58.440 |

The five highest-backlog subdivisions—Dharampeth, Nandanvan, Umred, Sitabuldi and Butibori—account for **1,017** outstanding complaints (39.66% of the total eligible backlog).

Umred, Katol and Hingna have the highest subdivision median restoration durations. Saoner has the highest P90, indicating a long upper tail among closed complaints.

These figures are based on subdivision-level aggregates and should not be interpreted as rural-versus-urban comparisons.

## 8. Data quality, limitations and interpretation

- **Feeder completeness:** 23,975 of 35,147 validated records have blank feeder values (68.21%). This limits dependable feeder-level attribution.
- **Unallocated geography:** 1,235 eligible records are labelled `UNALLOCATED`; improve subdivision assignment before using location-based results for resource allocation.
- **Rural/urban classification:** A verified subdivision-level rural/urban mapping is not available, and three mixed subdivisions remain unresolved. Rural-versus-urban SLA comparisons cannot yet be calculated.
- **Applicable restoration standards:** The BRD specifies category- and area-specific thresholds. NO SUPPLY has a standard of 4 hours urban and 24 hours rural; other category thresholds are specified in the supplied targets file. Confirm the targets-file mapping and obtain approved subdivision classifications before publishing compliance percentages or identifying SLA breaches.
- **Restoration-time definition:** The dashboard and report use `restore_hours` as the available restoration-duration measure. The client/BRD must confirm that the source timestamps and derived duration represent actual restoration time. Until confirmed, these should be treated as provisional closure-duration measures.
- **Planned shutdowns:** The planned-shutdown register was not available in the supplied analysis. Planned-shutdown dockets have not been separately identified or excluded.
- **Storm-day reporting change:** A client update says complaints during declared storm days must be reported separately and not counted against the standard from January. The effective year, declaration authority, event dates, affected geography, and precise treatment of the standard must be confirmed. Existing records have not been reclassified as storm-day complaints in this analysis.

## 9. Recommendations

1. **Target backlog reviews:** Introduce aging-based reviews in Dharampeth, Nandanvan, Umred, Sitabuldi and Butibori, which together account for 39.66% of the eligible outstanding backlog. Track movement by age band and complaint category.
2. **Investigate long restoration durations:** Review the longest-duration cases in Umred, Katol and Hingna, and examine Saoner's high P90. Investigate the July 2026 peak without assuming a cause from aggregate data alone.
3. **Improve data governance and exception reporting:** Reduce blank feeder values, resolve the 1,235 `UNALLOCATED` eligible records, establish a verified rural/urban mapping and approved standard table, and implement a separately reported storm-day classification after client confirmation.

## 10. Number-to-source traceability

| Reported measure | Source / reproducible query |
|---|---|
| Validated, eligible and excluded totals | SQL section 1 |
| Test, out-of-scope, invalid-close and blank-feeder counts | SQL section 2 |
| Status counts, outstanding and closure rates | SQL section 3 |
| Monthly totals, closed, outstanding and median duration | SQL section 4 |
| Complaint category totals and outstanding | SQL section 5 |
| Subdivision totals, status and restoration percentiles | SQL section 6 |
| Restoration-observation completeness | SQL section 7 |
| Reconciliation checks | SQL section 8 |
| Dashboard KPI display | `app.py` reading `data/clean/validated_dockets.parquet`; centralized calculations in `pipeline/measures.py` |

**Reporting note:** This report presents operational findings from the supplied validated dataset. Restoration-duration values are provisional until the client confirms the restoration timestamp definition. Rural-versus-urban SLA conclusions require approved subdivision classifications and application of the supplied category-specific targets.

**Reporting note:** This report presents operational findings from the supplied validated dataset. Restoration-duration values are provisional until the client confirms the restoration timestamp definition. Rural-versus-urban SLA conclusions require approved subdivision classifications and application of the supplied category-specific targets.



\# CivicPulse – VUVL Service Analytics

\## Technical and Business Decision Log



| ID | Area | Decision | Reason / Evidence | Status |

|---|---|---|---|---|

| D01 | Source data | Preserve original monthly CSV files without modification. | Maintain source-data integrity and traceability. | Implemented |

| D02 | Data validation | Separate accepted and rejected records. | Maintain data quality and auditability. | Implemented |

| D03 | Duplicate handling | Identify duplicate docket numbers during monthly loading. | Avoid duplicate records within a source file. | Implemented |

| D04 | Privacy | Exclude consumer names and contact fields from the analytical warehouse. | Reduce exposure of personal information. | Implemented |

| D05 | Missing subdivision | Retain missing subdivision values as UNALLOCATED. | Avoid silently dropping records. | Implemented |

| D06 | Analytical storage | Use Parquet for validated analytical data and DuckDB for monthly loading and SQL reporting workflows. | Support analytical processing and repeatable queries. | Implemented |

| D07 | Reporting | Calculate daily complaint, closure, backlog, and age-band metrics. | Support operational monitoring. | Implemented |

| D08 | Monthly reporting | Build monthly operational statements by complaint nature and subdivision. | Support monthly reporting requirements. | Implemented |

| D09 | Repeat loading | Replace records for the same source file during reload rather than append duplicates. | Support repeatable monthly ingestion. | Tested |

| D10 | Statement immutability | Compare April 2026 statement before and after loading October 2026. | Verify historical statement stability in the monthly warehouse. | Tested |

| D11 | Restoration timestamp | Do not assume CLOSED\_AT is the actual restoration timestamp until confirmed. | Client clarification required. | Open |

| D12 | Event grouping | Do not invent feeder assignments for records with missing feeder values. | Client clarification required. | Open |

| D13 | Event restoration | Do not define "most dockets closed" without an agreed threshold. | Client clarification required. | Open |

| D14 | Urban/rural mapping | Do not assume classifications for mixed subdivisions. | Official mapping required. | Open |

| D15 | Agricultural consumers | Keep the applicable restoration standard pending confirmation. | Client clarification required. | Open |

| D16 | August source format | Record the August 2026 format difference for review. | Source-file clarification required. | Open |



\## Verification Evidence



\- All 12 monthly source files processed successfully in an isolated test database.

\- Total raw rows read: 36,518.

\- Total rows loaded: 34,863.

\- Total rows set aside: 1,655.

\- Row reconciliation passed for all 12 files.

\- November 2025 repeat-load test passed.

\- April 2026 versus October 2026 warehouse statement immutability test passed.

\- GitHub Actions CI passed.



\## Outstanding Decisions



The open decisions above require confirmation from the client or project stakeholders before claiming full BRD compliance.




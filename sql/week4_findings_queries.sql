-- CivicPulse Week 4 findings – reproducible DuckDB queries
-- Run from the repository root. Requires DuckDB with read_parquet support.
-- Source: data/clean/validated_dockets.parquet
-- These queries reproduce the reported metrics from the validated dataset.

-- 1. Dataset and eligibility baseline
SELECT
    COUNT(*) AS validated_records,
    COUNT(*) FILTER (WHERE eligible = TRUE) AS eligible_records,
    COUNT(*) FILTER (WHERE eligible = FALSE) AS excluded_records
FROM read_parquet('data/clean/validated_dockets.parquet');

-- 2. Eligibility exclusions and quality flags
SELECT
    COUNT(*) FILTER (WHERE is_test = TRUE) AS test_records,
    COUNT(*) FILTER (WHERE out_of_scope = TRUE) AS out_of_scope_records,
    COUNT(*) FILTER (WHERE invalid_close = TRUE) AS invalid_close_flags,
    COUNT(*) FILTER (WHERE feeder_blank = TRUE) AS feeder_blank_records
FROM read_parquet('data/clean/validated_dockets.parquet');

-- 3. Eligible status counts and closure/backlog rates
WITH eligible_rows AS (
    SELECT UPPER(TRIM(status)) AS status
    FROM read_parquet('data/clean/validated_dockets.parquet')
    WHERE eligible = TRUE
),
counts AS (
    SELECT
        COUNT(*) AS eligible_total,
        COUNT(*) FILTER (WHERE status = 'CLOSED') AS closed_count,
        COUNT(*) FILTER (WHERE status = 'OPEN') AS open_count,
        COUNT(*) FILTER (WHERE status = 'IN PROGRESS') AS in_progress_count
    FROM eligible_rows
)
SELECT *,
       open_count + in_progress_count AS outstanding_count,
       ROUND(100.0 * closed_count / NULLIF(eligible_total, 0), 2) AS closure_rate_pct,
       ROUND(100.0 * (open_count + in_progress_count) / NULLIF(eligible_total, 0), 2) AS outstanding_rate_pct
FROM counts;

-- 4. Monthly eligible totals, statuses and median restoration duration
SELECT
    month,
    COUNT(*) AS total,
    COUNT(*) FILTER (WHERE UPPER(TRIM(status)) = 'CLOSED') AS closed,
    COUNT(*) FILTER (WHERE UPPER(TRIM(status)) IN ('OPEN', 'IN PROGRESS')) AS outstanding,
    ROUND(MEDIAN(restore_hours) FILTER (
        WHERE UPPER(TRIM(status)) = 'CLOSED'
          AND restore_hours IS NOT NULL
          AND restore_hours >= 0
    ), 3) AS median_restore_hours
FROM read_parquet('data/clean/validated_dockets.parquet')
WHERE eligible = TRUE
GROUP BY month
ORDER BY month;

-- 5. Complaint-category totals and outstanding counts
SELECT
    nature,
    COUNT(*) AS total,
    COUNT(*) FILTER (WHERE UPPER(TRIM(status)) IN ('OPEN', 'IN PROGRESS')) AS outstanding,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS share_of_eligible_pct
FROM read_parquet('data/clean/validated_dockets.parquet')
WHERE eligible = TRUE
GROUP BY nature
ORDER BY total DESC;

-- 6. Subdivision totals, backlog, median and P90 restoration duration
SELECT
    subdivision,
    COUNT(*) AS total,
    COUNT(*) FILTER (WHERE UPPER(TRIM(status)) = 'CLOSED') AS closed,
    COUNT(*) FILTER (WHERE UPPER(TRIM(status)) IN ('OPEN', 'IN PROGRESS')) AS outstanding,
    COUNT(*) FILTER (
        WHERE UPPER(TRIM(status)) = 'CLOSED'
          AND restore_hours IS NOT NULL
          AND restore_hours >= 0
    ) AS valid_restore_count,
    ROUND(MEDIAN(restore_hours) FILTER (
        WHERE UPPER(TRIM(status)) = 'CLOSED'
          AND restore_hours IS NOT NULL
          AND restore_hours >= 0
    ), 3) AS median_restore_hours,
    ROUND(QUANTILE_CONT(restore_hours, 0.90) FILTER (
        WHERE UPPER(TRIM(status)) = 'CLOSED'
          AND restore_hours IS NOT NULL
          AND restore_hours >= 0
    ), 3) AS p90_restore_hours
FROM read_parquet('data/clean/validated_dockets.parquet')
WHERE eligible = TRUE
GROUP BY subdivision
ORDER BY outstanding DESC;

-- 7. Restoration-observation completeness by subdivision
SELECT
    COUNT(*) FILTER (
        WHERE eligible = TRUE AND UPPER(TRIM(status)) = 'CLOSED'
    ) AS eligible_closed,
    COUNT(*) FILTER (
        WHERE eligible = TRUE
          AND UPPER(TRIM(status)) = 'CLOSED'
          AND restore_hours IS NOT NULL
          AND restore_hours >= 0
    ) AS eligible_closed_with_valid_restore,
    COUNT(*) FILTER (
        WHERE eligible = TRUE
          AND UPPER(TRIM(status)) = 'CLOSED'
          AND (restore_hours IS NULL OR restore_hours < 0)
    ) AS eligible_closed_missing_or_invalid_restore
FROM read_parquet('data/clean/validated_dockets.parquet');

-- 8. Reconciliation checks (expected result: all differences are zero)
WITH d AS (
    SELECT *
    FROM read_parquet('data/clean/validated_dockets.parquet')
    WHERE eligible = TRUE
),
monthly AS (
    SELECT COUNT(*) AS n,
           COUNT(*) FILTER (WHERE UPPER(TRIM(status)) IN ('OPEN','IN PROGRESS')) AS o
    FROM d
    GROUP BY month
),
category AS (
    SELECT COUNT(*) AS n,
           COUNT(*) FILTER (WHERE UPPER(TRIM(status)) IN ('OPEN','IN PROGRESS')) AS o
    FROM d
    GROUP BY nature
),
subdivision AS (
    SELECT COUNT(*) AS n,
           COUNT(*) FILTER (WHERE UPPER(TRIM(status)) IN ('OPEN','IN PROGRESS')) AS o
    FROM d
    GROUP BY subdivision
),
base AS (
    SELECT COUNT(*) AS n,
           COUNT(*) FILTER (WHERE UPPER(TRIM(status)) IN ('OPEN','IN PROGRESS')) AS o
    FROM d
)
SELECT
    (SELECT n FROM base) - (SELECT SUM(n) FROM monthly) AS monthly_total_difference,
    (SELECT o FROM base) - (SELECT SUM(o) FROM monthly) AS monthly_outstanding_difference,
    (SELECT n FROM base) - (SELECT SUM(n) FROM category) AS category_total_difference,
    (SELECT o FROM base) - (SELECT SUM(o) FROM category) AS category_outstanding_difference,
    (SELECT n FROM base) - (SELECT SUM(n) FROM subdivision) AS subdivision_total_difference,
    (SELECT o FROM base) - (SELECT SUM(o) FROM subdivision) AS subdivision_outstanding_difference;

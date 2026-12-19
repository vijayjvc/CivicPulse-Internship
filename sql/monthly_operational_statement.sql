
-- CivicPulse: Monthly Operational Statement
-- Source: validated_dockets.parquet
-- Measures are grouped by the month the docket was logged.
-- Pending is calculated as of the end of that reporting month.
-- Regulatory within-standard and late measures are intentionally
-- excluded until approved targets and area classifications are available.

CREATE OR REPLACE TABLE monthly_operational_statement AS

WITH eligible_data AS (
    SELECT
        DOCKET_NO,
        CAST(logged_at AS DATE) AS logged_date,
        CAST(closed_at AS DATE) AS closed_date,
        DATE_TRUNC('month', logged_at)::DATE AS reporting_month,
        COALESCE(nature, 'UNKNOWN') AS nature,
        COALESCE(subdivision, 'UNALLOCATED') AS subdivision,
        UPPER(TRIM(status)) AS status
    FROM read_parquet(
        'data/clean/validated_dockets.parquet'
    )
    WHERE eligible = TRUE
      AND logged_at IS NOT NULL
),

monthly_summary AS (
    SELECT
        reporting_month,
        nature,
        subdivision,

        COUNT(DOCKET_NO) AS received,

        COUNT(DOCKET_NO) FILTER (
            WHERE status = 'CLOSED'
              AND closed_date IS NOT NULL
              AND closed_date < reporting_month + INTERVAL 1 MONTH
        ) AS closed_by_month_end,

        COUNT(DOCKET_NO) FILTER (
            WHERE closed_date IS NULL
               OR closed_date >= reporting_month + INTERVAL 1 MONTH
        ) AS pending_at_month_end,

        COUNT(DOCKET_NO) FILTER (
            WHERE status = 'CLOSED'
              AND closed_date IS NOT NULL
        ) AS eventually_closed,

        COUNT(DOCKET_NO) FILTER (
            WHERE status IN ('OPEN', 'IN PROGRESS')
        ) AS currently_open_or_in_progress

    FROM eligible_data
    GROUP BY
        reporting_month,
        nature,
        subdivision
)

SELECT
    reporting_month,
    nature,
    subdivision,
    received,
    closed_by_month_end,
    pending_at_month_end,
    eventually_closed,
    currently_open_or_in_progress,

    'NOT ASSESSED - APPROVED TARGETS AND AREA MAPPING REQUIRED'
        AS regulatory_within_standard,

    'NOT ASSESSED - APPROVED TARGETS AND AREA MAPPING REQUIRED'
        AS regulatory_late

FROM monthly_summary
ORDER BY
    reporting_month,
    nature,
    subdivision;

-- CivicPulse: Daily backlog metrics by complaint category and subdivision
-- Reporting period: November 2025 to October 2026
-- Source: data/clean/validated_dockets.parquet

CREATE OR REPLACE TABLE daily_backlog_metrics_by_dimension AS

WITH eligible_data AS (
    SELECT
        DOCKET_NO,
        logged_at,
        closed_at,
        COALESCE(nature, 'UNKNOWN') AS nature,
        COALESCE(subdivision, 'UNALLOCATED') AS subdivision
    FROM read_parquet('data/clean/validated_dockets.parquet')
    WHERE eligible = TRUE
      AND logged_at IS NOT NULL
),

date_range AS (
    SELECT
        DATE '2025-11-01' AS start_date,
        DATE '2026-10-31' AS end_date
),

calendar AS (
    SELECT CAST(generate_series AS DATE) AS report_date
    FROM date_range,
    generate_series(start_date, end_date, INTERVAL 1 DAY)
),

dimensions AS (
    SELECT DISTINCT
        nature,
        subdivision
    FROM eligible_data
),

daily_combinations AS (
    SELECT
        c.report_date,
        d.nature,
        d.subdivision
    FROM calendar c
    CROSS JOIN dimensions d
),

daily_logged AS (
    SELECT
        CAST(logged_at AS DATE) AS report_date,
        nature,
        subdivision,
        COUNT(DOCKET_NO) AS complaints_logged
    FROM eligible_data
    GROUP BY 1, 2, 3
),

daily_closed AS (
    SELECT
        CAST(closed_at AS DATE) AS report_date,
        nature,
        subdivision,
        COUNT(DOCKET_NO) AS complaints_closed
    FROM eligible_data
    WHERE closed_at IS NOT NULL
    GROUP BY 1, 2, 3
),

daily_pending AS (
    SELECT
        c.report_date,
        e.nature,
        e.subdivision,

        COUNT(e.DOCKET_NO) AS pending_end_of_day,

        COUNT(*) FILTER (
            WHERE (
                epoch(c.report_date + INTERVAL 1 DAY)
                - epoch(e.logged_at)
            ) / 3600.0 < 24
        ) AS pending_under_24_hours,

        COUNT(*) FILTER (
            WHERE (
                epoch(c.report_date + INTERVAL 1 DAY)
                - epoch(e.logged_at)
            ) / 3600.0 >= 24
            AND (
                epoch(c.report_date + INTERVAL 1 DAY)
                - epoch(e.logged_at)
            ) / 3600.0 < 72
        ) AS pending_24_to_72_hours,

        COUNT(*) FILTER (
            WHERE (
                epoch(c.report_date + INTERVAL 1 DAY)
                - epoch(e.logged_at)
            ) / 3600.0 >= 72
        ) AS pending_over_72_hours

    FROM calendar c
    JOIN eligible_data e
        ON e.logged_at < c.report_date + INTERVAL 1 DAY
       AND (
            e.closed_at IS NULL
            OR e.closed_at >= c.report_date + INTERVAL 1 DAY
       )
    GROUP BY 1, 2, 3
)

SELECT
    dc.report_date,
    dc.nature,
    dc.subdivision,

    COALESCE(l.complaints_logged, 0) AS complaints_logged,
    COALESCE(cl.complaints_closed, 0) AS complaints_closed,
    COALESCE(p.pending_end_of_day, 0) AS pending_end_of_day,

    COALESCE(p.pending_under_24_hours, 0)
        AS pending_under_24_hours,

    COALESCE(p.pending_24_to_72_hours, 0)
        AS pending_24_to_72_hours,

    COALESCE(p.pending_over_72_hours, 0)
        AS pending_over_72_hours

FROM daily_combinations dc

LEFT JOIN daily_logged l
    ON dc.report_date = l.report_date
   AND dc.nature = l.nature
   AND dc.subdivision = l.subdivision

LEFT JOIN daily_closed cl
    ON dc.report_date = cl.report_date
   AND dc.nature = cl.nature
   AND dc.subdivision = cl.subdivision

LEFT JOIN daily_pending p
    ON dc.report_date = p.report_date
   AND dc.nature = p.nature
   AND dc.subdivision = p.subdivision

ORDER BY
    dc.report_date,
    dc.nature,
    dc.subdivision;
CREATE OR REPLACE TABLE daily_backlog_metrics AS

WITH eligible_data AS (
    SELECT
        DOCKET_NO,
        logged_at,
        closed_at,
        nature,
        subdivision
    FROM read_parquet('data/clean/validated_dockets.parquet')
    WHERE eligible = TRUE
      AND logged_at IS NOT NULL
),

date_range AS (
    SELECT
        MIN(CAST(logged_at AS DATE)) AS start_date,
        MAX(CAST(logged_at AS DATE)) AS end_date
    FROM eligible_data
),

calendar AS (
    SELECT CAST(generate_series AS DATE) AS report_date
    FROM date_range,
    generate_series(start_date, end_date, INTERVAL 1 DAY)
),

daily_logged AS (
    SELECT
        CAST(logged_at AS DATE) AS report_date,
        COUNT(*) AS complaints_logged
    FROM eligible_data
    GROUP BY 1
),

daily_closed AS (
    SELECT
        CAST(closed_at AS DATE) AS report_date,
        COUNT(*) AS complaints_closed
    FROM eligible_data
    WHERE closed_at IS NOT NULL
    GROUP BY 1
),

daily_pending AS (
    SELECT
        c.report_date,
        COUNT(e.DOCKET_NO) AS pending_end_of_day,

        COUNT(*) FILTER (
            WHERE date_diff(
                'hour',
                e.logged_at,
                c.report_date + INTERVAL 1 DAY
            ) < 24
        ) AS pending_under_24_hours,

        COUNT(*) FILTER (
            WHERE date_diff(
                'hour',
                e.logged_at,
                c.report_date + INTERVAL 1 DAY
            ) >= 24
            AND date_diff(
                'hour',
                e.logged_at,
                c.report_date + INTERVAL 1 DAY
            ) < 72
        ) AS pending_24_to_72_hours,

        COUNT(*) FILTER (
            WHERE date_diff(
                'hour',
                e.logged_at,
                c.report_date + INTERVAL 1 DAY
            ) >= 72
        ) AS pending_over_72_hours

    FROM calendar c
    LEFT JOIN eligible_data e
        ON e.logged_at < c.report_date + INTERVAL 1 DAY
       AND (
            e.closed_at IS NULL
            OR e.closed_at >= c.report_date + INTERVAL 1 DAY
       )
    GROUP BY c.report_date
)

SELECT
    c.report_date,
    COALESCE(l.complaints_logged, 0) AS complaints_logged,
    COALESCE(cl.complaints_closed, 0) AS complaints_closed,
    COALESCE(p.pending_end_of_day, 0) AS pending_end_of_day,
    COALESCE(p.pending_under_24_hours, 0) AS pending_under_24_hours,
    COALESCE(p.pending_24_to_72_hours, 0) AS pending_24_to_72_hours,
    COALESCE(p.pending_over_72_hours, 0) AS pending_over_72_hours

FROM calendar c
LEFT JOIN daily_logged l USING (report_date)
LEFT JOIN daily_closed cl USING (report_date)
LEFT JOIN daily_pending p USING (report_date)

ORDER BY c.report_date;

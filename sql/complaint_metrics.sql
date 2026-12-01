
-- 1. Overall complaint count
SELECT
    COUNT(*) AS total_complaints
FROM read_parquet('data/clean/cleaned_dockets.parquet');


-- 2. Eligible complaint count
SELECT
    COUNT(*) AS eligible_complaints
FROM read_parquet('data/clean/cleaned_dockets.parquet')
WHERE eligible = TRUE;


-- 3. Complaint count by status
SELECT
    status,
    COUNT(*) AS complaint_count
FROM read_parquet('data/clean/cleaned_dockets.parquet')
GROUP BY status
ORDER BY complaint_count DESC;


-- 4. Median restoration hours
SELECT
    MEDIAN(restore_hours) AS median_restoration_hours
FROM read_parquet('data/clean/cleaned_dockets.parquet')
WHERE eligible = TRUE
  AND restore_hours IS NOT NULL;

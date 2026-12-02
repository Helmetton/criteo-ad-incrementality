-- Run with analyze.py, which binds the path to the corrected CSV or CSV.GZ.
WITH group_counts AS (
    SELECT
        treatment,
        count(*) AS users,
        count(*) FILTER (WHERE conversion = 1) AS conversions,
        count(*) FILTER (
            WHERE conversion IS NULL OR conversion NOT IN (0, 1)
        ) AS invalid_conversions
    FROM read_csv(
        $dataset,
        header = true,
        delim = ',',
        types = {'treatment': 'TINYINT', 'conversion': 'TINYINT'}
    )
    GROUP BY treatment
)
SELECT
    treatment,
    users,
    conversions,
    conversions::DOUBLE / users AS conversion_rate,
    invalid_conversions
FROM group_counts
ORDER BY treatment;

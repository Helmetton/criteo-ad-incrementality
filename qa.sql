-- Run against the original Criteo v2.1 gzip archive, with $dataset set to its path.
-- Read every column and keep every row. The public schema has no user identifier.
WITH source AS (
    SELECT *
    FROM read_csv(
        $dataset,
        header = true,
        delim = ',',
        columns = {
            'f0': 'DOUBLE', 'f1': 'DOUBLE', 'f2': 'DOUBLE', 'f3': 'DOUBLE',
            'f4': 'DOUBLE', 'f5': 'DOUBLE', 'f6': 'DOUBLE', 'f7': 'DOUBLE',
            'f8': 'DOUBLE', 'f9': 'DOUBLE', 'f10': 'DOUBLE', 'f11': 'DOUBLE',
            'treatment': 'TINYINT', 'conversion': 'TINYINT',
            'visit': 'TINYINT', 'exposure': 'TINYINT'
        }
    )
), profiles AS (
    SELECT *, count(*) AS copies
    FROM source
    GROUP BY ALL
)
SELECT
    sum(copies)::BIGINT AS rows_read,
    count(*) AS distinct_full_rows,
    coalesce(sum(copies - 1), 0)::BIGINT AS extra_identical_rows,
    count(*) FILTER (WHERE copies > 1) AS repeated_full_row_patterns,
    coalesce(sum(copies) FILTER (WHERE treatment IS NULL OR treatment NOT IN (0, 1)), 0)::BIGINT AS invalid_treatment,
    coalesce(sum(copies) FILTER (WHERE conversion IS NULL OR conversion NOT IN (0, 1)), 0)::BIGINT AS invalid_conversion,
    coalesce(sum(copies) FILTER (WHERE visit IS NULL OR visit NOT IN (0, 1)), 0)::BIGINT AS invalid_visit,
    coalesce(sum(copies) FILTER (WHERE exposure IS NULL OR exposure NOT IN (0, 1)), 0)::BIGINT AS invalid_exposure,
    coalesce(sum(copies) FILTER (WHERE exposure = 1 AND treatment = 0), 0)::BIGINT AS exposed_controls,
    coalesce(sum(copies) FILTER (WHERE exposure = 0 AND treatment = 1), 0)::BIGINT AS assigned_without_exposure,
    coalesce(sum(copies) FILTER (WHERE conversion = 1 AND visit = 0), 0)::BIGINT AS conversions_without_recorded_visit,
    coalesce(sum(copies) FILTER (WHERE
        f0 IS NULL OR f1 IS NULL OR f2 IS NULL OR f3 IS NULL OR f4 IS NULL OR f5 IS NULL
        OR f6 IS NULL OR f7 IS NULL OR f8 IS NULL OR f9 IS NULL OR f10 IS NULL OR f11 IS NULL
    ), 0)::BIGINT AS rows_with_null_features,
    sum(copies * treatment)::DOUBLE / sum(copies) AS treatment_share,
    sum(copies * conversion)::DOUBLE / sum(copies) AS conversion_share,
    sum(copies * visit)::DOUBLE / sum(copies) AS visit_share
FROM profiles;

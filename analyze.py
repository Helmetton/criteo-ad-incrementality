"""Analyze the corrected Criteo Uplift Prediction Dataset with DuckDB.

Usage: python analyze.py path/to/criteo-research-uplift-v2.1.csv.gz
Dependency: duckdb. Source: https://ailab.criteo.com/criteo-uplift-prediction-dataset/
"""

import argparse
import json
import math
from pathlib import Path
from statistics import NormalDist

import duckdb


EXPECTED_ROWS = 13_979_592  # Criteo's erratum for the corrected public release
ALPHA = 0.05


def analyze(dataset_path):
    sql = Path(__file__).with_name("analysis.sql").read_text(encoding="utf-8")
    with duckdb.connect() as connection:
        rows = connection.execute(sql, {"dataset": str(dataset_path)}).fetchall()

    if [row[0] for row in rows] != [0, 1] or any(row[4] for row in rows):
        raise ValueError("Expected non-null binary treatment and conversion fields")

    control, treatment = rows
    _, n0, x0, p0, _ = control
    _, n1, x1, p1, _ = treatment
    if n0 + n1 != EXPECTED_ROWS:
        raise ValueError(f"Expected {EXPECTED_ROWS:,} rows from the corrected release")

    pooled = (x1 + x0) / (n1 + n0)
    expected_counts = (n0 * pooled, n0 * (1 - pooled), n1 * pooled, n1 * (1 - pooled))
    if min(*expected_counts, x0, n0 - x0, x1, n1 - x1) < 10:
        raise ValueError("Too few events or non-events for the normal approximation")

    difference = p1 - p0
    pooled_se = math.sqrt(pooled * (1 - pooled) * (1 / n1 + 1 / n0))
    z = difference / pooled_se
    two_sided_p = math.erfc(abs(z) / math.sqrt(2))

    unpooled_se = math.sqrt(p1 * (1 - p1) / n1 + p0 * (1 - p0) / n0)
    margin = NormalDist().inv_cdf(1 - ALPHA / 2) * unpooled_se
    lower = difference - margin
    upper = difference + margin

    return {
        "duckdb_version": duckdb.__version__,
        "users_total": n0 + n1,
        "groups": [
            {
                "treatment": group,
                "users": users,
                "conversions": conversions,
                "conversion_rate": rate,
                "conversion_percent": 100 * rate,
            }
            for group, users, conversions, rate, _ in rows
        ],
        "alpha": ALPHA,
        "z": z,
        "p_value_two_sided": two_sided_p,
        "reject_equal_proportions": two_sided_p < ALPHA,
        "difference_percentage_points": 100 * difference,
        "ci_95_percentage_points": [100 * lower, 100 * upper],
        "difference_per_1000": 1000 * difference,
        "ci_95_per_1000": [1000 * lower, 1000 * upper],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path, help="Corrected Criteo CSV or CSV.GZ")
    args = parser.parse_args()
    print(json.dumps(analyze(args.dataset.resolve(strict=True)), indent=2))


if __name__ == "__main__":
    main()

"""Independent streaming review of the corrected Criteo user-level CSV."""

import argparse
from collections import Counter
import csv
import gzip
import json
import math
from pathlib import Path
from statistics import NormalDist


def count_outcomes(path):
    open_csv = gzip.open if path.suffix.lower() == ".gz" else open
    counts = Counter()
    with open_csv(path, "rt", encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        header = next(reader)
        assignment = header.index("treatment")
        outcome = header.index("conversion")
        width = len(header)
        for row in reader:
            if len(row) != width:
                raise ValueError(f"Unexpected width at CSV line {reader.line_num}")
            counts[row[assignment], row[outcome]] += 1

    if any(arm not in {"0", "1"} or event not in {"0", "1"} for arm, event in counts):
        raise ValueError("Unexpected treatment or conversion values")
    return counts


def summarize(counts):
    cells = [[counts[arm, event] for event in ("0", "1")] for arm in ("0", "1")]
    arm_sizes = [sum(row) for row in cells]
    column_sizes = [sum(column) for column in zip(*cells)]
    total = sum(arm_sizes)
    rates = [row[1] / size for row, size in zip(cells, arm_sizes)]
    difference = rates[1] - rates[0]

    # Pearson's 2×2 statistic without a continuity correction has 1 degree of freedom.
    expected = [[size * column / total for column in column_sizes] for size in arm_sizes]
    chi_square = sum(
        (observed_count - expected_count) ** 2 / expected_count
        for observed_row, expected_row in zip(cells, expected)
        for observed_count, expected_count in zip(observed_row, expected_row)
    )
    p_value = math.erfc(math.sqrt(chi_square / 2))

    # Independent Bernoulli variances estimated separately within assignment arms.
    variance = sum(rate * (1 - rate) / size for rate, size in zip(rates, arm_sizes))
    margin = NormalDist().inv_cdf(0.975) * math.sqrt(variance)
    interval = (difference - margin, difference + margin)
    return {
        "rows": total,
        "groups": [
            {"treatment": index, "users": size, "conversions": row[1], "rate": rate}
            for index, (row, size, rate) in enumerate(zip(cells, arm_sizes, rates))
        ],
        "chi_square_1df": chi_square,
        "minimum_expected_cell": min(map(min, expected)),
        "p_value": p_value,
        "difference_percentage_points": 100 * difference,
        "interval_percentage_points": [100 * bound for bound in interval],
        "difference_per_1000": 1000 * difference,
        "interval_per_1000": [1000 * bound for bound in interval],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="The complete corrected CSV or CSV.GZ")
    args = parser.parse_args()
    print(json.dumps(summarize(count_outcomes(args.source)), indent=2))

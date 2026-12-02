"""Evaluate the illustrative financial scenario using the DuckDB analysis JSON."""

import argparse
import json
from pathlib import Path


def calculate_scenario(difference_per_1000):
    users = 100_000
    ad_spend = 3_000
    revenue_per_purchase = 50
    contribution_per_purchase = 20

    incremental_purchases = difference_per_1000 * users / 1_000
    incremental_revenue = incremental_purchases * revenue_per_purchase
    contribution_before_ads = incremental_purchases * contribution_per_purchase
    break_even_purchases = ad_spend / contribution_per_purchase

    return {
        "users": users,
        "ad_spend_usd": ad_spend,
        "revenue_per_purchase_usd": revenue_per_purchase,
        "contribution_per_purchase_before_ads_usd": contribution_per_purchase,
        "input_difference_per_1000": difference_per_1000,
        "incremental_purchases": incremental_purchases,
        "incremental_revenue_usd": incremental_revenue,
        "iroas": incremental_revenue / ad_spend,
        "contribution_before_ads_usd": contribution_before_ads,
        "net_incremental_contribution_usd": contribution_before_ads - ad_spend,
        "break_even_purchases": break_even_purchases,
        "break_even_difference_per_1000": break_even_purchases / users * 1_000,
        "break_even_iroas": revenue_per_purchase / contribution_per_purchase,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("analysis_json", type=Path, help="JSON output from analyze.py")
    args = parser.parse_args()
    analysis = json.loads(args.analysis_json.read_text(encoding="utf-8-sig"))
    print(json.dumps(calculate_scenario(analysis["difference_per_1000"]), indent=2))


if __name__ == "__main__":
    main()

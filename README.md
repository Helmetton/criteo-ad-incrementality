# Criteo Ad Incrementality

**Is the conversion lift large enough for advertising to pay for itself?**

The corrected Criteo public sample shows **1.152 more conversions per 1,000 users** assigned to advertising. In the illustrative scenario below, that difference yields **1.92× iROAS** and **−$696.25 in incremental contribution after ad spend**. Campaign profitability requires cost and margin data, which the public dataset does not contain.

## Observed conversion lift

DuckDB aggregates all 13,979,592 rows of Criteo Uplift v2.1 by original assignment. Each group’s conversion rate is the number of users with `conversion = 1` divided by everyone assigned to that group, irrespective of actual ad exposure.

| Assignment | Users | Users with a conversion | Conversion rate |
| --- | ---: | ---: | ---: |
| Advertising (`treatment = 1`) | 11,882,655 | 36,711 | 0.308946% |
| Control (`treatment = 0`) | 2,096,937 | 4,063 | 0.193759% |

The difference (advertising minus control) is **+1.152 conversions per 1,000 users** (95% CI **+1.085 to +1.219**), or **+0.115187 percentage points** (95% CI **+0.108451 to +0.121924**). A two-sided pooled two-proportion z-test rejects equal conversion rates at α = 0.05 (*z* = 28.517, *p* = 7.3083 × 10⁻¹⁷⁹). The large expected cell counts support the normal approximation. The 95% Wald interval uses separate group variances and assumes independent records.

![Advertising minus control was +1.152 conversions per 1,000 users. The 95% confidence interval ranges from +1.085 to +1.219 and lies above the zero reference line.](figures/conversion-difference.png)

Criteo pooled several randomized tests, standardized the treatment share across tests, and subsampled negative outcomes non-uniformly. The public sample cannot recover the original campaign effect. It contains neither revenue nor ad spend. The public fields also lack test identifiers, so the interval cannot account for possible within-test dependence. [Criteo AI Lab release and erratum](https://ailab.criteo.com/criteo-uplift-prediction-dataset/) · [Dataset methods, Diemert et al. (2021)](https://arxiv.org/abs/2111.10106)

## Illustrative financial scenario

Assume 100,000 users, $3,000 in ad spend, and one additional purchase per additional conversion. Each additional purchase brings $50 in revenue and $20 in contribution before advertising. The scenario uses the unrounded public-sample rate difference as a hypothetical input.

| Metric | Calculation | Result |
| --- | --- | ---: |
| Expected additional purchases | 100,000 × unrounded rate difference | 115.19 |
| Incremental revenue | Expected purchases × $50 | $5,759.37 |
| Incremental return on ad spend (iROAS) | Incremental revenue ÷ ad spend | 1.92× |
| Incremental contribution before ads | Expected purchases × $20 | $2,303.75 |
| Incremental contribution after ads | Contribution before ads − $3,000 | **−$696.25** |
| Break-even threshold | $3,000 ÷ $20 per purchase | **150 purchases** |

Break-even requires **1.500 additional purchases per 1,000 users**, equivalent to **2.50× iROAS** at the assumed 40% contribution margin. Revenue exceeds ad spend, which puts iROAS above 1×. Only $20 of each $50 purchase contributes toward covering ad spend, so $2,303.75 of contribution falls short of $3,000.

## Reproduce the analysis

Use Python 3.12 and `curl`. The corrected Criteo v2.1 gzip is about 311 MB and can be read directly by DuckDB. Criteo distributes the data under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Download it from [Criteo’s dataset repository](https://huggingface.co/datasets/criteo/criteo-uplift/blob/main/criteo-research-uplift-v2.1.csv.gz).

```bash
git clone https://github.com/Helmetton/criteo-ad-incrementality.git
cd criteo-ad-incrementality
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
curl -fL -o criteo-research-uplift-v2.1.csv.gz https://huggingface.co/datasets/criteo/criteo-uplift/resolve/main/criteo-research-uplift-v2.1.csv.gz
python analyze.py criteo-research-uplift-v2.1.csv.gz > analysis-results.json
python scenario.py analysis-results.json
```

On Windows PowerShell, use `curl.exe`, omit the activation line, and use `& .\.venv\Scripts\python.exe` for the commands after `python -m venv .venv`.

Criteo’s published SHA-256 for the gzip is `2716e1bf0fd157a93b5bf86924d9088419dfbac2022c6cd90030220634f616dc`. Check it with `sha256sum criteo-research-uplift-v2.1.csv.gz` or PowerShell’s `Get-FileHash criteo-research-uplift-v2.1.csv.gz -Algorithm SHA256`.

## Verification

- `data_qa` matched the archive’s SHA-256, checked all rows and binary fields in DuckDB, and reconciled the published sample totals. [Audit SQL](qa.sql)
- `statistician` aggregated conversion counts by original assignment and computed the difference, z-test, and confidence interval. [Analysis SQL](analysis.sql) · [Statistical calculations](analyze.py)
- `reviewer` streamed the raw CSV independently and used a Pearson χ² test before comparing results. The counts and estimates matched, with only floating-point rounding in the p-value. The reviewer also independently checked the [financial arithmetic](scenario.py) and the interpretation before publication. [Independent A/B check](review.py)

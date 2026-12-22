# Findings

Measured results from the daily pipeline. Prices are real SPY closes from yFinance; the numbers below are copied from the files
named under each finding.

## Can a free GitHub Actions schedule run a daily data pipeline reliably?

**How it was tested.** `daily_insights.py` runs on a daily cron in GitHub Actions, fetches 60 days of prices with up to three
retries on a network or rate-limit error, and commits a chart and a report for each new trading day.

| Scheduled runs since 2026-06-19 | Succeeded | As of |
|---|---|---|
| 124 | 124 | 2026-10-20 |

**Decision.** The pipeline stays on the free Actions schedule with no server. Retries (`test_fetch_retries_a_transient_failure`),
skipping days that bring no new close (`test_a_trading_day_already_recorded_is_skipped`) and dropping rows without a valid price
(`test_missing_prices_never_reach_the_report`) keep a bad fetch from producing a wrong report.

**Source.** `README.md` (run count), `tests/test_daily_insights.py`, `insights/history.md`.

**Skills shown.** GitHub Actions (cron), Python, yFinance, pandas, pytest.

## What does a rolling Z-score flag on real market data?

**How it was tested.** Each daily return is compared with its 20-day mean; a return more than 2 standard deviations away is flagged
with its Z-score. The report for 2026-06-15 lists the anomalies in its 60-day window.

| Date | Daily return | Z-score |
|---|---|---|
| 2026-06-05 | -2.58% | 3.17 |
| 2026-05-15 | -1.2% | 2.08 |

**Conclusion.** The detector separates an ordinary move from a real outlier: the -2.58% day is more than 3 standard deviations out,
and a test (`test_a_spike_is_flagged_and_a_flat_series_is_not`) checks that a spike is flagged and a flat series is not. When the
latest trading day is itself an anomaly, the job emails an alert with the close, the return, the Z-score and the report link.

**Source.** `insights/reports/2026-06-15-report.md`, `tests/test_daily_insights.py`.

**Skills shown.** pandas rolling statistics, NumPy, Matplotlib, SMTP alerting, pytest.

## How often does the 2-standard-deviation rule fire over five years of real prices?

**How it was tested.** `analysis/tail_check.py` fetches SPY closes from 2021-12-01 to 2026-12-01, cleans them with the pipeline's
own `clean_prices`, and scores every trading day with the same 20-day rolling Z-score `detect_anomalies` uses. It counts the days
beyond each threshold and compares that with a normal (bell) curve, which is what a fixed standard-deviation rule assumes.

| Threshold | Days flagged | Share of days | Bell-curve share | Times the bell curve |
|---|---|---|---|---|
| 2.0 standard deviations | 49 | 3.97% | 4.55% | 0.87 |
| 2.5 standard deviations | 20 | 1.62% | 1.24% | 1.31 |
| 3.0 standard deviations | 6 | 0.49% | 0.27% | 1.80 |

**What it shows.** The daily rule fired on 49 of 1,234 trading days, about 10 a year, slightly fewer than a bell curve predicts
because the 20-day window includes the day being scored. Big moves are a different story: days beyond 3 standard deviations came
1.80 times as often as a bell curve says they should, so real returns have fatter tails than the rule assumes.

**Decision.** The report keeps the 2-standard-deviation flag, which works out to under one flag a month. A flag above 3 is treated
as a real outlier rather than noise, since those days are rarer in the report but more common in the market than the normal curve
suggests.

**Source.** `exports/tail_check.csv` and `exports/spy_daily_zscores.csv` (written by `analysis/tail_check.py`),
`tests/test_tail_check.py`.

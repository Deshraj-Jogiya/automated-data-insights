"""How often does the pipeline's Z-score rule fire on real prices, and how does that compare with a normal (bell) curve?
Fetches five fixed years of SPY closes, applies the same cleaning and the same 20-day rolling Z-score as daily_insights.py, and
counts the trading days beyond each threshold. Writes exports/tail_check.csv (one row per threshold) and
exports/spy_daily_zscores.csv (the daily series)."""
import math
import os
import sys

import pandas as pd
import yfinance as yf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from daily_insights import clean_prices  # noqa: E402

START, END = "2021-12-01", "2026-12-01"
THRESHOLDS = [2.0, 2.5, 3.0]


def rolling_z(close: pd.Series, window: int = 20) -> pd.Series:
    """|return - 20-day mean| / 20-day std of the daily return, the measure detect_anomalies flags on."""
    ret = close.pct_change()
    return ((ret - ret.rolling(window).mean()).abs() / ret.rolling(window).std()).dropna()


def normal_share(threshold: float) -> float:
    """Share of a normal distribution further than `threshold` standard deviations from its mean, either side."""
    return math.erfc(threshold / math.sqrt(2))


def tail_table(z: pd.Series, thresholds=THRESHOLDS) -> pd.DataFrame:
    rows = []
    for t in thresholds:
        days = int((z > t).sum())
        share, expected = days / len(z), normal_share(t)
        rows.append({"threshold_sd": t, "days_flagged": days, "share_of_days": round(share, 4),
                     "normal_curve_share": round(expected, 4), "times_normal": round(share / expected, 2)})
    return pd.DataFrame(rows)


if __name__ == "__main__":
    prices = clean_prices(yf.Ticker("SPY").history(start=START, end=END))
    z = rolling_z(prices["Close"])
    table = tail_table(z)
    os.makedirs(os.path.join(ROOT, "exports"), exist_ok=True)
    table.to_csv(os.path.join(ROOT, "exports", "tail_check.csv"), index=False)
    pd.DataFrame({"date": z.index.strftime("%Y-%m-%d"), "z_score": z.round(3).values}).to_csv(
        os.path.join(ROOT, "exports", "spy_daily_zscores.csv"), index=False)
    print(f"{len(z)} trading days scored, {z.index[0]:%Y-%m-%d} to {z.index[-1]:%Y-%m-%d}")
    print(table.to_string(index=False))

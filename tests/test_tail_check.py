import os
import sys

import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "analysis"))
from tail_check import normal_share, rolling_z, tail_table  # noqa: E402


def test_normal_curve_shares_match_the_textbook_values():
    assert round(normal_share(2.0), 4) == 0.0455
    assert round(normal_share(3.0), 4) == 0.0027


def test_tail_table_counts_days_beyond_each_threshold():
    z = pd.Series([0.5, 2.2, 2.7, 3.4, 1.0, 0.1, 0.3, 0.2, 0.9, 1.1])
    table = tail_table(z, thresholds=[2.0, 3.0]).set_index("threshold_sd")
    assert table.loc[2.0, "days_flagged"] == 3 and table.loc[2.0, "share_of_days"] == 0.3
    assert table.loc[3.0, "days_flagged"] == 1


def test_rolling_z_matches_the_daily_detector_on_a_spike():
    close = pd.Series([100 + (i % 2) * 0.5 for i in range(30)] + [110.0])
    assert rolling_z(close).iloc[-1] > 3

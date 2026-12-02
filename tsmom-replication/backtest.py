import numpy as np
import pandas as pd

from data import load_prices, load_tbill
from signals import (daily_returns, ex_ante_vol, to_month_end,
                     monthly_returns, monthly_rf, target_positions)


def positions(px, tbill, lookback=12, vol_target=0.40):
    held = target_positions(px, tbill, lookback, vol_target).shift(1)
    vol = to_month_end(ex_ante_vol(daily_returns(px)))
    long_only = (vol_target / vol).shift(1)
    return held, long_only


def run_backtest(px, tbill, lookback=12, vol_target=0.40, start="2008-01-01"):
    monthly = monthly_returns(px)
    rf = monthly_rf(tbill).reindex(monthly.index)
    excess = monthly.sub(rf, axis=0)
    held, long_only = positions(px, tbill, lookback, vol_target)

    valid = held.notna() & long_only.notna() & excess.notna()
    strategies = {
        "tsmom": held * excess,
        "long_only_scaled": long_only * excess,
        "buy_hold": excess,
    }
    port = pd.DataFrame({name: r.where(valid).mean(axis=1)
                         for name, r in strategies.items()})
    return port.loc[start:].dropna()


def summary(port):
    ann_ret = port.mean() * 12
    ann_vol = port.std() * np.sqrt(12)
    return pd.DataFrame({"ann_excess_ret": ann_ret,
                         "ann_vol": ann_vol,
                         "sharpe": ann_ret / ann_vol})


def check_lookahead(px, tbill, prev_end="2015-11-30", month_end="2015-12-31"):
    full = positions(px, tbill)

    # 1. truncation: delete everything after month_end
    cut = positions(px.loc[:month_end], tbill.loc[:month_end])

    # 2. shock: distort everything after prev_end
    px2, tb2 = px.copy(), tbill.copy()
    after = pd.Timestamp(prev_end) + pd.Timedelta(days=1)
    px2.loc[after:] *= 0.5
    tb2.loc[after:] += 0.10
    shocked = positions(px2, tb2)

    for other in (cut, shocked):
        for a, b in zip(full, other):
            pd.testing.assert_frame_equal(
                a.loc[:month_end], b.loc[:month_end], check_freq=False)
    print("Lookahead checks passed")


if __name__ == "__main__":
    px, tbill = load_prices(), load_tbill()
    check_lookahead(px, tbill)
    for start in ("2008-01-01", "2010-01-01"):
        port = run_backtest(px, tbill, start=start)
        print(f"\n{port.index[0].date()} to {port.index[-1].date()}")
        print(summary(port).round(3))
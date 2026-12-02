import numpy as np
import pandas as pd
import statsmodels.api as sm

from data import load_prices, load_tbill
from signals import (daily_returns, ex_ante_vol, to_month_end, monthly_returns, monthly_rf)
from backtest import positions
from stats import portfolio, sharpe

def excess_returns(px, tbill):
    monthly = monthly_returns(px)
    return monthly.sub(monthly_rf(tbill).reindex(monthly.index), axis = 0)

def book(pos, excess, valid, cost_bps = 10, start = "2008-01-01"):
    count = valid.sum(axis = 1)
    w = pos.where(valid).div(count, axis = 0).fillna(0)
    cost = w.diff().abs().sum(axis = 1) * cost_bps / 1e4
    net = (w * excess).sum(axis = 1) - cost
    return net[count > 0].loc[start:]

def lookbacks(px, tbill, values = (1, 3, 6, 9, 12)):
    out = {L: sharpe(portfolio(px, tbill, cost_bps = 10, lookback = L)[0]["tsmom"])
           for L in values}
    return pd.Series(out, name = "sharpe")

def subperiods(net):
    periods = {"2008-09": ("2008", "2009"),
               "2010-19": ("2010", "2019"),
               "2020-now": ("2020", None)}
    return pd.DataFrame({k: sharpe(net.loc[a:b])
                         for k, (a, b) in periods.items()}).T


def smile(net, px, tbill):
    df = pd.DataFrame({"tsmom": net["tsmom"],
                       "mkt": excess_returns(px, tbill)["SPY"]}).dropna()
    q = (1 + df).resample("QE").prod() - 1
    q = q[df.resample("QE").size() == 3]  # full quarters only
    X = sm.add_constant(pd.DataFrame({"mkt": q["mkt"], "mkt_sq": q["mkt"] ** 2}))
    return sm.OLS(q["tsmom"], X).fit(cov_type="HC1")


def delayed_excess(px, tbill):
    # month m return: first close of m to first close of m+1
    first = px.resample("ME").first()
    ret = first.pct_change(fill_method=None).shift(-1)
    ret = ret[ret.index < pd.Timestamp.today().normalize()]
    return ret.sub(monthly_rf(tbill).reindex(ret.index), axis=0)


def stress_tests(px, tbill):
    held, _ = positions(px, tbill)
    normal = excess_returns(px, tbill)
    late = delayed_excess(px, tbill)
    valid = held.notna() & normal.notna() & late.notna()
    cases = {"baseline": (held, normal),
             "one day delay": (held, late),
             "sign only": (np.sign(held), normal)}
    return pd.Series({k: sharpe(book(p, r, valid))
                      for k, (p, r) in cases.items()}, name="sharpe")


def persistence(px, tbill, max_lag=24):
    excess = excess_returns(px, tbill)
    vol = to_month_end(ex_ante_vol(daily_returns(px))).shift(1)
    y = (excess / vol).stack()
    rows = {}
    for h in range(1, max_lag + 1):
        x = np.sign(excess).shift(h).stack()
        df = pd.concat({"y": y, "x": x}, axis=1).dropna()
        groups = pd.factorize(df.index.get_level_values(0))[0]
        fit = sm.OLS(df["y"], sm.add_constant(df["x"])).fit(
            cov_type="cluster", cov_kwds={"groups": groups})
        rows[h] = (fit.params["x"], fit.tvalues["x"])
    return pd.DataFrame(rows, index=["beta", "t_stat"]).T


if __name__ == "__main__":
    px, tbill = load_prices(), load_tbill()
    net, _ = portfolio(px, tbill, cost_bps=10)

    print("\nLookbacks (10 bps)\n", lookbacks(px, tbill).round(3))
    print("\nSubperiod Sharpe\n", subperiods(net).round(3))
    fit = smile(net, px, tbill)
    print("\nSmile\n", pd.DataFrame({"coef": fit.params, "t": fit.tvalues}).round(3))
    print("\nStress tests\n", stress_tests(px, tbill).round(3))
    print("\nPersistence by lag\n", persistence(px, tbill).round(3).to_string())
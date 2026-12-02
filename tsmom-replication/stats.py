import numpy as np
import pandas as pd
import statsmodels.api as sm

from data import load_prices, load_tbill
from signals import monthly_returns, monthly_rf
from backtest import positions


def portfolio(px, tbill, cost_bps=0, start="2008-01-01", **params):
    monthly = monthly_returns(px)
    excess = monthly.sub(monthly_rf(tbill).reindex(monthly.index), axis=0)
    held, long_only = positions(px, tbill, **params)
    valid = held.notna() & long_only.notna() & excess.notna()
    count = valid.sum(axis=1)

    books = {"tsmom": held, "long_only_scaled": long_only,
             "buy_hold": excess.notna().astype(float)}
    net, turnover = {}, {}
    for name, pos in books.items():
        w = pos.where(valid).div(count, axis=0).fillna(0)
        turnover[name] = w.diff().abs().sum(axis=1)
        net[name] = (w * excess).sum(axis=1) - turnover[name] * cost_bps / 1e4

    keep = count[count > 0].loc[start:].index
    return pd.DataFrame(net).loc[keep], pd.DataFrame(turnover).loc[keep]


def sharpe(r):
    return r.mean() / r.std() * np.sqrt(12)


def max_drawdown(r):
    wealth = (1 + r).cumprod()
    return (wealth / wealth.cummax().clip(lower=1) - 1).min()


def hac_regression(y, x=None, lags=12):
    X = np.ones((len(y), 1)) if x is None else sm.add_constant(x)
    return sm.OLS(y, X).fit(cov_type="HAC", cov_kwds={"maxlags": lags})


def asset_sharpe(px, tbill, start="2008-01-01"):
    monthly = monthly_returns(px)
    excess = monthly.sub(monthly_rf(tbill).reindex(monthly.index), axis=0)
    held, _ = positions(px, tbill)
    return sharpe((held * excess).loc[start:]).sort_values(ascending=False)


if __name__ == "__main__":
    px, tbill = load_prices(), load_tbill()

    for cost in (0, 5, 10, 20):
        net, turnover = portfolio(px, tbill, cost_bps=cost)
        print(f"\nCost: {cost} bps")
        print(pd.DataFrame({"sharpe": sharpe(net),
                            "ann_ret": net.mean() * 12,
                            "max_dd": net.apply(max_drawdown),
                            "monthly_turnover": turnover.mean()}).round(3))

    net, _ = portfolio(px, tbill, cost_bps=10)
    reg = hac_regression(net["tsmom"], net["buy_hold"])
    mean_test = hac_regression(net["tsmom"])
    print("\nTSMOM vs buy and hold (10 bps)")
    print("alpha (ann):", round(reg.params["const"] * 12, 3),
          " t:", round(reg.tvalues["const"], 2))
    print("beta:", round(reg.params["buy_hold"], 2))
    print("t stat of mean return:", round(float(mean_test.tvalues.iloc[0]), 2))
    print("\nTSMOM Sharpe by asset (gross)")
    print(asset_sharpe(px, tbill).round(2))
# Time Series Momentum Replication Report

Abhinav Shorie, December 2, 2026

## Summary

Twelve month time series momentum on 14 ETFs earned a net Sharpe ratio of 0.41 from January 2008 to November 2026, at 10 basis points of trading cost. Buy and hold earned 0.28.

The evidence is modest. The annualized alpha against buy and hold was 7.8% (t statistic 2.03), but the t statistic on the mean return was only 1.86. The return persistence reported in the original paper was not statistically significant in this sample.

## Method and data

This project replicates Time Series Momentum by Moskowitz, Ooi and Pedersen (2012). The paper studies 58 futures and forwards through 2009. This version uses ETFs as a proxy, with daily adjusted prices from Yahoo Finance starting in 2003.

| Asset class | ETFs |
| --- | --- |
| Equity | SPY, EFA, EEM, IWM |
| Bonds | IEF, TLT, LQD |
| Commodity | GLD, SLV, DBC, USO |
| Currency | FXE, FXY, FXB |

1. The signal is the sign of the past 12 month return in excess of the 13 week Treasury bill return.
2. Each position is sized to 40% divided by ex ante volatility, an exponentially weighted estimate with a 60 day center of mass, annualized over 261 days.
3. Positions set at the end of one month earn the excess return of the next month.
4. The portfolio is an equal weighted average of the instruments with a live signal.
5. Two benchmarks cover the same months: a volatility scaled long only portfolio and an unscaled buy and hold portfolio.

Lookahead was tested by deleting and by distorting later data and confirming that earlier positions did not change. Removing the one month lag on purpose caused the test to fail, as it should.

## Main results

Momentum led both benchmarks on Sharpe ratio. Figures below cover January 2008 to November 2026, before costs.

| Strategy | Annual excess return | Annual volatility | Sharpe | Maximum drawdown |
| --- | --- | --- | --- | --- |
| Time series momentum | 8.4% | 17.6% | 0.48 | 32.3% |
| Volatility scaled long only | 3.6% | 22.6% | 0.16 | 54.2% |
| Buy and hold | 3.0% | 10.5% | 0.28 | 30.2% |

From January 2010, the Sharpe ratios were 0.46, 0.19 and 0.36 in the same order.

Momentum traded about 102% of capital each month, so costs matter.

| Cost in basis points | Momentum Sharpe | Annual excess return | Maximum drawdown |
| --- | --- | --- | --- |
| 0 | 0.48 | 8.4% | 32.3% |
| 5 | 0.45 | 7.8% | 33.5% |
| 10 | 0.41 | 7.2% | 34.7% |
| 20 | 0.34 | 6.0% | 37.4% |

At 10 basis points, beta to buy and hold was negative 0.19. Before costs, 12 of the 14 instruments had a positive momentum Sharpe ratio. SPY was highest at 0.53, FXE was flat and FXB was lowest at negative 0.09.

## Replication checks

The strategy result survives several variations, while the paper's statistical patterns are weak here. The lookback, period, delay and sizing results are net of 10 basis points.

| Check | Result | Reading |
| --- | --- | --- |
| Lookback of 1, 3, 6, 9, 12 months | Negative 0.13, 0.29, 0.41, 0.39, 0.41 | Holds from 3 to 12 months, fails at 1 month |
| 2008 to 2009, 2010 to 2019, 2020 to 2026 | 0.59, 0.34, 0.46 | Positive in each period |
| Execution delayed one day | 0.34 against 0.41 | Some sensitivity to timing |
| Sign only, no volatility scaling | 0.20 against 0.41 | Sizing contributes about half |
| Squared market return term (smile) | Coefficient 0.47, t statistic 0.46 | Expected direction, not significant |
| Return persistence, lags 1 to 12 months | 9 of 12 positive, largest t statistic 1.79 | Not significant |
| Return persistence, lags 13 to 24 months | 6 positive, 6 negative | No clear reversal |

## Limitations and conclusion

* Fourteen ETFs give far less breadth and history than 58 futures.
* The ETFs were chosen with hindsight and are known to have survived.
* Borrow fees and financing spreads are excluded, although positions are leveraged and often short.
* Turnover ignores weight drift within a month.
* Commodity ETFs such as USO and DBC carry futures roll costs, and LQD carries credit risk.
* Several variations were tested, so a t statistic near 2 deserves caution.

Momentum added value over both benchmarks in this sample, and volatility sizing was an important part of it. The results do not match the strength of the original paper, which reports a diversified Sharpe ratio above 1. The tests here do not identify why. Natural next steps are futures data, a longer history and explicit financing costs.

# Time Series Momentum Replication

A replication of Moskowitz, Ooi and Pedersen (2012), "Time Series Momentum", using 14 liquid ETFs in place of futures, with robustness checks and an interactive trading terminal.

Full write up: [REPORT.md](REPORT.md)

## Strategy

1. Signal: sign of the 12 month return in excess of Treasury bills
2. Size: 40% divided by ex ante volatility (EWMA, 60 day center of mass)
3. Rebalance monthly, lagged one month to avoid lookahead
4. Equal weight across instruments with a live signal

## Results (January 2008 to November 2026)

| Strategy | Sharpe, gross | Sharpe, 10 bps cost |
|---|---|---|
| Time series momentum | 0.48 | 0.41 |
| Volatility scaled long only | 0.16 | 0.15 |
| Buy and hold | 0.28 | 0.28 |

* Alpha against buy and hold at 10 bps: 7.8% a year (t = 2.03)
* t statistic of the mean return: 1.86, so the evidence is modest
* Positive from 3 to 12 month lookbacks, negative at 1 month
* Return persistence and the momentum smile were not statistically significant

Borrow fees and financing spreads are not modeled. Numbers will shift as new data arrives.

## Universe

| Class | ETFs |
|---|---|
| Equity | SPY, EFA, EEM, IWM |
| Bonds | IEF, TLT, LQD |
| Commodity | GLD, SLV, DBC, USO |
| Currency | FXE, FXY, FXB |

## Setup

```bash
cd tsmom-replication
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

```bash
python backtest.py      # lookahead checks and headline results
python stats.py         # costs, drawdown, regression, per instrument Sharpe
python robustness.py    # lookbacks, subperiods, smile, delay, persistence
python export.py        # build and open the trading terminal
streamlit run app.py    # alternative Streamlit dashboard
```

## Files

| File | Purpose |
|---|---|
| `data.py` | Downloads ETF prices and the T bill rate |
| `signals.py` | Returns, volatility, signal and position sizing |
| `backtest.py` | Lagged positions, benchmarks and lookahead checks |
| `stats.py` | Costs, turnover, drawdown and HAC regression |
| `robustness.py` | Replication and stress tests |
| `export.py`, `terminal_template.html` | Standalone trading terminal |
| `app.py` | Streamlit dashboard |

## Limitations

* ETFs are a proxy for 58 futures and forwards, with less breadth and history
* The universe was selected with hindsight
* Turnover ignores weight drift within a month
* Data comes from Yahoo Finance through `yfinance`

## Reference

Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. Journal of Financial Economics, 104(2), 228 to 250.

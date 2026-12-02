"""Compute signals with the project modules and build terminal.html."""
import json
import webbrowser
from pathlib import Path

import numpy as np

from data import UNIVERSE, TICKERS, load_prices, load_tbill
from signals import target_positions
from backtest import positions
from robustness import excess_returns

LOOKBACKS = [1, 3, 6, 9, 12]


def table(df):
    """DataFrame -> {ticker: [values]} with NaN as None."""
    df = df.replace([np.inf, -np.inf], np.nan)
    return {t: [None if np.isnan(v) else round(float(v), 10) for v in df[t]]
            for t in TICKERS}


def build():
    px, tbill = load_prices(), load_tbill()
    excess = excess_returns(px, tbill)
    out = {"universe": UNIVERSE, "dates": [d.strftime("%Y-%m-%d") for d in excess.index],
           "excess": table(excess), "held": {}, "target": {}}
    for L in LOOKBACKS:
        # vol_target=1 gives sign / vol; the page rescales it
        held, long_only = positions(px, tbill, lookback=L, vol_target=1.0)
        out["held"][L] = table(held.reindex(excess.index))
        latest = target_positions(px, tbill, lookback=L, vol_target=1.0).iloc[[-1]]
        out["target"][L] = {t: v[0] for t, v in table(latest).items()}
    out["long"] = table(long_only.reindex(excess.index))
    return out


if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    html = (here / "terminal_template.html").read_text(encoding="utf-8")
    page = here / "terminal.html"
    page.write_text(html.replace("__DATA__", json.dumps(build(), allow_nan=False)),
                    encoding="utf-8")
    print("Built", page)
    webbrowser.open(page.as_uri())

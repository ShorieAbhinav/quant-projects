import yfinance as yf 
import pandas as pd 

UNIVERSE = {
    "equity":    ["SPY", "EFA", "EEM", "IWM"],
    "bonds":     ["IEF", "TLT", "LQD"],
    "commodity": ["GLD", "SLV", "DBC", "USO"],
    "fx":        ["FXE", "FXY", "FXB"],

}

TICKERS = [t for group in UNIVERSE.values() for t in group]

def load_prices(start = "2003-01-01"):
    px = yf.download(TICKERS, start = start, auto_adjust = True)["Close"]
    return px.sort_index()

def load_tbill(start = "2003-01-01"):
    irx = yf.download("^IRX", start = start, auto_adjust = True)["Close"]
    return irx.squeeze("columns").dropna() / 100 

if __name__ == "__main__":
    px = load_prices()
    print(px.apply(pd.Series.first_valid_index))
    print(px.tail( ))
    
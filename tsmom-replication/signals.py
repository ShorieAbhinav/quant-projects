import pandas as pd 
import numpy as np
from pandas.core.window import ewm

from data import load_prices

def daily_returns(px):
    return px.pct_change(fill_method = None)

def ex_ante_vol(daily_ret, com = 60, ann_days = 261):
    ewm_std = daily_ret.ewm(com = com, min_periods = com).std()
    return ewm_std * np.sqrt(ann_days)

def to_month_end(daily_df):
    monthly = daily_df.resample("ME").last()
    today = pd.Timestamp.today().normalize()
    return monthly[monthly.index < today]

def monthly_returns(px):
    return to_month_end(px).pct_change(fill_method = None)

if __name__ ==  "__main__":
    px = load_prices()
    daily_ret = daily_returns(px)
    vol = to_month_end(ex_ante_vol(daily_ret))
    monthly_ret = monthly_returns(px)

    print(monthly_ret[["SPY", "IEF", "USO"]].tail())
    print(vol[["SPY", "IEF", "USO"]].tail())
    print(vol.loc["2008-10-31", ["SPY", "IEF", "USO"]]) 
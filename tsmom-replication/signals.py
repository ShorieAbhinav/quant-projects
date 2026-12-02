import pandas as pd 
import numpy as np
from pandas.core.window import ewm

from data import load_prices, load_tbill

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

def monthly_rf(tbill):
    return to_month_end(tbill).shift(1) / 12

def excess_lookback(px, rf, lookback = 12):
    asset = to_month_end(px).pct_change(lookback, fill_method = None)
    cash = (1 + rf).rolling(lookback).apply(np.prod, raw = True) - 1
    return asset.sub(cash.reindex(asset.index), axis = 0)

def target_positions(px, tbill, lookback = 12, vol_target = 0.40):
    signal = np.sign(excess_lookback(px, monthly_rf(tbill), lookback))
    vol = to_month_end(ex_ante_vol(daily_returns(px)))
    return signal * (vol_target / vol)

if __name__ ==  "__main__":
    px = load_prices()
    tbill = load_tbill()
    target = target_positions(px, tbill)
    held = target.shift(1)  # set at end of t, earns month t+1

    cols = ["SPY", "IEF", "USO"]
    print(target[cols].tail(3).round(2))
    print(held[cols].tail(3).round(2))
    print(target.apply(pd.Series.first_valid_index))
from __future__ import annotations

import pandas as pd
import numpy as np
import yfinance as yf
import streamlit as st


@st.cache_data(ttl=3600, show_spinner=False)
def fetch_ohlcv(ticker: str, period: str = "2y", interval: str = "1d") -> pd.DataFrame:
    """Download OHLCV data, clean it, return a DataFrame (empty on failure)."""
    try:
        raw = yf.download(ticker, period=period, interval=interval,
                          auto_adjust=True, progress=False)
    except Exception:
        return pd.DataFrame()

    if raw.empty:
        return pd.DataFrame()

    if isinstance(raw.columns, pd.MultiIndex):
        raw.columns = raw.columns.get_level_values(0)

    df = raw.copy()

    if df.index.tz is not None:
        df.index = df.index.tz_localize(None)

    # ffill gaps, clip outliers beyond 5 sigma
    df = df.asfreq("B").ffill()
    log_ret = np.log(df["Close"] / df["Close"].shift(1)).dropna()
    mu, sigma = log_ret.mean(), log_ret.std()
    outlier_mask = (log_ret - mu).abs() > 5 * sigma
    df.loc[outlier_mask[outlier_mask].index, "Close"] = np.nan
    df["Close"] = df["Close"].ffill()
    df.dropna(subset=["Close"], inplace=True)
    return df


@st.cache_data(ttl=3600, show_spinner=False)
def fetch_benchmark(period: str = "2y", interval: str = "1d") -> pd.DataFrame:
    return fetch_ohlcv("SPY", period=period, interval=interval)


def align_to_benchmark(df: pd.DataFrame, benchmark: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    common = df.index.intersection(benchmark.index)
    return df.loc[common].copy(), benchmark.loc[common].copy()

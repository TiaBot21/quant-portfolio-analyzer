from __future__ import annotations

from dataclasses import dataclass
import pandas as pd
import numpy as np


@dataclass
class RiskMetrics:
    sharpe: float
    sortino: float
    max_drawdown: float
    mdd_start: pd.Timestamp
    mdd_end: pd.Timestamp
    cagr: float
    calmar: float
    volatility_annual: float
    total_return: float
    win_rate: float


def sharpe_ratio(
    returns: pd.Series,
    risk_free_rate: float = 0.05,
    periods_per_year: int = 252,
) -> float:
    if returns.std() == 0:
        return 0.0
    daily_rf = (1 + risk_free_rate) ** (1 / periods_per_year) - 1
    excess = returns - daily_rf
    return float((excess.mean() / excess.std()) * np.sqrt(periods_per_year))


def sortino_ratio(
    returns: pd.Series,
    risk_free_rate: float = 0.05,
    periods_per_year: int = 252,
) -> float:
    daily_rf = (1 + risk_free_rate) ** (1 / periods_per_year) - 1
    excess = returns - daily_rf
    downside = excess[excess < 0]
    downside_std = np.sqrt((downside ** 2).mean())
    if downside_std == 0:
        return 0.0
    return float((excess.mean() / downside_std) * np.sqrt(periods_per_year))


def max_drawdown(
    equity_curve: pd.Series,
) -> tuple[float, pd.Timestamp, pd.Timestamp]:
    rolling_max = equity_curve.cummax()
    drawdown = (equity_curve - rolling_max) / rolling_max
    mdd_val = float(drawdown.min())
    trough_date = drawdown.idxmin()
    peak_date = rolling_max.loc[:trough_date].idxmax()
    return mdd_val, trough_date, peak_date


def cagr(equity_curve: pd.Series, periods_per_year: int = 252) -> float:
    n_periods = len(equity_curve)
    if n_periods < 2 or equity_curve.iloc[0] == 0:
        return 0.0
    total = equity_curve.iloc[-1] / equity_curve.iloc[0]
    years = n_periods / periods_per_year
    return float(total ** (1 / years) - 1)


def calmar_ratio(cagr_val: float, mdd_val: float) -> float:
    if mdd_val == 0:
        return 0.0
    return float(cagr_val / abs(mdd_val))


def annualised_volatility(
    returns: pd.Series, periods_per_year: int = 252
) -> float:
    return float(returns.std() * np.sqrt(periods_per_year))


def win_rate(returns: pd.Series) -> float:
    return float((returns > 0).sum() / len(returns)) if len(returns) > 0 else 0.0


def compute_all_metrics(
    daily_returns: pd.Series,
    equity_curve: pd.Series,
    risk_free_rate: float = 0.05,
) -> RiskMetrics:
    s = sharpe_ratio(daily_returns, risk_free_rate)
    so = sortino_ratio(daily_returns, risk_free_rate)
    mdd_val, mdd_end, mdd_start = max_drawdown(equity_curve)
    c = cagr(equity_curve)
    cal = calmar_ratio(c, mdd_val)
    vol = annualised_volatility(daily_returns)
    total_ret = float(equity_curve.iloc[-1] / equity_curve.iloc[0] - 1) if len(equity_curve) > 1 else 0.0
    wr = win_rate(daily_returns)

    return RiskMetrics(
        sharpe=s,
        sortino=so,
        max_drawdown=mdd_val,
        mdd_start=mdd_start,
        mdd_end=mdd_end,
        cagr=c,
        calmar=cal,
        volatility_annual=vol,
        total_return=total_ret,
        win_rate=wr,
    )


def drawdown_series(equity_curve: pd.Series) -> pd.Series:
    rolling_max = equity_curve.cummax()
    return (equity_curve - rolling_max) / rolling_max

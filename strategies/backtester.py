from __future__ import annotations

from dataclasses import dataclass, field
import pandas as pd
import numpy as np


@dataclass
class BacktestResult:
    ticker: str
    strategy_name: str
    signals: pd.Series
    daily_returns: pd.Series
    equity_curve: pd.Series
    benchmark_returns: pd.Series
    benchmark_curve: pd.Series
    trades: pd.DataFrame = field(default_factory=pd.DataFrame)


def run_backtest(
    df: pd.DataFrame,
    signals: pd.Series,
    benchmark_df: pd.DataFrame | None = None,
    ticker: str = "Asset",
    strategy_name: str = "Strategy",
    slippage_pct: float = 0.0005,
    commission_flat: float = 1.0,
    cost_of_borrow_annual: float = 0.005,
    initial_capital: float = 100_000.0,
    transaction_cost: float = 0.001,
) -> BacktestResult:
    close = df["Close"].copy()
    market_returns = close.pct_change().fillna(0.0)

    position = signals.reindex(close.index).shift(1).fillna(0.0)

    strategy_returns = (position * market_returns).astype(float)

    daily_borrow = cost_of_borrow_annual / 252.0
    strategy_returns[position < 0] -= daily_borrow

    trades_mask = position.diff().fillna(0.0).abs() > 0

    strategy_returns[trades_mask] -= slippage_pct

    n_trades = int(trades_mask.sum())
    if n_trades > 0 and commission_flat > 0:
        nav = (1.0 + strategy_returns).cumprod() * initial_capital
        nav_at_trades = nav[trades_mask].clip(lower=1.0)
        commission_frac = commission_flat / nav_at_trades
        strategy_returns.loc[commission_frac.index] -= commission_frac.values

    equity_curve = (1.0 + strategy_returns).cumprod()

    if benchmark_df is not None and not benchmark_df.empty:
        bm_close = benchmark_df["Close"].reindex(close.index).ffill()
    else:
        bm_close = close
    bm_returns = bm_close.pct_change().fillna(0.0)
    benchmark_curve = (1.0 + bm_returns).cumprod()

    action_map = {1.0: "BUY", -1.0: "SELL", 0.0: "CLOSE"}
    if n_trades > 0:
        trade_dates = position[trades_mask].index
        trade_actions = [action_map.get(float(v), "CLOSE") for v in position[trades_mask].values]
        trades_df = pd.DataFrame({
            "Date":       trade_dates,
            "Action":     trade_actions,
            "Price":      close.reindex(trade_dates).round(2).values,
            "Slippage":   f"{slippage_pct*100:.2f}%",
            "Commission": f"${commission_flat:.0f}",
        })
    else:
        trades_df = pd.DataFrame(columns=["Date", "Action", "Price", "Slippage", "Commission"])

    return BacktestResult(
        ticker=ticker,
        strategy_name=strategy_name,
        signals=position,
        daily_returns=strategy_returns,
        equity_curve=equity_curve,
        benchmark_returns=bm_returns,
        benchmark_curve=benchmark_curve,
        trades=trades_df,
    )

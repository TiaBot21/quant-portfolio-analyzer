from __future__ import annotations

import pandas as pd
from .base_strategy import BaseStrategy


class MomentumStrategy(BaseStrategy):

    def __init__(self, lookback: int = 20) -> None:
        self.lookback = lookback

    @property
    def name(self) -> str:
        return f"Momentum ({self.lookback}d)"

    def generate_signals(self, df: pd.DataFrame) -> pd.Series:
        close = df["Close"]
        momentum = close.pct_change(self.lookback)

        df["Momentum"] = momentum

        position = (momentum > 0).astype(int)
        return position

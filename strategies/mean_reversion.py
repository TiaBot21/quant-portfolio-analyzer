from __future__ import annotations

import pandas as pd
from .base_strategy import BaseStrategy


class MeanReversionStrategy(BaseStrategy):

    def __init__(self, window: int = 20, num_std: float = 2.0) -> None:
        self.window = window
        self.num_std = num_std

    @property
    def name(self) -> str:
        return f"Mean Reversion BB ({self.window}, {self.num_std}σ)"

    def generate_signals(self, df: pd.DataFrame) -> pd.Series:
        close = df["Close"]
        mid = close.rolling(self.window).mean()
        std = close.rolling(self.window).std()

        upper = mid + self.num_std * std
        lower = mid - self.num_std * std

        df["BB_Mid"] = mid
        df["BB_Upper"] = upper
        df["BB_Lower"] = lower

        signals = pd.Series(0, index=df.index, dtype=int)
        signals[close < lower] = 1
        signals[close > upper] = -1

        position = signals.replace(0, pd.NA).ffill().fillna(0).astype(int)
        position = position.clip(lower=0)
        return position

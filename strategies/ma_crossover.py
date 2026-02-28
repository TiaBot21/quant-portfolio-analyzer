from __future__ import annotations

import pandas as pd
from .base_strategy import BaseStrategy


class MACrossoverStrategy(BaseStrategy):

    def __init__(
        self,
        short_window: int = 20,
        long_window: int = 50,
        allow_short: bool = False,
    ) -> None:
        if short_window >= long_window:
            raise ValueError("short_window must be less than long_window")
        self.short_window = short_window
        self.long_window = long_window
        self.allow_short = allow_short

    @property
    def name(self) -> str:
        suffix = " [L/S]" if self.allow_short else ""
        return f"MA Crossover ({self.short_window}/{self.long_window}){suffix}"

    def generate_signals(self, df: pd.DataFrame) -> pd.Series:
        close = df["Close"]
        sma_short = close.rolling(self.short_window).mean()
        sma_long  = close.rolling(self.long_window).mean()

        position = (sma_short > sma_long).astype(int)

        if self.allow_short:
            position = position.replace(0, -1)

        df["SMA_Short"] = sma_short
        df["SMA_Long"]  = sma_long

        return position

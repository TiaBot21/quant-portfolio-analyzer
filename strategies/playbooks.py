from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable
import pandas as pd

from strategies.indicators import (
    compute_rsi, compute_atr, compute_adx,
    compute_volume_ma, compute_sma, compute_bollinger, compute_momentum,
)
from strategies.engine import apply_tp_sl, apply_rsi_filter, apply_atr_filter, apply_volume_filter


@dataclass
class Playbook:
    id:             str
    name_it:        str
    name_en:        str
    description_it: str
    description_en: str
    entry_it:       str
    entry_en:       str
    risk_profile:   str
    tp_pct:         float
    sl_pct:         float
    tags:           list[str] = field(default_factory=list)
    _generate:      Callable | None = field(default=None, repr=False)

    def generate(self, df: pd.DataFrame) -> pd.Series:
        assert self._generate is not None
        return self._generate(df)


def _golden_cross_rsi(df: pd.DataFrame) -> pd.Series:
    close = df["Close"]
    sma20 = compute_sma(close, 20)
    sma50 = compute_sma(close, 50)
    rsi14 = compute_rsi(close, 14)

    raw = (sma20 > sma50).astype(int).replace(0, 0)
    raw = raw.where(raw == 1, 0)

    df["SMA_Short"] = sma20
    df["SMA_Long"]  = sma50
    df["RSI"]       = rsi14

    filtered = apply_rsi_filter(raw, rsi14, rsi_lower=0, rsi_upper=70)
    return apply_tp_sl(filtered, close, tp_pct=0.15, sl_pct=0.08)


def _bb_mean_reversion_atr(df: pd.DataFrame) -> pd.Series:
    close = df["Close"]
    upper, mid, lower = compute_bollinger(close, window=20, num_std=2.0)
    atr14 = compute_atr(df, 14)

    raw = pd.Series(0, index=close.index)
    raw[close < lower] = 1
    raw[close > mid]   = 0

    df["BB_Upper"] = upper
    df["BB_Lower"] = lower
    df["ATR"]      = atr14

    filtered = apply_atr_filter(raw, atr14, multiplier=0.8)
    return apply_tp_sl(filtered, close, tp_pct=0.08, sl_pct=0.04)


def _momentum_breakout_volume(df: pd.DataFrame) -> pd.Series:
    close  = df["Close"]
    volume = df.get("Volume", pd.Series(1, index=close.index))
    vol_ma = compute_volume_ma(volume, 20)

    n_day_high = close.rolling(20).max().shift(1)
    raw = pd.Series(0, index=close.index)
    raw[close >= n_day_high] = 1

    n_day_low = close.rolling(10).min().shift(1)
    raw[close <= n_day_low] = 0

    df["Vol_MA"] = vol_ma

    filtered = apply_volume_filter(raw, volume, vol_ma, multiplier=1.4)
    return apply_tp_sl(filtered, close, tp_pct=0.20, sl_pct=0.10)


def _rsi_oversold_trend(df: pd.DataFrame) -> pd.Series:
    close  = df["Close"]
    rsi14  = compute_rsi(close, 14)
    sma200 = compute_sma(close, 200)

    raw = pd.Series(0, index=close.index)
    raw[(rsi14 < 32) & (close > sma200)] = 1
    raw[rsi14 > 60] = 0

    df["RSI"]      = rsi14
    df["SMA_Long"] = sma200

    return apply_tp_sl(raw, close, tp_pct=0.12, sl_pct=0.06)


def _dual_momentum_adx(df: pd.DataFrame) -> pd.Series:
    close  = df["Close"]
    mom3m  = compute_momentum(close, lookback=63)
    mom1m  = compute_momentum(close, lookback=21)
    adx14  = compute_adx(df, 14)

    raw = pd.Series(0, index=close.index)
    raw[(mom3m > 0) & (mom1m > 0) & (adx14 > 25)] = 1
    raw[(mom3m < 0) | (mom1m < 0)]                 = 0

    df["ADX"] = adx14

    return apply_tp_sl(raw, close, tp_pct=0.25, sl_pct=0.12)


PLAYBOOKS: list[Playbook] = [
    Playbook(
        id="golden_cross_rsi",
        name_it="Golden Cross + RSI Guard",
        name_en="Golden Cross + RSI Guard",
        description_it="Incrocio rialzista delle medie mobili filtrato da RSI < 70 per evitare zona di ipercomprato",
        description_en="Bullish MA crossover filtered by RSI < 70 to avoid overbought territory",
        entry_it="Entrata SMA(20) > SMA(50) AND RSI(14) < 70\nUscita Death cross OR TP 15% OR SL 8%",
        entry_en="Entry SMA(20) > SMA(50) AND RSI(14) < 70\nExit Death cross OR TP 15% OR SL 8%",
        risk_profile="Moderate",
        tp_pct=0.15, sl_pct=0.08,
        tags=["trend", "rsi", "ma"],
        _generate=_golden_cross_rsi,
    ),
    Playbook(
        id="bb_mean_reversion_atr",
        name_it="BB Mean Reversion + ATR",
        name_en="BB Mean Reversion + ATR",
        description_it="Acquisto sul rimbalzo dalla Banda di Bollinger inferiore confermato da volatilità ATR",
        description_en="Buy the dip at the lower Bollinger Band confirmed by ATR volatility",
        entry_it="Entrata Prezzo < BB Lower AND ATR > 0.8x mediana\nUscita Prezzo > BB Middle OR TP 8% OR SL 4%",
        entry_en="Entry Price < BB Lower AND ATR > 0.8x median\nExit Price > BB Middle OR TP 8% OR SL 4%",
        risk_profile="Conservative",
        tp_pct=0.08, sl_pct=0.04,
        tags=["reversion", "bollinger", "atr"],
        _generate=_bb_mean_reversion_atr,
    ),
    Playbook(
        id="momentum_breakout_volume",
        name_it="Momentum Breakout + Volume",
        name_en="Momentum Breakout + Volume",
        description_it="Breakout al massimo degli ultimi 20 giorni confermato da aumento netto del volume",
        description_en="Breakout to a 20 day high confirmed by clear volume increase",
        entry_it="Entrata Prezzo >= MAX 20gg AND Volume > 1.4x MA(20)\nUscita Prezzo < MIN 10gg OR TP 20% OR SL 10%",
        entry_en="Entry Price >= 20 day MAX AND Volume > 1.4x MA(20)\nExit Price < 10 day MIN OR TP 20% OR SL 10%",
        risk_profile="Aggressive",
        tp_pct=0.20, sl_pct=0.10,
        tags=["breakout", "volume", "momentum"],
        _generate=_momentum_breakout_volume,
    ),
    Playbook(
        id="rsi_oversold_trend",
        name_it="RSI Oversold + Trend",
        name_en="RSI Oversold + Trend",
        description_it="Acquisto in ipervenduto RSI < 32 con conferma del trend primario rialzista",
        description_en="Buy on oversold RSI < 32 with bullish primary trend confirmation",
        entry_it="Entrata RSI(14) < 32 AND Prezzo > SMA(200)\nUscita RSI(14) > 60 OR TP 12% OR SL 6%",
        entry_en="Entry RSI(14) < 32 AND Price > SMA(200)\nExit RSI(14) > 60 OR TP 12% OR SL 6%",
        risk_profile="Moderate",
        tp_pct=0.12, sl_pct=0.06,
        tags=["rsi", "counter-trend", "trend-filter"],
        _generate=_rsi_oversold_trend,
    ),
    Playbook(
        id="dual_momentum_adx",
        name_it="Dual Momentum + ADX",
        name_en="Dual Momentum + ADX",
        description_it="Momentum positivo su 3M e 1M con trend forte confermato da ADX > 25",
        description_en="Positive momentum on 3M and 1M with strong trend confirmed by ADX > 25",
        entry_it="Entrata Mom(63g) > 0 AND Mom(21g) > 0 AND ADX(14) > 25\nUscita Momentum negativo OR TP 25% OR SL 12%",
        entry_en="Entry Mom(63d) > 0 AND Mom(21d) > 0 AND ADX(14) > 25\nExit Momentum negative OR TP 25% OR SL 12%",
        risk_profile="Aggressive",
        tp_pct=0.25, sl_pct=0.12,
        tags=["momentum", "adx", "trend"],
        _generate=_dual_momentum_adx,
    ),
]

PLAYBOOK_MAP: dict[str, Playbook] = {p.id: p for p in PLAYBOOKS}

def get_playbook(playbook_id: str) -> Playbook:
    return PLAYBOOK_MAP[playbook_id]

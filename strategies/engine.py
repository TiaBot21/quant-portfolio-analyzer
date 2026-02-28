from __future__ import annotations
import numpy as np
import pandas as pd


def apply_tp_sl(
    signals: pd.Series,
    close: pd.Series,
    tp_pct: float,
    sl_pct: float,
) -> pd.Series:
    signals  = signals.copy().astype(float)
    out      = pd.Series(0.0, index=signals.index)
    prices   = close.values
    sigs     = signals.values
    n        = len(sigs)

    i = 0
    while i < n:
        sig = sigs[i]
        if sig == 0.0:
            i += 1
            continue

        entry_price = prices[i]
        out.iloc[i] = sig

        j = i + 1
        while j < n:
            curr_price = prices[j]
            ret = (curr_price - entry_price) / entry_price

            if sig < 0:
                ret = -ret

            if ret >= tp_pct or ret <= -sl_pct:
                out.iloc[j] = 0.0
                i = j
                break

            if sigs[j] != sig:
                out.iloc[j] = sigs[j]
                i = j
                break

            out.iloc[j] = sig
            j += 1
        else:
            i = j

    return out


def apply_rsi_filter(
    signals:   pd.Series,
    rsi:       pd.Series,
    rsi_lower: float = 0.0,
    rsi_upper: float = 100.0,
) -> pd.Series:
    out      = signals.copy().astype(float)
    in_trade = False

    for i in range(len(out)):
        sig = signals.iloc[i]
        r   = float(rsi.iloc[i]) if not np.isnan(rsi.iloc[i]) else 50.0

        if sig == 0:
            in_trade = False
            out.iloc[i] = 0.0
        elif sig > 0:
            if in_trade or (rsi_lower <= r <= rsi_upper):
                out.iloc[i] = 1.0
                in_trade = True
            else:
                out.iloc[i] = 0.0
        elif sig < 0:
            short_lo = 100.0 - rsi_upper
            short_hi = 100.0 - rsi_lower
            if in_trade or (short_lo <= r <= short_hi):
                out.iloc[i] = -1.0
                in_trade = True
            else:
                out.iloc[i] = 0.0

    return out


def apply_atr_filter(
    signals:     pd.Series,
    atr:         pd.Series,
    multiplier:  float = 1.0,
    window:      int   = 50,
) -> pd.Series:
    atr_median = atr.rolling(window, min_periods=10).median()
    threshold  = multiplier * atr_median

    out      = signals.copy().astype(float)
    in_trade = False

    for i in range(len(out)):
        sig = signals.iloc[i]
        atr_ok = float(atr.iloc[i]) > float(threshold.iloc[i]) if not np.isnan(threshold.iloc[i]) else True

        if sig == 0:
            in_trade = False
            out.iloc[i] = 0.0
        else:
            if in_trade or atr_ok:
                out.iloc[i] = sig
                in_trade = True
            else:
                out.iloc[i] = 0.0

    return out


def apply_volume_filter(
    signals:    pd.Series,
    volume:     pd.Series,
    vol_ma:     pd.Series,
    multiplier: float = 1.5,
) -> pd.Series:
    out      = signals.copy().astype(float)
    in_trade = False

    for i in range(len(out)):
        sig    = signals.iloc[i]
        vol_ok = float(volume.iloc[i]) > multiplier * float(vol_ma.iloc[i]) \
                 if not np.isnan(vol_ma.iloc[i]) else True

        if sig == 0:
            in_trade = False
            out.iloc[i] = 0.0
        else:
            if in_trade or vol_ok:
                out.iloc[i] = sig
                in_trade = True
            else:
                out.iloc[i] = 0.0

    return out

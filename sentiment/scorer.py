from __future__ import annotations

from dataclasses import dataclass
import pandas as pd
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer


_ANALYSER = SentimentIntensityAnalyzer()

_FINANCE_BOOSTS = {
    "beat": 2.0, "beats": 2.0, "upgrade": 2.0, "upgraded": 2.0,
    "rally": 1.8, "surge": 1.8, "soar": 1.8, "outperform": 1.8,
    "downgrade": -2.0, "downgraded": -2.0, "miss": -2.0, "misses": -2.0,
    "sell-off": -1.8, "plunge": -1.8, "crash": -2.5, "recession": -2.0,
    "buyback": 1.5, "dividend": 1.2, "debt": -0.8, "default": -2.5,
}
_ANALYSER.lexicon.update(_FINANCE_BOOSTS)


@dataclass
class SentimentResult:
    compound: float
    label: str
    n_bullish: int
    n_bearish: int
    n_neutral: int
    headline_df: pd.DataFrame


def score_headlines(headlines: list[str]) -> SentimentResult:
    if not headlines:
        return SentimentResult(
            compound=0.0, label="Neutral",
            n_bullish=0, n_bearish=0, n_neutral=len(headlines),
            headline_df=pd.DataFrame(),
        )

    rows = []
    for h in headlines:
        scores = _ANALYSER.polarity_scores(h)
        c = scores["compound"]
        label = "Bullish" if c >= 0.05 else ("Bearish" if c <= -0.05 else "Neutral")
        rows.append({
            "Headline": h,
            "Compound": round(c, 4),
            "Positive": round(scores["pos"], 3),
            "Negative": round(scores["neg"], 3),
            "Neutral":  round(scores["neu"], 3),
            "Sentiment": label,
        })

    df = pd.DataFrame(rows)
    compound_mean = float(df["Compound"].mean())
    n_bull = int((df["Compound"] >= 0.05).sum())
    n_bear = int((df["Compound"] <= -0.05).sum())
    n_neut = len(df) - n_bull - n_bear

    if compound_mean >= 0.05:
        agg_label = "Bullish"
    elif compound_mean <= -0.05:
        agg_label = "Bearish"
    else:
        agg_label = "Neutral"

    return SentimentResult(
        compound=compound_mean,
        label=agg_label,
        n_bullish=n_bull,
        n_bearish=n_bear,
        n_neutral=n_neut,
        headline_df=df,
    )

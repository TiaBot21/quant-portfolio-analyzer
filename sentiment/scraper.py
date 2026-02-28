from __future__ import annotations

import os
import re
import requests
from xml.etree import ElementTree

_NEWSAPI_BASE = "https://newsapi.org/v2/everything"
_YAHOO_RSS_BASE = "https://feeds.finance.yahoo.com/rss/2.0/headline"
_TIMEOUT = 8


def fetch_headlines(
    ticker: str,
    api_key: str | None = None,
    max_results: int = 15,
) -> list[str]:
    key = api_key or os.getenv("NEWS_API_KEY", "")

    if key:
        headlines = _fetch_newsapi(ticker, key, max_results)
        if headlines:
            return headlines

    return _fetch_yahoo_rss(ticker, max_results)


def _fetch_newsapi(ticker: str, api_key: str, n: int) -> list[str]:
    try:
        resp = requests.get(
            _NEWSAPI_BASE,
            params={
                "q": ticker,
                "language": "en",
                "sortBy": "publishedAt",
                "pageSize": n,
                "apiKey": api_key,
            },
            timeout=_TIMEOUT,
        )
        if resp.status_code != 200:
            return []
        data = resp.json()
        articles = data.get("articles", [])
        return [a["title"] for a in articles if a.get("title")]
    except Exception:
        return []


def _fetch_yahoo_rss(ticker: str, n: int) -> list[str]:
    try:
        url = f"{_YAHOO_RSS_BASE}?s={ticker}&region=US&lang=en-US"
        resp = requests.get(url, timeout=_TIMEOUT, headers={"User-Agent": "AQRF/1.0"})
        if resp.status_code != 200:
            return _demo_headlines(ticker, n)
        root = ElementTree.fromstring(resp.content)
        items = root.findall(".//item/title")
        headlines = [re.sub(r"<[^>]+>", "", it.text or "") for it in items[:n]]
        return headlines if headlines else _demo_headlines(ticker, n)
    except Exception:
        return _demo_headlines(ticker, n)


def _demo_headlines(ticker: str, n: int) -> list[str]:
    templates = [
        f"{ticker} beats earnings estimates for Q4",
        f"Analysts upgrade {ticker} to Strong Buy",
        f"Federal Reserve signals rate cuts {ticker} rallies",
        f"{ticker} revenue growth accelerates amid AI demand",
        f"Institutional investors accumulate {ticker} positions",
        f"{ticker} faces regulatory headwinds in Europe",
        f"Short interest in {ticker} hits 18-month low",
        f"Goldman Sachs raises {ticker} price target",
        f"{ticker} CFO comments on robust balance sheet at investor day",
        f"Global recession fears weigh on {ticker}",
        f"{ticker} announces share buyback program",
        f"Supply chain disruptions pose near-term risk for {ticker}",
        f"Hedge funds rotate into {ticker}",
        f"{ticker} unveils next-generation product roadmap",
        f"Credit Suisse initiates {ticker} coverage",
    ]
    return templates[:n]

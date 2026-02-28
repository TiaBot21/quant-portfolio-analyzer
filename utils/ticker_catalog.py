from __future__ import annotations

TICKER_CATALOG: dict[str, list[tuple[str, str]]] = {
    "US Tech": [
        ("AAPL",  "Apple"),
        ("MSFT",  "Microsoft"),
        ("GOOGL", "Alphabet (Google)"),
        ("AMZN",  "Amazon"),
        ("META",  "Meta (Facebook)"),
        ("NVDA",  "NVIDIA"),
        ("TSLA",  "Tesla"),
        ("AMD",   "AMD"),
        ("INTC",  "Intel"),
        ("CRM",   "Salesforce"),
        ("NFLX",  "Netflix"),
        ("ORCL",  "Oracle"),
        ("ADBE",  "Adobe"),
        ("AVGO",  "Broadcom"),
        ("CSCO",  "Cisco"),
    ],
    "US Finance": [
        ("JPM",   "JPMorgan Chase"),
        ("BAC",   "Bank of America"),
        ("GS",    "Goldman Sachs"),
        ("MS",    "Morgan Stanley"),
        ("WFC",   "Wells Fargo"),
        ("C",     "Citigroup"),
        ("BLK",   "BlackRock"),
        ("AXP",   "American Express"),
        ("V",     "Visa"),
        ("MA",    "Mastercard"),
    ],
    "Healthcare": [
        ("JNJ",   "Johnson & Johnson"),
        ("UNH",   "UnitedHealth"),
        ("PFE",   "Pfizer"),
        ("ABBV",  "AbbVie"),
        ("MRK",   "Merck"),
        ("LLY",   "Eli Lilly"),
        ("TMO",   "Thermo Fisher"),
        ("ABT",   "Abbott Labs"),
    ],
    "Consumer": [
        ("WMT",   "Walmart"),
        ("KO",    "Coca-Cola"),
        ("PEP",   "PepsiCo"),
        ("PG",    "Procter & Gamble"),
        ("COST",  "Costco"),
        ("MCD",   "McDonald's"),
        ("NKE",   "Nike"),
        ("SBUX",  "Starbucks"),
        ("DIS",   "Walt Disney"),
    ],
    "Energy": [
        ("XOM",   "ExxonMobil"),
        ("CVX",   "Chevron"),
        ("COP",   "ConocoPhillips"),
        ("SLB",   "Schlumberger"),
        ("OXY",   "Occidental"),
        ("EOG",   "EOG Resources"),
    ],
    "Indices": [
        ("^GSPC", "S&P 500"),
        ("^IXIC", "NASDAQ Composite"),
        ("^DJI",  "Dow Jones"),
        ("^RUT",  "Russell 2000"),
        ("^VIX",  "VIX (Volatility)"),
        ("^FTSE", "FTSE 100 (UK)"),
        ("^GDAXI","DAX (Germany)"),
        ("^FCHI", "CAC 40 (France)"),
        ("^N225", "Nikkei 225 (Japan)"),
        ("^HSI",  "Hang Seng (HK)"),
        ("FTSEMIB.MI", "FTSE MIB (Italy)"),
    ],
    "ETF": [
        ("SPY",   "S&P 500 ETF"),
        ("QQQ",   "NASDAQ 100 ETF"),
        ("IWM",   "Russell 2000 ETF"),
        ("DIA",   "Dow Jones ETF"),
        ("VTI",   "Total US Market"),
        ("EEM",   "Emerging Markets"),
        ("EFA",   "EAFE (Int'l Developed)"),
        ("GLD",   "Gold ETF"),
        ("SLV",   "Silver ETF"),
        ("TLT",   "20+ Year Treasury"),
        ("XLF",   "Financials Sector"),
        ("XLK",   "Technology Sector"),
        ("XLE",   "Energy Sector"),
        ("ARKK",  "ARK Innovation"),
    ],
    "Crypto": [
        ("BTC-USD",  "Bitcoin"),
        ("ETH-USD",  "Ethereum"),
        ("SOL-USD",  "Solana"),
        ("BNB-USD",  "BNB"),
        ("XRP-USD",  "XRP (Ripple)"),
        ("ADA-USD",  "Cardano"),
        ("DOGE-USD", "Dogecoin"),
        ("DOT-USD",  "Polkadot"),
        ("AVAX-USD", "Avalanche"),
        ("MATIC-USD","Polygon"),
    ],
    "Europe": [
        ("ASML",  "ASML (NL)"),
        ("SAP",   "SAP (DE)"),
        ("SAN.MC","Santander (ES)"),
        ("ENEL.MI","Enel (IT)"),
        ("ISP.MI","Intesa Sanpaolo (IT)"),
        ("UCG.MI","UniCredit (IT)"),
        ("ENI.MI","ENI (IT)"),
        ("TTE",   "TotalEnergies (FR)"),
        ("MC.PA", "LVMH (FR)"),
        ("NOVO-B.CO", "Novo Nordisk (DK)"),
    ],
}


def flat_options() -> list[str]:
    out: list[str] = []
    for tickers in TICKER_CATALOG.values():
        for sym, name in tickers:
            out.append(f"{sym}  —  {name}")
    return out


def all_tickers_by_category() -> dict[str, list[str]]:
    return {cat: [f"{sym}  —  {name}" for sym, name in tickers]
            for cat, tickers in TICKER_CATALOG.items()}


def extract_ticker(display_str: str) -> str:
    return display_str.split("—")[0].strip() if "—" in display_str else display_str.strip()

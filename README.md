<div align="center">
  <h1>AQRF: Aegis Quantitative Risk Framework</h1>
  <p><b>Institutional-grade Algorithmic Backtesting & Stochastic Risk Management Terminal</b></p>
  
  <p>
    <img src="https://img.shields.io/badge/Python-3.11+-blue.svg?style=for-the-badge&logo=python" alt="Python Version" />
    <img src="https://img.shields.io/badge/Streamlit-1.31+-FF4B4B.svg?style=for-the-badge&logo=streamlit" alt="Streamlit" />
    <img src="https://img.shields.io/badge/Pandas-2.0+-150458.svg?style=for-the-badge&logo=pandas" alt="Pandas" />
    <img src="https://img.shields.io/badge/License-MIT-green.svg?style=for-the-badge" alt="License" />
  </p>
</div>

---

## Overview

AQRF is a modern, full-stack quantitative finance web application designed to bridge raw market data with risk-adjusted alpha generation. Built from the ground up for performance and visual excellence, the terminal answers the two fundamental questions of quantitative trading:

1. What is the risk-adjusted expected return? (Alpha Engine & Markowitz Portfolio)
2. What is the maximum probabilistic exposure? (Monte Carlo VaR & Drawdown Analysis)

It covers the entire quantitative pipeline: from live data ingestion and vectorized backtesting, to Monte Carlo simulations and NLP-powered macro sentiment filtering.

---

## Features & Modules

| Module | Features |
|:---|:---|
| Market Dashboard | Real-time OHLCV ingestion via yFinance, interactive Candlestick & Volume charts, and SMA/RSI overlays using Plotly. |
| Alpha Engine | Vectorized backtesting engine supporting built-in Playbooks or Custom Builders (MA Crossover, Bollinger Mean Reversion, Momentum, RSI Levels). Includes progressive risk management (TP/SL) and robust filters (ATR, Volume, RSI). |
| Portfolio Mode | Markowitz Modern Portfolio Theory (MPT) implementation. Computes the Efficient Frontier, correlation matrices, and optimal portfolio weights (σ² = wᵀΣw). |
| Monte Carlo VaR | Stochastic projection of portfolio loss exposure using Geometric Brownian Motion (GBM). Simulates up to 20,000 paths to estimate VaR and Expected Shortfall (CVaR). |
| Risk Metrics | Institutional risk quantification: Sharpe, Sortino, Calmar ratios, Maximum Drawdown (with underwater charts), and Win Rates against the SPY benchmark. |
| Macro Sentiment | NLP module using NewsAPI and VADER (with finance-specific lexicon boosters) to scrape and score global financial headlines, acting as a qualitative filter. |

---

## Installation & Quickstart

Clone the repository and install the required dependencies:

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/AQRF.git
cd AQRF

# 2. Install dependencies
pip install -r requirements.txt

# 3. (Optional) Set NewsAPI key for live headline scraping
cp .env.example .env
# Edit .env and add: NEWS_API_KEY=your_key_here

# 4. Launch the quantitative terminal
streamlit run app/app.py
```

The application will launch on http://localhost:8501.

---

## Project Architecture

```plaintext
AQRF/
├── app/
│   ├── app.py                   # Main Streamlit dashboard (Dashboard, Alpha Engine, Portfolio)
│   └── pages/                   # Modular pages for secondary analysis
│       ├── 02_Risk_Metrics.py
│       ├── 03_Monte_Carlo_VaR.py
│       └── 04_Sentiment.py
├── data/
│   └── data_loader.py           # Data ingestion, forward-fill, benchmarking
├── risk/
│   ├── metrics.py               # Volatility, Drawdown, Sharpe/Sortino calculators
│   ├── monte_carlo.py           # GBM Simulation Engine
│   └── portfolio.py             # Markowitz Efficient Frontier math
├── sentiment/
│   ├── scraper.py               # NewsAPI / RSS fetching
│   └── scorer.py                # Finance-boosted VADER NLP
├── strategies/
│   ├── backtester.py            # Vectorized PnL engine
│   ├── engine.py                # TP/SL and specific filters
│   ├── playbooks.py             # Pre-built trading strategies
│   └── indicators.py            # Technical indicators (SMA, BB, RSI, ATR)
├── utils/
│   ├── charts.py                # Plotly wrappers for dark-themed institutional charts
│   ├── style.py                 # Custom CSS injection and UI components
│   └── i18n.py                  # Bilingual support (IT/EN)
└── requirements.txt
```

---

## Tech Stack

- Core: Python 3.11+
- Frontend / UI: Streamlit, custom CSS, HTML
- Data & Math: Pandas, NumPy, SciPy
- Data Sources: yFinance, NewsAPI, Requests
- Visualization: Plotly Graph Objects, Plotly Express
- NLP: vaderSentiment

---

## License
Distributed under the MIT License. See LICENSE for more information.

> Note: This software is for educational and research purposes only. Do not use this for executing real money trades without rigorous out-of-sample forward testing.

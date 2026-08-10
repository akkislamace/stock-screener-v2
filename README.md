# NSE & Global Stock Screener v2

An interactive, multi-asset equity screening platform built with Python, Streamlit, and SQLAlchemy. This project combines fundamental valuation multiples (P/E, P/B, EV/EBITDA), profitability and leverage ratios (ROE, Debt-to-Equity), technical momentum indicators (14-day RSI, Moving Averages), sector relative benchmarking, and composite **Value & Quality Ranking Scores**.

## Key Features

- **Fundamentals Ingestion:** Pulls fundamental ratios, market caps, and financial statements directly via `yfinance`.
- **Multi-Criteria Filtering:** Interactive UI sliders to screen across valuation multiples, capital efficiency, leverage, and RSI parameters.
- **Relative Valuation Engine:** Computes sector-median P/E benchmarks to highlight stocks trading at discounts vs. premiums.
- **Composite Ranking Model:** Ranks qualifying equities using a weighted 0–100 composite value & quality score.
- **Technical Indicators:** Integrates 14-day RSI and 50D/200D Simple Moving Average crossovers.
- **SQLite Database Persistence:** Automated storage and query synchronization using SQLAlchemy ORM.

## Project Structure

```text
stock_screener_v2/
│
├── src/
│   ├── __init__.py
│   ├── database.py          # SQLite connection and database engine
│   ├── data_fetcher.py      # Fundamental data pipeline & parser
│   ├── metrics_engine.py    # Sector benchmarking, RSI & ranking score algorithms
│   └── screener_logic.py    # Multi-criteria screening filter rules
│
├── app.py                   # Main Streamlit dashboard UI
├── requirements.txt         # Project dependencies
├── .gitignore               # Untracked cache/DB files
└── README.md                # Technical documentation
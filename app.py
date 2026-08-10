import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
import yfinance as yf
from src.data_fetcher import fetch_company_fundamentals
from src.database import get_engine
from src.metrics_engine import (
    calculate_technical_indicators,
    enrich_with_sector_benchmarks_and_scores,
)
from src.screener_logic import apply_screener_filters

st.set_page_config(
    page_title="NSE & Global Stock Screener v2", layout="wide"
)

st.title("NSE & Global Stock Screener v2")
st.markdown(
    "Production-grade equity screening platform featuring **Fundamental"
    " Valuation Multiples (P/E, P/B, EV/EBITDA)**, **ROE/Debt Efficiency**,"
    " **Technical Momentum (RSI, Moving Averages)**, and **Composite Value"
    " Scores**."
)

# ---------------------------------------------------------
# SIDEBAR FILTERS
# ---------------------------------------------------------
st.sidebar.header("Universe & Screen Parameters")

default_universe = "AAPL, MSFT, GOOGL, AMZN, NVDA, TSLA, JPM, RELIANCE.NS, TCS.NS, INFYS.NS, HDFCBANK.NS, TATAMOTORS.NS"
ticker_input = st.sidebar.text_area(
    "Stock Universe Tickers (comma-separated):", default_universe, height=100
)
tickers = [t.strip().upper() for t in ticker_input.split(",") if t.strip()]

st.sidebar.subheader("Valuation & Quality Filters")
pe_range = st.sidebar.slider("Trailing P/E Ratio Range", 0.0, 100.0, (0.0, 45.0))
min_roe = st.sidebar.slider("Min Return on Equity (ROE %)", 0.0, 50.0, 10.0)
max_de = st.sidebar.slider("Max Debt to Equity Ratio", 0.0, 300.0, 150.0)
min_market_cap = st.sidebar.number_input(
    "Min Market Cap ($/₹ Billions)", value=5.0, step=5.0
)

st.sidebar.subheader("Technical Filters")
rsi_range = st.sidebar.slider("14-Day RSI Range", 0.0, 100.0, (0.0, 100.0))

# ---------------------------------------------------------
# DATA FETCHING & PROCESSING
# ---------------------------------------------------------
if tickers:
  try:
    with st.spinner(
        "Fetching fundamentals, ratios, and price histories from Yahoo"
        " Finance..."
    ):
      df_fund = fetch_company_fundamentals(tickers)

      # Fetch 1-year daily price history for technical indicators
      price_data = yf.download(tickers, period="1y", progress=False)["Close"]
      if isinstance(price_data, pd.Series):
        price_data = pd.DataFrame(price_data, columns=tickers)

      df_tech = calculate_technical_indicators(price_data)

      # Merge Fundamentals & Technical Indicators
      merged_df = pd.merge(
          df_fund,
          df_tech,
          left_on="symbol",
          right_index=True,
          how="left",
      )

      # Calculate Sector Medians and Composite Ranking Score
      enriched_df = enrich_with_sector_benchmarks_and_scores(merged_df)

    # Sector Filter dropdown
    sectors = ["All"] + sorted(enriched_df["sector"].dropna().unique().tolist())
    selected_sector = st.sidebar.selectbox("Sector Filter", sectors)

    # Apply Screen Logic
    filter_params = {
        "min_pe": pe_range[0],
        "max_pe": pe_range[1],
        "min_roe": min_roe,
        "max_debt_equity": max_de,
        "min_market_cap": min_market_cap,
        "min_rsi": rsi_range[0],
        "max_rsi": rsi_range[1],
        "sector": selected_sector,
    }

    screened_df = apply_screener_filters(enriched_df, filter_params)

    # Summary Metrics
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Universe Total", len(tickers))
    c2.metric("Qualifying Stocks", len(screened_df))
    c3.metric(
        "Avg Qualifying P/E",
        f"{screened_df['trailingPE'].mean():.1f}"
        if not screened_df.empty
        else "N/A",
    )
    c4.metric(
        "Avg Qualifying ROE",
        f"{screened_df['returnOnEquityPct'].mean():.1f}%"
        if not screened_df.empty
        else "N/A",
    )

    st.divider()

    # ---------------------------------------------------------
    # TABULAR AND GRAPHICAL VIEWS
    # ---------------------------------------------------------
    tab1, tab2, tab3 = st.tabs([
        "Screened Stock Table",
        "Relative Valuation & Composite Scores",
        "Sector Breakdown & Multiples",
    ])

    with tab1:
      st.subheader("Filtered Equity Universe")
      if screened_df.empty:
        st.warning("No stocks match the current filter criteria.")
      else:
        # Display Table with key formatted columns
        display_cols = [
            "symbol",
            "shortName",
            "sector",
            "currentPrice",
            "marketCapBillions",
            "trailingPE",
            "priceToBook",
            "returnOnEquityPct",
            "debtToEquity",
            "rsi_14",
            "compositeScore",
        ]
        st.dataframe(
            screened_df[display_cols].style.format({
                "currentPrice": "{:.2f}",
                "marketCapBillions": "{:.2f}B",
                "trailingPE": "{:.2f}",
                "priceToBook": "{:.2f}",
                "returnOnEquityPct": "{:.1f}%",
                "debtToEquity": "{:.1f}",
                "rsi_14": "{:.1f}",
                "compositeScore": "{:.1f}",
            }),
            use_container_width=True,
        )

    with tab2:
      st.subheader("Value & Quality Composite Rank vs P/E Multiple")
      if not screened_df.empty:
        fig_scatter = px.scatter(
            screened_df,
            x="trailingPE",
            y="compositeScore",
            size="marketCapBillions",
            color="sector",
            hover_name="symbol",
            text="symbol",
            title=(
                "Composite Rank Score vs Trailing P/E (Bubble Size = Market"
                " Cap)"
            ),
            labels={
                "trailingPE": "Trailing P/E Ratio",
                "compositeScore": "Composite Value & Quality Score (0-100)",
            },
        )
        st.plotly_chart(fig_scatter, use_container_width=True)

    with tab3:
      st.subheader("Sector P/E Benchmarks")
      if not enriched_df.empty:
        fig_bar = px.bar(
            enriched_df,
            x="symbol",
            y="trailingPE",
            color="sector",
            title="Trailing P/E Across Analyzed Universe",
            labels={"trailingPE": "Trailing P/E", "symbol": "Stock Ticker"},
        )
        st.plotly_chart(fig_bar, use_container_width=True)

  except Exception as e:
    st.error(f"Error running screener analytics: {e}")
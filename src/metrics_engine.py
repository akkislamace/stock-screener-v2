import numpy as np
import pandas as pd
import yfinance as yf


def calculate_technical_indicators(prices_df):
  """Computes 14-day RSI, 50-day SMA, and 200-day SMA for price series."""
  indicators = {}

  for symbol in prices_df.columns:
    series = prices_df[symbol].dropna()
    if len(series) < 14:
      continue

    # Price change & gains/losses
    delta = series.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()

    # Relative Strength & RSI
    rs = gain / loss.replace(0, np.nan)
    rsi = 100 - (100 / (1 + rs))

    # Moving Averages
    sma_50 = series.rolling(window=min(50, len(series))).mean()
    sma_200 = series.rolling(window=min(200, len(series))).mean()

    latest_price = series.iloc[-1]
    indicators[symbol] = {
        "latest_price": round(latest_price, 2),
        "rsi_14": round(rsi.iloc[-1], 2) if not rsi.empty else np.nan,
        "sma_50": round(sma_50.iloc[-1], 2) if not sma_50.empty else np.nan,
        "sma_200": round(sma_200.iloc[-1], 2) if not sma_200.empty else np.nan,
        "above_sma_200": (
            latest_price > sma_200.iloc[-1] if not sma_200.empty else False
        ),
    }

  return pd.DataFrame(indicators).T


def enrich_with_sector_benchmarks_and_scores(df):
  """Calculates sector median valuation metrics, sector discount/premium %,

  and computes a composite Value & Quality Score (0-100).
  """
  if df.empty:
    return df

  # 1. Compute Sector Median P/E
  sector_medians = df.groupby("sector")["trailingPE"].transform("median")
  df["sectorMedianPE"] = sector_medians

  # Relative Valuation (% relative to sector median P/E)
  df["peVsSectorMedianPct"] = (
      (df["trailingPE"] - df["sectorMedianPE"]) / df["sectorMedianPE"]
  ) * 100

  # 2. Composite Value & Quality Score (0 - 100 Rank)
  # Low P/E (+), High ROE (+), Low Debt/Equity (+)
  pe_score = (1 - df["trailingPE"].rank(pct=True, ascending=True)).fillna(0.5)
  roe_score = df["returnOnEquityPct"].rank(pct=True, ascending=True).fillna(0.5)
  de_score = (1 - df["debtToEquity"].rank(pct=True, ascending=True)).fillna(
      0.5
  )

  composite_rank = (pe_score * 0.40) + (roe_score * 0.40) + (de_score * 0.20)
  df["compositeScore"] = (composite_rank * 100).round(1)

  return df
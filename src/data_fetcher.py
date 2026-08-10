import numpy as np
import pandas as pd
import yfinance as yf
from src.database import get_engine


def fetch_company_fundamentals(tickers):
  """Fetches key fundamental ratios, valuation multiples, and company metadata

  from Yahoo Finance.
  """
  if isinstance(tickers, str):
    tickers = [t.strip().upper() for t in tickers.split(",") if t.strip()]

  records = []

  for symbol in tickers:
    try:
      ticker_obj = yf.Ticker(symbol)
      info = ticker_obj.info

      # Extract fundamentals with clean fallback values
      record = {
          "symbol": symbol,
          "shortName": info.get("shortName", symbol),
          "sector": info.get("sector", "Unknown"),
          "industry": info.get("industry", "Unknown"),
          "marketCap": info.get("marketCap", np.nan),
          "currentPrice": info.get("currentPrice", info.get("previousClose")),
          "trailingPE": info.get("trailingPE", np.nan),
          "forwardPE": info.get("forwardPE", np.nan),
          "priceToBook": info.get("priceToBook", np.nan),
          "enterpriseToEbitda": info.get("enterpriseToEbitda", np.nan),
          "returnOnEquity": info.get("returnOnEquity", np.nan),
          "debtToEquity": info.get("debtToEquity", np.nan),
          "dividendYield": info.get("dividendYield", 0.0),
          "revenueGrowth": info.get("revenueGrowth", np.nan),
          "profitMargins": info.get("profitMargins", np.nan),
      }
      records.append(record)
    except Exception as e:
      print(f"Error fetching fundamental data for {symbol}: {e}")

  df = pd.DataFrame(records)

  # Scale market cap to Billions for easy human readability
  if "marketCap" in df.columns:
    df["marketCapBillions"] = df["marketCap"] / 1e9

  # Scale ratios expressed as decimals (e.g. ROE = 0.15 -> 15%)
  if "returnOnEquity" in df.columns:
    df["returnOnEquityPct"] = df["returnOnEquity"] * 100

  # Persist fundamental universe to SQLite
  if not df.empty:
    engine = get_engine()
    df.to_sql(
        "company_fundamentals", con=engine, if_exists="replace", index=False
    )

  return df
import numpy as np
import pandas as pd


def apply_screener_filters(df, filters):
  """Applies user-defined slider and dropdown filters across fundamental and technical metrics.

  Parameters:
  -----------
  df : pd.DataFrame
      Enriched dataset with fundamental and technical indicators
  filters : dict
      Dictionary of filter conditions (e.g., {'min_pe': 0, 'max_pe': 30, ...})

  Returns:
  --------
  filtered_df : pd.DataFrame
  """
  filtered = df.copy()

  # Valuation Multiples Filters
  if "min_pe" in filters and "max_pe" in filters:
    filtered = filtered[
        (filtered["trailingPE"] >= filters["min_pe"])
        & (filtered["trailingPE"] <= filters["max_pe"])
    ]

  if "max_pb" in filters:
    filtered = filtered[filtered["priceToBook"] <= filters["max_pb"]]

  # Profitability & Financial Health Filters
  if "min_roe" in filters:
    filtered = filtered[filtered["returnOnEquityPct"] >= filters["min_roe"]]

  if "max_debt_equity" in filters:
    filtered = filtered[filtered["debtToEquity"] <= filters["max_debt_equity"]]

  # Market Cap Filter (in Billions)
  if "min_market_cap" in filters:
    filtered = filtered[
        filtered["marketCapBillions"] >= filters["min_market_cap"]
    ]

  # Sector Filter
  if "sector" in filters and filters["sector"] != "All":
    filtered = filtered[filtered["sector"] == filters["sector"]]

  # Technical RSI Filter
  if "min_rsi" in filters and "max_rsi" in filters and "rsi_14" in filtered.columns:
    filtered = filtered[
        (filtered["rsi_14"] >= filters["min_rsi"])
        & (filtered["rsi_14"] <= filters["max_rsi"])
    ]

  # Sort by Composite Score descending
  if "compositeScore" in filtered.columns:
    filtered = filtered.sort_values(by="compositeScore", ascending=False)

  return filtered
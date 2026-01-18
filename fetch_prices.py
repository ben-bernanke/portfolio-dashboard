import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta

# Define tickers
tickers = ["XOM", "FTI", "OIH", "SPY", "XLE"]

# Calculate date range (last 1 year)
end_date = datetime.today()
start_date = end_date - timedelta(days=365)

# Fetch data for each ticker individually to avoid caching issues
print("Fetching price data...")
close_prices = pd.DataFrame()

for ticker in tickers:
    print(f"  Downloading {ticker}...")
    stock = yf.Ticker(ticker)
    hist = stock.history(start=start_date, end=end_date)
    close_prices[ticker] = hist["Close"]

# Ensure column order matches our ticker list
close_prices = close_prices[tickers]

# Print first 10 rows
print("\n" + "=" * 60)
print("First 10 rows:")
print("=" * 60)
print(close_prices.head(10))

# Print last 10 rows
print("\n" + "=" * 60)
print("Last 10 rows:")
print("=" * 60)
print(close_prices.tail(10))

# Save to CSV
close_prices.to_csv("price_data.csv")
print("\n" + "=" * 60)
print("Data saved to price_data.csv")
print(f"Total rows: {len(close_prices)}")

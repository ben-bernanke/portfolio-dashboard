import pandas as pd
import numpy as np

# Read price data
df = pd.read_csv("price_data.csv", index_col=0, parse_dates=True)

# Calculate daily returns
daily_returns = df.pct_change().dropna()

# Number of trading days
trading_days = len(daily_returns)

# Risk-free rate (annual)
risk_free_rate = 4.5

# Calculate metrics for each ticker
metrics = []

for ticker in df.columns:
    prices = df[ticker]
    returns = daily_returns[ticker]

    # Total Return (%)
    total_return = (prices.iloc[-1] / prices.iloc[0] - 1) * 100

    # Annualized Return (%)
    annualized_return = ((1 + total_return / 100) ** (252 / trading_days) - 1) * 100

    # Annualized Volatility (%)
    annualized_volatility = returns.std() * np.sqrt(252) * 100

    # Sharpe Ratio
    excess_return = annualized_return - risk_free_rate
    sharpe_ratio = excess_return / annualized_volatility if annualized_volatility != 0 else 0

    # Maximum Drawdown (%)
    running_max = prices.cummax()
    drawdown = (prices - running_max) / running_max * 100
    max_drawdown = drawdown.min()

    # Best Single Day (%)
    best_day = returns.max() * 100

    # Worst Single Day (%)
    worst_day = returns.min() * 100

    metrics.append({
        "Ticker": ticker,
        "Total Return (%)": total_return,
        "Annualized Return (%)": annualized_return,
        "Annualized Volatility (%)": annualized_volatility,
        "Sharpe Ratio": sharpe_ratio,
        "Maximum Drawdown (%)": max_drawdown,
        "Best Day (%)": best_day,
        "Worst Day (%)": worst_day
    })

# Create DataFrame
metrics_df = pd.DataFrame(metrics)
metrics_df.set_index("Ticker", inplace=True)

# Display formatted table
print("\n" + "=" * 80)
print("PORTFOLIO METRICS SUMMARY")
print(f"Period: {df.index[0].strftime('%Y-%m-%d')} to {df.index[-1].strftime('%Y-%m-%d')}")
print(f"Trading Days: {trading_days} | Risk-Free Rate: {risk_free_rate}%")
print("=" * 80)

# Format and print each metric
print(f"\n{'Ticker':<8} {'Total Ret':>10} {'Ann. Ret':>10} {'Ann. Vol':>10} {'Sharpe':>8} {'Max DD':>10} {'Best Day':>10} {'Worst Day':>10}")
print("-" * 80)

for ticker in metrics_df.index:
    row = metrics_df.loc[ticker]
    print(f"{ticker:<8} "
          f"{row['Total Return (%)']:>9.2f}% "
          f"{row['Annualized Return (%)']:>9.2f}% "
          f"{row['Annualized Volatility (%)']:>9.2f}% "
          f"{row['Sharpe Ratio']:>8.2f} "
          f"{row['Maximum Drawdown (%)']:>9.2f}% "
          f"{row['Best Day (%)']:>9.2f}% "
          f"{row['Worst Day (%)']:>9.2f}%")

print("-" * 80)

# Find best and worst performers
best_performer = metrics_df["Total Return (%)"].idxmax()
worst_performer = metrics_df["Total Return (%)"].idxmin()
lowest_vol = metrics_df["Annualized Volatility (%)"].idxmin()
highest_sharpe = metrics_df["Sharpe Ratio"].idxmax()

print(f"\nHighlights:")
print(f"  Best Total Return:    {best_performer} ({metrics_df.loc[best_performer, 'Total Return (%)']:.2f}%)")
print(f"  Worst Total Return:   {worst_performer} ({metrics_df.loc[worst_performer, 'Total Return (%)']:.2f}%)")
print(f"  Lowest Volatility:    {lowest_vol} ({metrics_df.loc[lowest_vol, 'Annualized Volatility (%)']:.2f}%)")
print(f"  Highest Sharpe Ratio: {highest_sharpe} ({metrics_df.loc[highest_sharpe, 'Sharpe Ratio']:.2f})")
print("=" * 80 + "\n")

# Save to CSV
metrics_df.to_csv("metrics_summary.csv")
print("Metrics saved to metrics_summary.csv")

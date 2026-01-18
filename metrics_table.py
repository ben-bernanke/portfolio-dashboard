import pandas as pd
import plotly.graph_objects as go
import webbrowser
import os

# Read metrics data
df = pd.read_csv("metrics_summary.csv", index_col=0)

# Define which columns are "higher is better" vs "lower is better"
higher_is_better = ["Total Return (%)", "Annualized Return (%)", "Sharpe Ratio", "Best Day (%)"]
lower_is_better = ["Annualized Volatility (%)", "Maximum Drawdown (%)", "Worst Day (%)"]

# Find best values for each column
best_values = {}
for col in df.columns:
    if col in higher_is_better:
        best_values[col] = df[col].idxmax()
    elif col in lower_is_better:
        if col == "Annualized Volatility (%)":
            best_values[col] = df[col].idxmin()
        else:
            best_values[col] = df[col].idxmax()  # Least negative

# Format values and apply styling
def format_value(val, col, ticker):
    is_best = best_values.get(col) == ticker

    if col == "Sharpe Ratio":
        formatted = f"{val:.2f}"
    else:
        formatted = f"{val:.1f}%"

    if is_best:
        formatted = f"<b>{formatted}</b>"

    return formatted

# Color gradient functions
def green_gradient(intensity):
    """Return green color based on intensity (0-1), darker = more intense"""
    # Range from light green to darker green
    r = int(200 - intensity * 120)
    g = int(235 - intensity * 50)
    b = int(200 - intensity * 120)
    return f"rgb({r}, {g}, {b})"

def red_gradient(intensity):
    """Return red color based on intensity (0-1), darker = more intense"""
    # Range from light red to darker red
    r = int(255 - intensity * 40)
    g = int(220 - intensity * 140)
    b = int(220 - intensity * 140)
    return f"rgb({r}, {g}, {b})"

# Columns that get color treatment
green_cols = ["Total Return (%)", "Annualized Return (%)", "Best Day (%)"]
red_cols = ["Maximum Drawdown (%)", "Worst Day (%)"]

# Calculate min/max for scaling gradients
col_ranges = {}
for col in green_cols + red_cols:
    col_ranges[col] = {
        "min": df[col].min(),
        "max": df[col].max()
    }

def get_cell_color(val, col, row_idx):
    """Get cell color based on column type and value"""
    # Base alternating row colors
    base_color = "white" if row_idx % 2 == 0 else "#f8f9fa"

    if col in green_cols:
        if val > 0:
            # Positive values get green gradient
            max_val = col_ranges[col]["max"]
            intensity = val / max_val if max_val > 0 else 0
            intensity = min(1, max(0, intensity))
            return green_gradient(intensity * 0.7)  # Cap at 70% intensity
        elif val < 0:
            # Negative values get red gradient
            min_val = col_ranges[col]["min"]
            intensity = val / min_val if min_val < 0 else 0
            intensity = min(1, max(0, intensity))
            return red_gradient(intensity * 0.7)
        else:
            return base_color

    elif col in red_cols:
        # These are always negative, use red tones
        # More negative = darker red
        min_val = col_ranges[col]["min"]
        if min_val < 0:
            intensity = val / min_val  # Both negative, so this is 0-1
            intensity = min(1, max(0, intensity))
            return red_gradient(intensity * 0.7)
        return base_color

    else:
        # No color treatment for other columns
        return base_color

# Build formatted values and colors
tickers = df.index.tolist()
columns = df.columns.tolist()

# Prepare header with cleaner names
header_map = {
    "Total Return (%)": "Total<br>Return",
    "Annualized Return (%)": "Annualized<br>Return",
    "Annualized Volatility (%)": "Annualized<br>Volatility",
    "Sharpe Ratio": "Sharpe<br>Ratio",
    "Maximum Drawdown (%)": "Max<br>Drawdown",
    "Best Day (%)": "Best<br>Day",
    "Worst Day (%)": "Worst<br>Day"
}

headers = ["Ticker"] + [header_map.get(col, col) for col in columns]

# Build cell values and colors
cell_values = [tickers]  # First column is tickers
cell_colors = []

# Ticker column with alternating background
ticker_colors = ["white" if i % 2 == 0 else "#f8f9fa" for i in range(len(tickers))]
cell_colors.append(ticker_colors)

for col in columns:
    col_values = []
    col_colors = []
    for row_idx, ticker in enumerate(tickers):
        val = df.loc[ticker, col]
        col_values.append(format_value(val, col, ticker))
        col_colors.append(get_cell_color(val, col, row_idx))
    cell_values.append(col_values)
    cell_colors.append(col_colors)

# Create the table
fig = go.Figure(data=[go.Table(
    columnwidth=[60] + [80] * len(columns),
    header=dict(
        values=headers,
        fill_color="#1e3a5f",  # Dark navy
        font=dict(color="white", size=13, family="Arial"),
        align="center",
        height=40,
        line=dict(color="#1e3a5f", width=1)
    ),
    cells=dict(
        values=cell_values,
        fill_color=cell_colors,
        font=dict(color="#212529", size=12, family="Arial"),
        align=["left"] + ["center"] * len(columns),
        height=35,
        line=dict(color="#e9ecef", width=1)
    )
)])

# Update layout
fig.update_layout(
    title=dict(
        text="Portfolio Metrics Summary",
        font=dict(size=24, color="#1e3a5f", family="Arial"),
        x=0.5,
        xanchor="center"
    ),
    margin=dict(l=20, r=20, t=80, b=20),
    paper_bgcolor="white",
    height=350
)

# Save to HTML
output_file = "metrics_table.html"
fig.write_html(output_file)
print(f"Table saved to {output_file}")

# Open in browser
file_path = os.path.abspath(output_file)
webbrowser.open(f"file://{file_path}")
print("Opening table in browser...")

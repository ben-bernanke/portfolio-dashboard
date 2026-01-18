import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import webbrowser
import os

# Read price data
df = pd.read_csv("price_data.csv", index_col=0, parse_dates=True)

# Calculate running maximum (peak) for each ticker
running_max = df.cummax()

# Calculate drawdown as percentage decline from peak
drawdowns = (df - running_max) / running_max * 100

# Define red color scheme for each ticker (different shades/tones)
colors = {
    "XOM": "rgba(220, 38, 38, 0.7)",   # Red
    "FTI": "rgba(185, 28, 28, 0.7)",   # Dark red
    "OIH": "rgba(239, 68, 68, 0.7)",   # Light red
    "SPY": "rgba(153, 27, 27, 0.7)",   # Maroon
    "XLE": "rgba(127, 29, 29, 0.7)"    # Deep red
}

fill_colors = {
    "XOM": "rgba(220, 38, 38, 0.3)",
    "FTI": "rgba(185, 28, 28, 0.3)",
    "OIH": "rgba(239, 68, 68, 0.3)",
    "SPY": "rgba(153, 27, 27, 0.3)",
    "XLE": "rgba(127, 29, 29, 0.3)"
}

# Create subplots - one for each ticker
fig = make_subplots(
    rows=5, cols=1,
    shared_xaxes=True,
    vertical_spacing=0.05,
    subplot_titles=list(drawdowns.columns)
)

# Add area trace for each ticker
for i, ticker in enumerate(drawdowns.columns, start=1):
    fig.add_trace(
        go.Scatter(
            x=drawdowns.index,
            y=drawdowns[ticker],
            mode="lines",
            name=ticker,
            line=dict(color=colors.get(ticker), width=1),
            fill="tozeroy",
            fillcolor=fill_colors.get(ticker),
            hovertemplate=f"<b>{ticker}</b><br>" +
                          "Date: %{x|%Y-%m-%d}<br>" +
                          "Drawdown: %{y:.2f}%<extra></extra>"
        ),
        row=i, col=1
    )

    # Update y-axis for each subplot
    fig.update_yaxes(
        title_text="Drawdown %" if i == 2 else "",
        ticksuffix="%",
        range=[drawdowns[ticker].min() * 1.1, 5],
        showgrid=True,
        gridcolor="#f5e6e6",
        zeroline=True,
        zerolinecolor="#dc2626",
        zerolinewidth=1,
        row=i, col=1
    )

# Update layout
fig.update_layout(
    title=dict(
        text="Drawdown Analysis: Peak-to-Trough Declines",
        font=dict(size=24, color="#7f1d1d"),
        x=0.5,
        xanchor="center"
    ),
    xaxis5=dict(
        title="Date",
        showgrid=True,
        gridcolor="#f5e6e6",
        tickformat="%b %Y"
    ),
    plot_bgcolor="#fef2f2",
    paper_bgcolor="white",
    hovermode="x unified",
    height=900,
    margin=dict(l=60, r=40, t=100, b=60),
    showlegend=False
)

# Update all x-axes grid
for i in range(1, 6):
    fig.update_xaxes(showgrid=True, gridcolor="#f5e6e6", row=i, col=1)

# Save to HTML file
output_file = "drawdown_chart.html"
fig.write_html(output_file)
print(f"Chart saved to {output_file}")

# Print summary statistics
print("\nDrawdown Summary:")
print("-" * 50)
for ticker in drawdowns.columns:
    max_dd = drawdowns[ticker].min()
    avg_dd = drawdowns[ticker].mean()
    print(f"{ticker}: Max Drawdown = {max_dd:.2f}%, Avg Drawdown = {avg_dd:.2f}%")

# Open in browser
file_path = os.path.abspath(output_file)
webbrowser.open(f"file://{file_path}")
print("\nOpening chart in browser...")

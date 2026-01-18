import pandas as pd
import plotly.graph_objects as go
import webbrowser
import os

# Read price data
df = pd.read_csv("price_data.csv", index_col=0, parse_dates=True)

# Calculate cumulative returns (growth of $1 invested)
cumulative_returns = df / df.iloc[0]

# Define colors for each ticker
colors = {
    "XOM": "#007AFF",
    "FTI": "#00A86B",
    "OIH": "#EA4335",
    "SPY": "#6B7280",
    "XLE": "#FFC107"
}
# Create figure
fig = go.Figure()

# Add a trace for each ticker
for ticker in cumulative_returns.columns:
    fig.add_trace(go.Scatter(
        x=cumulative_returns.index,
        y=cumulative_returns[ticker],
        mode="lines",
        name=ticker,
        line=dict(color=colors.get(ticker, "#000000"), width=2),
        hovertemplate=f"<b>{ticker}</b><br>" +
                      "Date: %{x|%Y-%m-%d}<br>" +
                      "Value: $%{y:.2f}<extra></extra>"
    ))

# Update layout for professional appearance
fig.update_layout(
    title=dict(
        text="1-Year Performance Comparison",
        font=dict(size=24, color="#1a1a1a"),
        x=0.5,
        xanchor="center"
    ),
    xaxis=dict(
        title="Date",
        showgrid=True,
        gridcolor="#e5e5e5",
        linecolor="#cccccc",
        tickformat="%b %Y"
    ),
    yaxis=dict(
        title="Growth of $1 Invested",
        showgrid=True,
        gridcolor="#e5e5e5",
        linecolor="#cccccc",
        tickprefix="$",
        tickformat=".2f"
    ),
    legend=dict(
        orientation="h",
        yanchor="bottom",
        y=1.02,
        xanchor="center",
        x=0.5,
        bgcolor="rgba(255,255,255,0.8)",
        bordercolor="#cccccc",
        borderwidth=1
    ),
    plot_bgcolor="white",
    paper_bgcolor="white",
    hovermode="x unified",
    margin=dict(l=60, r=40, t=100, b=60)
)

# Add a horizontal line at $1.00 for reference
fig.add_hline(y=1.0, line_dash="dash", line_color="#999999", line_width=1)

# Save to HTML file
output_file = "performance_chart.html"
fig.write_html(output_file)
print(f"Chart saved to {output_file}")

# Open in browser
file_path = os.path.abspath(output_file)
webbrowser.open(f"file://{file_path}")
print("Opening chart in browser...")

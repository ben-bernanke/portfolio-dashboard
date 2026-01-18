import streamlit as st
import pandas as pd
import numpy as np
import yfinance as yf
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta

# Page configuration
st.set_page_config(
    page_title="Portfolio Analysis Dashboard",
    page_icon="📈",
    layout="wide"
)

# Custom CSS for professional styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #1e3a5f;
        margin-bottom: 0.5rem;
    }
    .section-header {
        font-size: 1.5rem;
        font-weight: 600;
        color: #1e3a5f;
        margin-top: 1rem;
        margin-bottom: 0.5rem;
        padding-bottom: 0.5rem;
        border-bottom: 2px solid #e9ecef;
    }
    .metric-card {
        background-color: #f8f9fa;
        border-radius: 0.5rem;
        padding: 1rem;
    }
</style>
""", unsafe_allow_html=True)

# Title
st.markdown('<p class="main-header">📈 Portfolio Analysis Dashboard</p>', unsafe_allow_html=True)

# Sidebar
st.sidebar.header("Settings")

# Ticker input
default_tickers = "AAPL, MSFT, GOOGL, SPY"
ticker_input = st.sidebar.text_input(
    "Tickers (comma-separated)",
    value=default_tickers,
    help="Enter stock tickers separated by commas"
)

# Parse tickers
tickers = [t.strip().upper() for t in ticker_input.split(",") if t.strip()]

# Date range selector
st.sidebar.subheader("Date Range")
col1, col2 = st.sidebar.columns(2)

default_end = datetime.today()
default_start = default_end - timedelta(days=365)

start_date = col1.date_input("Start", value=default_start)
end_date = col2.date_input("End", value=default_end)

# Risk-free rate input
risk_free_rate = st.sidebar.number_input(
    "Risk-Free Rate (%)",
    value=4.5,
    min_value=0.0,
    max_value=20.0,
    step=0.1,
    help="Annual risk-free rate for Sharpe ratio calculation"
)

# Refresh button
refresh = st.sidebar.button("🔄 Refresh Data", type="primary", use_container_width=True)

# Initialize session state for data
if 'price_data' not in st.session_state:
    st.session_state.price_data = None
    st.session_state.last_fetch = None

# Fetch data function
@st.cache_data(ttl=300)  # Cache for 5 minutes
def fetch_price_data(tickers, start, end):
    """Fetch price data for given tickers"""
    close_prices = pd.DataFrame()
    failed = []

    for ticker in tickers:
        try:
            stock = yf.Ticker(ticker)
            hist = stock.history(start=start, end=end)
            if not hist.empty:
                close_prices[ticker] = hist["Close"]
            else:
                failed.append(ticker)
        except Exception as e:
            failed.append(ticker)

    return close_prices, failed

# Calculate metrics function
def calculate_metrics(df, risk_free_rate):
    """Calculate portfolio metrics for each ticker"""
    daily_returns = df.pct_change().dropna()
    trading_days = len(daily_returns)

    metrics = []
    for ticker in df.columns:
        prices = df[ticker].dropna()
        returns = daily_returns[ticker].dropna()

        if len(prices) < 2:
            continue

        # Total Return
        total_return = (prices.iloc[-1] / prices.iloc[0] - 1) * 100

        # Annualized Return
        ann_return = ((1 + total_return / 100) ** (252 / trading_days) - 1) * 100

        # Annualized Volatility
        ann_vol = returns.std() * np.sqrt(252) * 100

        # Sharpe Ratio
        sharpe = (ann_return - risk_free_rate) / ann_vol if ann_vol != 0 else 0

        # Maximum Drawdown
        running_max = prices.cummax()
        drawdown = (prices - running_max) / running_max * 100
        max_dd = drawdown.min()

        # Best/Worst Day
        best_day = returns.max() * 100
        worst_day = returns.min() * 100

        metrics.append({
            "Ticker": ticker,
            "Total Return (%)": total_return,
            "Ann. Return (%)": ann_return,
            "Ann. Volatility (%)": ann_vol,
            "Sharpe Ratio": sharpe,
            "Max Drawdown (%)": max_dd,
            "Best Day (%)": best_day,
            "Worst Day (%)": worst_day
        })

    return pd.DataFrame(metrics)

# Create performance chart
def create_performance_chart(df):
    """Create cumulative returns line chart"""
    cumulative_returns = df / df.iloc[0]

    colors = ["#007AFF", "#00A86B", "#EA4335", "#6B7280", "#FFC107", "#9333EA", "#F97316"]

    fig = go.Figure()

    for i, ticker in enumerate(cumulative_returns.columns):
        fig.add_trace(go.Scatter(
            x=cumulative_returns.index,
            y=cumulative_returns[ticker],
            mode="lines",
            name=ticker,
            line=dict(color=colors[i % len(colors)], width=2),
            hovertemplate=f"<b>{ticker}</b><br>Date: %{{x|%Y-%m-%d}}<br>Value: $%{{y:.2f}}<extra></extra>"
        ))

    fig.add_hline(y=1.0, line_dash="dash", line_color="#999999", line_width=1)

    fig.update_layout(
        title=None,
        xaxis=dict(title="Date", showgrid=True, gridcolor="#e5e5e5"),
        yaxis=dict(title="Growth of $1 Invested", showgrid=True, gridcolor="#e5e5e5", tickprefix="$"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
        plot_bgcolor="white",
        paper_bgcolor="white",
        hovermode="x unified",
        height=400,
        margin=dict(l=60, r=40, t=40, b=60)
    )

    return fig

# Create drawdown chart
def create_drawdown_chart(df):
    """Create drawdown area chart"""
    running_max = df.cummax()
    drawdowns = (df - running_max) / running_max * 100

    colors = [
        "rgba(220, 38, 38, 0.8)",
        "rgba(185, 28, 28, 0.8)",
        "rgba(239, 68, 68, 0.8)",
        "rgba(153, 27, 27, 0.8)",
        "rgba(127, 29, 29, 0.8)"
    ]

    fill_colors = [
        "rgba(220, 38, 38, 0.3)",
        "rgba(185, 28, 28, 0.3)",
        "rgba(239, 68, 68, 0.3)",
        "rgba(153, 27, 27, 0.3)",
        "rgba(127, 29, 29, 0.3)"
    ]

    num_tickers = len(drawdowns.columns)
    fig = make_subplots(
        rows=num_tickers, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.05,
        subplot_titles=list(drawdowns.columns)
    )

    for i, ticker in enumerate(drawdowns.columns, start=1):
        fig.add_trace(
            go.Scatter(
                x=drawdowns.index,
                y=drawdowns[ticker],
                mode="lines",
                name=ticker,
                line=dict(color=colors[i % len(colors) - 1], width=1),
                fill="tozeroy",
                fillcolor=fill_colors[i % len(fill_colors) - 1],
                hovertemplate=f"<b>{ticker}</b><br>Date: %{{x|%Y-%m-%d}}<br>Drawdown: %{{y:.2f}}%<extra></extra>"
            ),
            row=i, col=1
        )

        fig.update_yaxes(
            ticksuffix="%",
            showgrid=True,
            gridcolor="#f5e6e6",
            zeroline=True,
            zerolinecolor="#dc2626",
            zerolinewidth=1,
            row=i, col=1
        )

    fig.update_layout(
        title=None,
        plot_bgcolor="#fef2f2",
        paper_bgcolor="white",
        hovermode="x unified",
        height=150 * num_tickers + 50,
        margin=dict(l=60, r=40, t=40, b=60),
        showlegend=False
    )

    for i in range(1, num_tickers + 1):
        fig.update_xaxes(showgrid=True, gridcolor="#f5e6e6", row=i, col=1)

    return fig

# Create metrics table
def create_metrics_table(metrics_df):
    """Create formatted metrics table"""
    # Format values
    formatted_df = metrics_df.copy()
    formatted_df["Total Return (%)"] = formatted_df["Total Return (%)"].apply(lambda x: f"{x:.1f}%")
    formatted_df["Ann. Return (%)"] = formatted_df["Ann. Return (%)"].apply(lambda x: f"{x:.1f}%")
    formatted_df["Ann. Volatility (%)"] = formatted_df["Ann. Volatility (%)"].apply(lambda x: f"{x:.1f}%")
    formatted_df["Sharpe Ratio"] = formatted_df["Sharpe Ratio"].apply(lambda x: f"{x:.2f}")
    formatted_df["Max Drawdown (%)"] = formatted_df["Max Drawdown (%)"].apply(lambda x: f"{x:.1f}%")
    formatted_df["Best Day (%)"] = formatted_df["Best Day (%)"].apply(lambda x: f"{x:.1f}%")
    formatted_df["Worst Day (%)"] = formatted_df["Worst Day (%)"].apply(lambda x: f"{x:.1f}%")

    return formatted_df

# Main logic
if refresh or st.session_state.price_data is None:
    if tickers:
        with st.spinner("Fetching price data..."):
            price_data, failed = fetch_price_data(tickers, start_date, end_date)

            if failed:
                st.warning(f"Failed to fetch data for: {', '.join(failed)}")

            if not price_data.empty:
                st.session_state.price_data = price_data
                st.session_state.last_fetch = datetime.now()
            else:
                st.error("No data available for the selected tickers and date range.")
    else:
        st.error("Please enter at least one ticker symbol.")

# Display dashboard if data is available
if st.session_state.price_data is not None and not st.session_state.price_data.empty:
    df = st.session_state.price_data

    # Show last fetch time
    if st.session_state.last_fetch:
        st.sidebar.caption(f"Last updated: {st.session_state.last_fetch.strftime('%Y-%m-%d %H:%M:%S')}")

    # Quick stats row
    st.markdown("---")
    col1, col2, col3, col4 = st.columns(4)

    daily_returns = df.pct_change().dropna()

    with col1:
        best_performer = ((df.iloc[-1] / df.iloc[0] - 1) * 100).idxmax()
        best_return = ((df.iloc[-1] / df.iloc[0] - 1) * 100).max()
        st.metric("Best Performer", best_performer, f"{best_return:.1f}%")

    with col2:
        worst_performer = ((df.iloc[-1] / df.iloc[0] - 1) * 100).idxmin()
        worst_return = ((df.iloc[-1] / df.iloc[0] - 1) * 100).min()
        st.metric("Worst Performer", worst_performer, f"{worst_return:.1f}%")

    with col3:
        avg_vol = (daily_returns.std() * np.sqrt(252) * 100).mean()
        st.metric("Avg Volatility", f"{avg_vol:.1f}%")

    with col4:
        st.metric("Trading Days", len(daily_returns))

    # Section 1: Performance
    st.markdown('<p class="section-header">📊 Performance</p>', unsafe_allow_html=True)
    performance_chart = create_performance_chart(df)
    st.plotly_chart(performance_chart, use_container_width=True)

    # Section 2: Risk Analysis
    st.markdown('<p class="section-header">⚠️ Risk Analysis</p>', unsafe_allow_html=True)
    drawdown_chart = create_drawdown_chart(df)
    st.plotly_chart(drawdown_chart, use_container_width=True)

    # Section 3: Metrics
    st.markdown('<p class="section-header">📋 Metrics Summary</p>', unsafe_allow_html=True)

    metrics_df = calculate_metrics(df, risk_free_rate)
    formatted_metrics = create_metrics_table(metrics_df)

    # Style the dataframe
    st.dataframe(
        formatted_metrics,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Ticker": st.column_config.TextColumn("Ticker", width="small"),
            "Total Return (%)": st.column_config.TextColumn("Total Return", width="medium"),
            "Ann. Return (%)": st.column_config.TextColumn("Ann. Return", width="medium"),
            "Ann. Volatility (%)": st.column_config.TextColumn("Ann. Volatility", width="medium"),
            "Sharpe Ratio": st.column_config.TextColumn("Sharpe Ratio", width="small"),
            "Max Drawdown (%)": st.column_config.TextColumn("Max Drawdown", width="medium"),
            "Best Day (%)": st.column_config.TextColumn("Best Day", width="small"),
            "Worst Day (%)": st.column_config.TextColumn("Worst Day", width="small"),
        }
    )

    # Download buttons
    st.markdown("---")
    col1, col2 = st.columns(2)

    with col1:
        csv_prices = df.to_csv()
        st.download_button(
            label="📥 Download Price Data (CSV)",
            data=csv_prices,
            file_name="price_data.csv",
            mime="text/csv"
        )

    with col2:
        csv_metrics = metrics_df.to_csv(index=False)
        st.download_button(
            label="📥 Download Metrics (CSV)",
            data=csv_metrics,
            file_name="metrics_summary.csv",
            mime="text/csv"
        )

else:
    st.info("👆 Enter tickers and click 'Refresh Data' to load the dashboard.")

# Footer
st.sidebar.markdown("---")
st.sidebar.caption("Built with Streamlit & Plotly")

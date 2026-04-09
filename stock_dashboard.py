"""
============================================================
  INDIAN STOCK MARKET DASHBOARD
  Built with: yfinance | pandas | plotly
  Author: Your Name | B.Tech CSE '26 | CAT Aspirant

  HOW TO RUN:
  1. Install dependencies:
     pip install yfinance pandas plotly

  2. Run the script:
     python stock_dashboard.py

  3. Your browser will open with the interactive dashboard.
============================================================
"""

import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import yfinance as yf
from datetime import datetime, timedelta


# ─────────────────────────────────────────────
#  CONFIGURATION — edit these as you like
# ─────────────────────────────────────────────

# NSE-listed companies (symbol.NS = National Stock Exchange)
STOCKS = {
    "TCS":        "TCS.NS",
    "Infosys":    "INFY.NS",
    "Wipro":      "WIPRO.NS",
    "Reliance":   "RELIANCE.NS",
    "HDFC Bank":  "HDFCBANK.NS",
}

# Time range for historical data
END_DATE   = datetime.today()
START_DATE = END_DATE - timedelta(days=730)   # 2 years of data

# Moving average windows (days)
MA_SHORT = 50
MA_LONG  = 200


# ─────────────────────────────────────────────
#  STEP 1 — FETCH DATA FROM YAHOO FINANCE
# ─────────────────────────────────────────────

def fetch_stock_data(ticker_symbol: str, name: str) -> pd.DataFrame:
    """
    Downloads OHLCV (Open, High, Low, Close, Volume) data
    for one stock using yfinance.
    Returns a cleaned DataFrame with moving averages added.
    """
    print(f"  Fetching data for {name} ({ticker_symbol})...")

    ticker = yf.Ticker(ticker_symbol)
    df = ticker.history(start=START_DATE, end=END_DATE)

    if df.empty:
        print(f"  WARNING: No data returned for {ticker_symbol}. Check the symbol.")
        return pd.DataFrame()

    # Keep only the columns we need
    df = df[["Open", "High", "Low", "Close", "Volume"]].copy()
    df.index = pd.to_datetime(df.index).tz_localize(None)   # remove timezone
    df.name = name

    # Add moving averages
    df[f"MA_{MA_SHORT}"]  = df["Close"].rolling(window=MA_SHORT).mean()
    df[f"MA_{MA_LONG}"]   = df["Close"].rolling(window=MA_LONG).mean()

    # Add daily return (%)
    df["Daily_Return"] = df["Close"].pct_change() * 100

    # Add a simple buy/sell signal:
    #   BUY  → 50-day MA crosses above 200-day MA (golden cross)
    #   SELL → 50-day MA crosses below 200-day MA (death cross)
    df["Signal"] = "Hold"
    df.loc[df[f"MA_{MA_SHORT}"] > df[f"MA_{MA_LONG}"], "Signal"] = "Buy"
    df.loc[df[f"MA_{MA_SHORT}"] < df[f"MA_{MA_LONG}"], "Signal"] = "Sell"

    return df


def fetch_all() -> dict:
    """Fetches data for all stocks in the STOCKS dictionary."""
    print("\nFetching stock data from Yahoo Finance...")
    data = {}
    for name, symbol in STOCKS.items():
        df = fetch_stock_data(symbol, name)
        if not df.empty:
            data[name] = df
    print(f"  Done. {len(data)} stocks loaded.\n")
    return data


# ─────────────────────────────────────────────
#  STEP 2 — COMPUTE SUMMARY METRICS
# ─────────────────────────────────────────────

def compute_summary(data: dict) -> pd.DataFrame:
    """
    For each stock, compute:
      - Current price
      - 1-year return (%)
      - 52-week high / low
      - Average daily volume
      - Current signal (Buy / Hold / Sell)
    """
    rows = []
    for name, df in data.items():
        if len(df) < 252:
            continue

        current_price  = df["Close"].iloc[-1]
        price_1yr_ago  = df["Close"].iloc[-252]
        return_1yr     = ((current_price - price_1yr_ago) / price_1yr_ago) * 100
        high_52w       = df["Close"].iloc[-252:].max()
        low_52w        = df["Close"].iloc[-252:].min()
        avg_volume     = df["Volume"].iloc[-30:].mean() / 1_000_000   # in millions
        current_signal = df["Signal"].iloc[-1]

        rows.append({
            "Stock":            name,
            "Current Price (₹)": round(current_price, 2),
            "1-Year Return (%)":  round(return_1yr, 2),
            "52W High (₹)":      round(high_52w, 2),
            "52W Low (₹)":       round(low_52w, 2),
            "Avg Volume (M)":    round(avg_volume, 2),
            "Signal":            current_signal,
        })

    return pd.DataFrame(rows)


# ─────────────────────────────────────────────
#  STEP 3 — BUILD THE DASHBOARD CHARTS
# ─────────────────────────────────────────────

def build_price_chart(data: dict) -> go.Figure:
    """
    Chart 1: Closing price history for all stocks
    Normalised to 100 at start date so they can be compared on one axis.
    """
    fig = go.Figure()

    colors = ["#0A66C2", "#1D9E75", "#D85A30", "#7F77DD", "#BA7517"]

    for i, (name, df) in enumerate(data.items()):
        # Normalise: start = 100, so we see % growth from the same base
        normalised = (df["Close"] / df["Close"].iloc[0]) * 100
        fig.add_trace(go.Scatter(
            x=df.index,
            y=normalised,
            name=name,
            line=dict(color=colors[i % len(colors)], width=2),
            hovertemplate=f"<b>{name}</b><br>Date: %{{x|%d %b %Y}}<br>Index: %{{y:.1f}}<extra></extra>",
        ))

    fig.update_layout(
        title=dict(text="Normalised Price Performance (Base = 100)", font_size=16),
        xaxis_title="Date",
        yaxis_title="Normalised Price Index",
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        height=450,
        plot_bgcolor="white",
        paper_bgcolor="white",
    )
    fig.update_xaxes(showgrid=True, gridcolor="#f0f0f0")
    fig.update_yaxes(showgrid=True, gridcolor="#f0f0f0")
    return fig


def build_ma_chart(data: dict, stock_name: str) -> go.Figure:
    """
    Chart 2: Candlestick + Moving Averages for one stock.
    Shows the golden cross / death cross signals visually.
    """
    df = data[stock_name]

    fig = make_subplots(
        rows=2, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.05,
        row_heights=[0.75, 0.25],
        subplot_titles=[f"{stock_name} — Candlestick + Moving Averages", "Volume"],
    )

    # Candlestick
    fig.add_trace(go.Candlestick(
        x=df.index,
        open=df["Open"], high=df["High"],
        low=df["Low"],   close=df["Close"],
        name="OHLC",
        increasing_line_color="#1D9E75",
        decreasing_line_color="#D85A30",
    ), row=1, col=1)

    # 50-day MA
    fig.add_trace(go.Scatter(
        x=df.index, y=df[f"MA_{MA_SHORT}"],
        name=f"{MA_SHORT}-day MA",
        line=dict(color="#0A66C2", width=1.5, dash="dot"),
    ), row=1, col=1)

    # 200-day MA
    fig.add_trace(go.Scatter(
        x=df.index, y=df[f"MA_{MA_LONG}"],
        name=f"{MA_LONG}-day MA",
        line=dict(color="#D85A30", width=1.5, dash="dash"),
    ), row=1, col=1)

    # Volume bars
    colors_vol = [
        "#1D9E75" if close >= open_ else "#D85A30"
        for close, open_ in zip(df["Close"], df["Open"])
    ]
    fig.add_trace(go.Bar(
        x=df.index, y=df["Volume"],
        name="Volume",
        marker_color=colors_vol,
        opacity=0.7,
    ), row=2, col=1)

    fig.update_layout(
        height=600,
        showlegend=True,
        xaxis_rangeslider_visible=False,
        plot_bgcolor="white",
        paper_bgcolor="white",
    )
    fig.update_xaxes(showgrid=True, gridcolor="#f0f0f0")
    fig.update_yaxes(showgrid=True, gridcolor="#f0f0f0")
    return fig


def build_return_chart(summary: pd.DataFrame) -> go.Figure:
    """
    Chart 3: Bar chart of 1-year returns for all stocks.
    Green = positive return, Red = negative return.
    """
    colors = [
        "#1D9E75" if r >= 0 else "#D85A30"
        for r in summary["1-Year Return (%)"]
    ]

    fig = go.Figure(go.Bar(
        x=summary["Stock"],
        y=summary["1-Year Return (%)"],
        marker_color=colors,
        text=[f"{r:+.1f}%" for r in summary["1-Year Return (%)"]],
        textposition="outside",
        hovertemplate="<b>%{x}</b><br>1-Year Return: %{y:.2f}%<extra></extra>",
    ))

    fig.update_layout(
        title=dict(text="1-Year Return Comparison (%)", font_size=16),
        xaxis_title="Company",
        yaxis_title="Return (%)",
        height=400,
        plot_bgcolor="white",
        paper_bgcolor="white",
        showlegend=False,
    )
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(showgrid=True, gridcolor="#f0f0f0", zeroline=True, zerolinecolor="#888")
    return fig


def build_correlation_heatmap(data: dict) -> go.Figure:
    """
    Chart 4: Correlation matrix of daily returns.
    Shows how closely the stocks move together.
    Useful for understanding portfolio diversification.
    """
    returns_df = pd.DataFrame({
        name: df["Daily_Return"] for name, df in data.items()
    }).dropna()

    corr = returns_df.corr().round(2)

    fig = go.Figure(go.Heatmap(
        z=corr.values,
        x=corr.columns.tolist(),
        y=corr.index.tolist(),
        colorscale="RdBu",
        zmin=-1, zmax=1,
        text=corr.values,
        texttemplate="%{text}",
        hovertemplate="<b>%{x} × %{y}</b><br>Correlation: %{z:.2f}<extra></extra>",
    ))

    fig.update_layout(
        title=dict(text="Daily Returns Correlation Matrix", font_size=16),
        height=400,
        plot_bgcolor="white",
        paper_bgcolor="white",
    )
    return fig


def build_volatility_chart(data: dict) -> go.Figure:
    """
    Chart 5: 30-day rolling volatility (standard deviation of daily returns).
    Higher volatility = higher risk. Important for risk management discussions.
    """
    fig = go.Figure()
    colors = ["#0A66C2", "#1D9E75", "#D85A30", "#7F77DD", "#BA7517"]

    for i, (name, df) in enumerate(data.items()):
        rolling_vol = df["Daily_Return"].rolling(window=30).std()
        fig.add_trace(go.Scatter(
            x=df.index,
            y=rolling_vol,
            name=name,
            line=dict(color=colors[i % len(colors)], width=2),
            hovertemplate=f"<b>{name}</b><br>30-day Volatility: %{{y:.2f}}%<extra></extra>",
        ))

    fig.update_layout(
        title=dict(text="30-Day Rolling Volatility (%)", font_size=16),
        xaxis_title="Date",
        yaxis_title="Volatility (Std Dev of Daily Returns)",
        hovermode="x unified",
        height=400,
        plot_bgcolor="white",
        paper_bgcolor="white",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    fig.update_xaxes(showgrid=True, gridcolor="#f0f0f0")
    fig.update_yaxes(showgrid=True, gridcolor="#f0f0f0")
    return fig


# ─────────────────────────────────────────────
#  STEP 4 — ASSEMBLE AND EXPORT DASHBOARD
# ─────────────────────────────────────────────

def build_summary_table(summary: pd.DataFrame) -> go.Figure:
    """Renders the summary DataFrame as a styled Plotly table."""
    signal_colors = {
        "Buy":  "#1D9E75",
        "Sell": "#D85A30",
        "Hold": "#888780",
    }

    cell_colors = [
        ["white"] * len(summary),     # Stock
        ["white"] * len(summary),     # Price
        [                              # 1-yr return — green/red
            "#E1F5EE" if r >= 0 else "#FAECE7"
            for r in summary["1-Year Return (%)"]
        ],
        ["white"] * len(summary),     # 52W High
        ["white"] * len(summary),     # 52W Low
        ["white"] * len(summary),     # Volume
        [                              # Signal — colour-coded
            "#E1F5EE" if s == "Buy" else "#FAECE7" if s == "Sell" else "#F1EFE8"
            for s in summary["Signal"]
        ],
    ]

    fig = go.Figure(go.Table(
        header=dict(
            values=[f"<b>{c}</b>" for c in summary.columns],
            fill_color="#0A66C2",
            font=dict(color="white", size=12),
            align="center",
            height=36,
        ),
        cells=dict(
            values=[summary[col].tolist() for col in summary.columns],
            fill_color=cell_colors,
            font=dict(size=12),
            align="center",
            height=32,
        ),
    ))
    fig.update_layout(
        title=dict(text="Stock Summary — Key Metrics & Signals", font_size=16),
        height=280,
        margin=dict(t=50, b=10, l=0, r=0),
    )
    return fig


def save_dashboard(data: dict, summary: pd.DataFrame):
    """
    Combines all charts into one HTML file and opens it in the browser.
    """
    from plotly.io import to_html

    # Pick the first stock for the candlestick chart
    first_stock = list(data.keys())[0]

    charts = [
        build_summary_table(summary),
        build_price_chart(data),
        build_ma_chart(data, first_stock),
        build_return_chart(summary),
        build_volatility_chart(data),
        build_correlation_heatmap(data),
    ]

    html_parts = ["""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <title>Indian Stock Market Dashboard</title>
        <style>
            body  { font-family: Arial, sans-serif; background: #f8f8f8; margin: 0; padding: 20px; }
            h1    { color: #0A66C2; font-size: 24px; margin-bottom: 4px; }
            .sub  { color: #555; font-size: 13px; margin-bottom: 24px; }
            .card { background: white; border-radius: 10px; padding: 16px;
                    margin-bottom: 20px; box-shadow: 0 1px 4px rgba(0,0,0,0.08); }
            .note { background: #E1F5EE; border-left: 4px solid #1D9E75;
                    border-radius: 0 6px 6px 0; padding: 10px 14px;
                    font-size: 13px; color: #085041; margin-bottom: 20px; }
        </style>
    </head>
    <body>
        <h1>Indian Stock Market Dashboard</h1>
        <p class="sub">
            Stocks: TCS · Infosys · Wipro · Reliance · HDFC Bank &nbsp;|&nbsp;
            Data: Yahoo Finance via yfinance &nbsp;|&nbsp;
            Built with Python · Pandas · Plotly
        </p>
        <div class="note">
            <strong>Signal logic:</strong>
            <strong style="color:#085041;">BUY</strong> = 50-day MA above 200-day MA (golden cross) &nbsp;|&nbsp;
            <strong style="color:#993C1D;">SELL</strong> = 50-day MA below 200-day MA (death cross) &nbsp;|&nbsp;
            <strong>HOLD</strong> = no crossover. This is a simplified momentum signal — not financial advice.
        </div>
    """]

    for fig in charts:
        html_parts.append(
            f'<div class="card">{to_html(fig, full_html=False, include_plotlyjs="cdn")}</div>'
        )

    html_parts.append("</body></html>")

    output_file = "stock_dashboard.html"
    with open(output_file, "w", encoding="utf-8") as f:
        f.write("\n".join(html_parts))

    print(f"\nDashboard saved → {output_file}")
    print("Opening in your browser...\n")

    import webbrowser, os
    webbrowser.open(f"file://{os.path.abspath(output_file)}")


# ─────────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────────

if __name__ == "__main__":
    print("=" * 55)
    print("  INDIAN STOCK MARKET DASHBOARD")
    print(f"  Period: {START_DATE.strftime('%d %b %Y')} → {END_DATE.strftime('%d %b %Y')}")
    print("=" * 55)

    # 1. Fetch all stock data
    data = fetch_all()

    if not data:
        print("No data fetched. Check your internet connection and ticker symbols.")
        exit(1)

    # 2. Compute summary table
    print("Computing metrics...")
    summary = compute_summary(data)
    print(summary.to_string(index=False))

    # 3. Build and open the dashboard
    print("\nBuilding dashboard...")
    save_dashboard(data, summary)

    print("Done! You can also open stock_dashboard.html manually anytime.")

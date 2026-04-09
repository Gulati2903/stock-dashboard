# 📈 Indian Stock Market Dashboard

An interactive stock market dashboard built with Python that fetches **live NSE data** and visualizes it with 6 professional charts — exported as a single shareable HTML file.

![Python](https://img.shields.io/badge/Python-3.8+-blue?style=flat&logo=python)
![Plotly](https://img.shields.io/badge/Plotly-Interactive-purple?style=flat)
![yfinance](https://img.shields.io/badge/yfinance-Live%20Data-green?style=flat)
![License](https://img.shields.io/badge/License-MIT-yellow?style=flat)

---

## 🖥️ Dashboard Preview

> 6 interactive charts — all in one HTML file you can open in any browser.

| Chart | Description |
|-------|-------------|
| 📊 Summary Table | Current price, 52W high/low, volume & Buy/Hold/Sell signal |
| 📈 Price Performance | Normalised comparison chart (base = 100) |
| 🕯️ Candlestick Chart | OHLC + 50-day & 200-day moving averages |
| 📉 1-Year Returns | Bar chart comparing annual returns |
| 🌊 Volatility Chart | 30-day rolling standard deviation of returns |
| 🔥 Correlation Heatmap | How closely stocks move together |

---

## 🚀 Features

- **Live data** fetched from Yahoo Finance via `yfinance`
- **Golden Cross / Death Cross** buy-sell signal detection (50-day vs 200-day MA)
- **Fully interactive** charts — zoom, hover, filter
- **Zero server needed** — exports as a single `.html` file
- **Easy to customise** — just edit the `STOCKS` dictionary to track any NSE/BSE stock

---

## 🛠️ Tech Stack

- **Python 3.8+**
- **yfinance** — fetches OHLCV data from Yahoo Finance
- **Pandas** — data manipulation and moving average calculations
- **Plotly** — interactive chart rendering

---

## ⚙️ Setup & Installation

**1. Clone the repository**
```bash
git clone https://github.com/YOUR_USERNAME/stock-dashboard.git
cd stock-dashboard
```

**2. Install dependencies**
```bash
pip3 install yfinance pandas plotly
```

**3. Run the dashboard**
```bash
python3 stock_dashboard.py
```

Your browser will open automatically with the full dashboard. The file `stock_dashboard.html` is also saved locally — open it anytime without re-running the script.

---

## 📂 Project Structure

```
stock-dashboard/
│
├── stock_dashboard.py       # Main script
├── stock_dashboard.html     # Generated dashboard (auto-created on run)
└── README.md
```

---

## 🎯 How to Add Your Own Stocks

Open `stock_dashboard.py` and edit the `STOCKS` dictionary at the top:

```python
STOCKS = {
    "TCS":        "TCS.NS",       # .NS = National Stock Exchange
    "Infosys":    "INFY.NS",
    "Wipro":      "WIPRO.NS",
    "Reliance":   "RELIANCE.NS",
    "HDFC Bank":  "HDFCBANK.NS",
    # Add any NSE stock like this:
    "Zomato":     "ZOMATO.NS",
    "Bajaj Finance": "BAJFINANCE.NS",
}
```

For BSE stocks, use `.BO` instead of `.NS`.

---

## 📊 Signal Logic

| Signal | Condition |
|--------|-----------|
| 🟢 **BUY** | 50-day MA crosses **above** 200-day MA (Golden Cross) |
| 🔴 **SELL** | 50-day MA crosses **below** 200-day MA (Death Cross) |
| ⚪ **HOLD** | No crossover detected |

> ⚠️ This is a simplified momentum signal for educational purposes — not financial advice.

---

## 🧑‍💻 Author

**Soumil Gulati**  
B.Tech CSE | Stock Market & Data Enthusiast  
[LinkedIn](https://linkedin.com/in/YOUR_PROFILE) • [GitHub](https://github.com/YOUR_USERNAME)

---

## 📄 License

This project is open source under the [MIT License](LICENSE).

---

*Built with Python · Pandas · Plotly · yfinance*

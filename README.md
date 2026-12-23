# Halal Stocks Platform — Shariah Screening & Spot Trading

A modern Flask web application and REST API for **real-time Shariah compliance screening** and **spot-only simulated trading** across global equities, regional markets, and cryptocurrencies.

![Home Page — Halal Stocks Platform](screenshots/1_home_hero.jpg)

---

## Screenshots

### 1. Live Shariah Compliance Screening (4 Criteria Breakdown)
![Live Shariah Compliance Screening](screenshots/2_shariah_screening.png)

### 2. 5-Day Price Chart & Spot Trading Ticket
![Price Chart and Spot Trading](screenshots/3_price_chart_trading.png)

### 3. Simulated Spot Investment Portfolio
![Investment Portfolio](screenshots/4_portfolio.jpg)

### 4. Pre-Seeded 64-Asset Companies Directory
![Companies Directory](screenshots/5_companies_directory.png)

---

## Features

- **Live Shariah Compliance Screening** via Yahoo Finance (`yfinance`) evaluated against 4 core criteria:
  - **Business Activity:** Filters out prohibited industries (alcohol, gambling, conventional banking/insurance, weapons, etc.).
  - **Debt Ratio:** Total debt / market cap ≤ 33%.
  - **Liquidity Ratio:** Cash & interest-bearing securities / market cap ≤ 33%.
  - **Impure Income Ratio:** Non-compliant revenue ≤ 5%.
- **Pre-Seeded Companies Directory (64 Assets)** spanning 5 markets (`NASDAQ`, `NYSE`, `Tadawul`, `EGX`, and `Crypto`) with instant bilingual search (Arabic & English) and sector/status filters.
- **Zero-Config Database Layer:** Supports **MySQL 8+** via `.env` or environment variables with automatic table creation, and automatically falls back to a local **SQLite** database (`halal_trading.db`) if MySQL credentials are not configured.
- **Simulated Spot Trading:** Paper-trading portfolio starting at `$10,000` (spot-only, no margin or short selling) with live price charts (`matplotlib`).
- **REST JSON API:** Clean JSON endpoints for health checks, company search, live Shariah analysis, and price history.

---

## Tech Stack

- **Backend:** Python, Flask
- **Market Data & Charts:** `yfinance`, `matplotlib`
- **Database:** MySQL (`mysql-connector-python`) with automatic SQLite fallback
- **Frontend:** HTML5, CSS3, Vanilla JavaScript
- **Testing:** Python `unittest` (36 unit, service, and API tests)

---

## Quick Start

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the application** (works immediately with local SQLite — no database setup required):
   ```bash
   python app.py
   ```
   Open `http://127.0.0.1:5000` in your browser.

3. **(Optional) Connect to MySQL:**
   - Copy `.env.example` to `.env` and set your `DB_PASSWORD` (and host/user if needed).
   - Run `python setup_db.py` once (or simply start `python app.py` — tables and the 64 seed companies are created automatically).

4. **Run the test suite:**
   ```bash
   python -m unittest discover -v
   ```

---

## REST API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/health` | Service health status, active DB backend, and company count |
| `GET` | `/api/companies?q=&sector=&status=&market=` | Search and filter the 64-asset directory |
| `GET` | `/api/analyze/<symbol>` | Run live Shariah screening for a ticker symbol |
| `GET` | `/api/history/<symbol>` | Retrieve recent historical price data for a ticker |

---

## Project Structure

```text
├── app.py              # Flask routes, REST JSON API, and price chart generator
├── models.py           # Domain classes (OOP), Shariah screening logic, and yfinance client
├── services.py         # Business logic (auth, analysis, buy/sell orders, directory)
├── database.py         # Data access layer (MySQL + automatic SQLite fallback)
├── companies_data.py   # Seed dataset of 64 global and regional companies/assets
├── exceptions.py       # Custom application exceptions
├── schema.sql          # MySQL database schema
├── setup_db.py         # One-time MySQL initialization and seeding script
├── templates/          # Jinja2 HTML templates
├── static/             # CSS stylesheets and frontend JavaScript
├── screenshots/        # Application UI screenshots
├── tests/              # Unit, service, and API test suites
├── .env.example        # Environment variable template
└── requirements.txt    # Python dependencies
```

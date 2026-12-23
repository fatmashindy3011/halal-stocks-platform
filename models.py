"""Core OOP domain models and Yahoo Finance (yfinance) data fetchers.

Four OOP pillars demonstrated in this module:
1. Abstraction   : Asset is an abstract base class declaring get_ruling() without implementation.
2. Inheritance   : Stock and Crypto inherit from Asset.
3. Polymorphism  : Calling asset.get_ruling() produces type-specific Shariah screening results.
4. Encapsulation : User balance (__balance) is private and can only be modified via deposit() / withdraw().
"""
import math
import re
from abc import ABC, abstractmethod

from exceptions import (InsufficientFundsError, InvalidInputError, MarketDataError,
                        StockNotFoundError)

# Shariah screening thresholds (standard AAOIFI ratios)
DEBT_LIMIT = 0.33       # Total debt / total assets
CASH_LIMIT = 0.33       # Cash & short-term investments / total assets
INTEREST_LIMIT = 0.05   # Interest income / total revenue

FORBIDDEN = ["alcohol", "brewer", "distiller", "wine", "tobacco", "gambling",
             "casino", "bank", "insurance", "mortgage", "defense", "weapon", "adult", "pork"]

SYMBOL_PATTERN = re.compile(r"^[A-Z0-9.\-]{1,15}$")


def clean_symbol(symbol):
    """Normalizes a ticker symbol and validates its format."""
    cleaned = (symbol or "").strip().upper()
    if not SYMBOL_PATTERN.match(cleaned):
        raise InvalidInputError("رمز السهم غلط، اكتب حروف إنجليزي زي AAPL أو 2222.SR")
    return cleaned


def ratio(part, total):
    """Safe ratio calculation: returns None if numerator is missing or denominator is zero."""
    if part is None or not total:
        return None
    return part / total


# ---------------------------------------------------------------
# 1) Abstraction: Abstract base class
# ---------------------------------------------------------------
class Asset(ABC):
    asset_type = ""

    def __init__(self, symbol, name, price, currency="USD"):
        self.symbol = symbol
        self.name = name
        self.price = price
        self.currency = currency or "USD"

    @abstractmethod
    def get_ruling(self):
        """Must be implemented by subclasses. Returns (status, reasons)."""

    def get_metrics(self):
        """Returns structured Shariah screening criteria details for the UI and API."""
        return []


# ---------------------------------------------------------------
# 2) Inheritance: Stock and Crypto inherit from Asset
# ---------------------------------------------------------------
class Stock(Asset):
    asset_type = "Stock"

    def __init__(self, symbol, name, price, sector="", industry="",
                 total_assets=None, total_debt=None, cash=None,
                 revenue=None, interest_income=None, currency="USD"):
        super().__init__(symbol, name, price, currency=currency)
        self.sector = sector
        self.industry = industry
        self.total_assets = total_assets
        self.total_debt = total_debt
        self.cash = cash
        self.revenue = revenue
        self.interest_income = interest_income

    def _bad_words(self):
        text = f"{self.sector} {self.industry} {self.name}".lower()
        return [word for word in FORBIDDEN if word in text]

    def get_metrics(self):
        """Returns details for all four Shariah screening criteria with actual ratios and limits."""
        bad_words = self._bad_words()
        activity_metric = {
            "key": "activity",
            "label": "النشاط الأساسي",
            "subtitle": self.industry or self.sector or "غير محدد",
            "value": None,
            "limit": None,
            "status": "fail" if bad_words else "pass",
            "detail": ("نشاط محظور: " + ", ".join(bad_words)) if bad_words else "نشاط مباح وخالٍ من المحظورات",
        }

        numeric_checks = [
            ("debt", "نسبة الديون", "إجمالي الديون ÷ إجمالي الأصول",
             ratio(self.total_debt, self.total_assets), DEBT_LIMIT),
            ("cash", "نسبة السيولة والأوراق", "النقد والاستثمارات ÷ إجمالي الأصول",
             ratio(self.cash, self.total_assets), CASH_LIMIT),
            ("interest", "الإيرادات المحرمة", "إيرادات الفوائد ÷ إجمالي الإيرادات",
             ratio(self.interest_income, self.revenue), INTEREST_LIMIT),
        ]
        metrics = [activity_metric]
        for key, label, subtitle, value, limit in numeric_checks:
            if value is None:
                m_status = "missing"
                detail = "البيانات المالية غير متوفرة"
            elif value > limit:
                m_status = "fail"
                detail = f"{value:.1%} أعلى من الحد المسموح ({limit:.0%})"
            else:
                m_status = "pass"
                detail = f"{value:.1%} ضمن الحد المسموح (≤ {limit:.0%})"
            metrics.append({
                "key": key,
                "label": label,
                "subtitle": subtitle,
                "value": value,
                "limit": limit,
                "status": m_status,
                "detail": detail,
            })
        return metrics

    # 3) Polymorphism: Stock-specific Shariah screening implementation
    def get_ruling(self):
        reasons = []
        has_missing_data = False

        bad_words = self._bad_words()
        if bad_words:
            reasons.append("نشاط محظور: " + ", ".join(bad_words))

        checks = [
            ("نسبة الديون", ratio(self.total_debt, self.total_assets), DEBT_LIMIT),
            ("نسبة السيولة", ratio(self.cash, self.total_assets), CASH_LIMIT),
            ("الإيرادات المحرمة", ratio(self.interest_income, self.revenue), INTEREST_LIMIT),
        ]
        for label, value, limit in checks:
            if value is None:
                has_missing_data = True
            elif value > limit:  # "Does not exceed" means equality at the threshold is allowed
                reasons.append(f"{label} {value:.1%} أعلى من الحد {limit:.0%}")

        if reasons:
            return "haram", reasons
        if has_missing_data:
            return "doubtful", ["بعض البيانات المالية ناقصة"]
        return "halal", []


class Crypto(Asset):
    asset_type = "Crypto"

    # 3) Polymorphism: Same get_ruling() interface with Crypto-specific behavior
    def get_ruling(self):
        return "doubtful", ["حكم العملات الرقمية محل خلاف بين العلماء، راجع جهة شرعية معتمدة"]

    def get_metrics(self):
        return [
            {
                "key": "crypto_ruling",
                "label": "الطبيعة الفقهية للأصل",
                "subtitle": "أصل رقمي مشفّر (Cryptocurrency)",
                "value": None,
                "limit": None,
                "status": "missing",
                "detail": "محل خلاف بين الهيئات الشرعية — لا تنطبق عليه نسب القوائم المالية للشركات",
            }
        ]


# ---------------------------------------------------------------
# 4) Encapsulation: User and private balance
# ---------------------------------------------------------------
class User:
    def __init__(self, user_id, username, balance):
        self.id = user_id
        self.username = username
        self.__balance = float(balance)  # Private attribute: cannot be mutated directly from outside

    @property
    def balance(self):
        """Read-only balance property. Direct assignment raises AttributeError."""
        return self.__balance

    def deposit(self, amount):
        self._check_amount(amount)
        self.__balance += amount

    def withdraw(self, amount):
        self._check_amount(amount)
        if amount > self.__balance:
            # No margin/borrowing: reject withdrawal if balance is insufficient
            raise InsufficientFundsError(
                f"رصيدك {self.__balance:,.2f} مش كفاية (التداول بالهامش ممنوع)")
        self.__balance -= amount

    @staticmethod
    def _check_amount(amount):
        if amount <= 0:
            raise InvalidInputError("المبلغ لازم يكون أكبر من صفر")


# ---------------------------------------------------------------
# Market Data Fetching via yfinance
# ---------------------------------------------------------------
def latest(table, *labels):
    """Returns the most recent finite numeric value for the first matching row label in a yfinance DataFrame."""
    if table is None or getattr(table, "empty", True):
        return None
    for label in labels:
        try:
            if label not in table.index:
                continue
            row = table.loc[label]
            values = row.tolist() if hasattr(row, "tolist") else [row]
            for raw in values:
                try:
                    value = float(raw)
                except (TypeError, ValueError):
                    continue
                if math.isfinite(value):
                    return value
        except Exception:
            continue
    return None


def fetch_asset(symbol):
    """Fetches a stock or cryptocurrency from Yahoo Finance and returns a Stock or Crypto instance."""
    import yfinance as yf

    symbol = clean_symbol(symbol)
    try:
        ticker = yf.Ticker(symbol)
        info = ticker.info or {}
    except Exception as e:
        raise MarketDataError(f"فشل الاتصال بـ Yahoo: {e}") from e

    name = info.get("longName") or info.get("shortName")
    price = info.get("currentPrice") or info.get("regularMarketPrice") or info.get("previousClose")
    currency = info.get("currency") or "USD"
    if not name or not price:
        raise StockNotFoundError(f"الرمز {symbol} غير موجود")

    if info.get("quoteType") == "CRYPTOCURRENCY":
        return Crypto(symbol, name, float(price), currency=currency)

    try:
        balance, income = ticker.balance_sheet, ticker.income_stmt
    except Exception as e:
        raise MarketDataError(f"فشل جلب القوائم المالية: {e}") from e

    debt = latest(balance, "Total Debt", "Long Term Debt And Capital Lease Obligation")
    if debt is None:
        debt = info.get("totalDebt")
    cash = latest(balance, "Cash Cash Equivalents And Short Term Investments", "Cash And Cash Equivalents")
    if cash is None:
        cash = info.get("totalCash")
    revenue = latest(income, "Total Revenue", "Operating Revenue")
    if revenue is None:
        revenue = info.get("totalRevenue")
    interest_income = latest(income, "Interest Income", "Interest Income Non Operating")

    return Stock(
        symbol, name, float(price),
        sector=info.get("sector", ""), industry=info.get("industry", ""),
        total_assets=latest(balance, "Total Assets"),
        total_debt=debt, cash=cash, revenue=revenue,
        interest_income=interest_income,
        currency=currency,
    )


def fetch_history(symbol):
    """Fetches 5-day (15m interval) price history for charting. Returns (timestamps, prices)."""
    import yfinance as yf

    symbol = clean_symbol(symbol)
    try:
        data = yf.Ticker(symbol).history(period="5d", interval="15m")
        if data is None or data.empty:
            data = yf.Ticker(symbol).history(period="1mo", interval="1d")
    except Exception as e:
        raise MarketDataError(f"فشل جلب الأسعار: {e}") from e
    data = data.dropna(subset=["Close"])
    if data.empty:
        raise StockNotFoundError(f"مفيش أسعار للرمز {symbol}")
    return list(data.index), [float(p) for p in data["Close"]]

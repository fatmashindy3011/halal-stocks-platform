"""Application service layer: registration, login, screening, spot trading, and company directory.
Uses Dependency Injection for the database and market data fetcher so unit tests run without MySQL or network access.
"""
import math

from werkzeug.security import check_password_hash, generate_password_hash

from exceptions import (AuthError, InsufficientSharesError, InvalidInputError,
                        NotHalalError)
from models import User, fetch_asset


def parse_quantity(value):
    """Parses quantity into a positive float or raises InvalidInputError."""
    try:
        quantity = float(value)
    except (TypeError, ValueError):
        raise InvalidInputError("الكمية لازم تكون رقم")
    if not math.isfinite(quantity) or quantity <= 0:
        raise InvalidInputError("الكمية لازم تكون أكبر من صفر")
    return round(quantity, 6)


class TradingService:
    def __init__(self, db, fetcher=fetch_asset):
        self.db = db
        self.fetch = fetcher

    # ---------- Accounts ----------
    def register(self, username, password):
        username = (username or "").strip()
        if len(username) < 3 or len(password or "") < 6:
            raise InvalidInputError("اسم المستخدم 3 حروف على الأقل وكلمة السر 6")
        if self.db.get_user_by_name(username):
            raise AuthError("اسم المستخدم موجود قبل كده")
        user_id = self.db.create_user(username, generate_password_hash(password))
        return self.get_user(user_id)

    def login(self, username, password):
        row = self.db.get_user_by_name((username or "").strip())
        if row is None or not check_password_hash(row["password_hash"], password or ""):
            raise AuthError("اسم المستخدم أو كلمة السر غلط")
        return User(row["id"], row["username"], row["balance"])

    def get_user(self, user_id):
        row = self.db.get_user_by_id(user_id)
        return User(row["id"], row["username"], row["balance"]) if row else None

    def _require_user(self, user_id):
        user = self.get_user(user_id) if user_id else None
        if user is None:
            raise AuthError("سجّل دخولك الأول")
        return user

    # ---------- Screening ----------
    def analyze(self, symbol):
        asset = self.fetch(symbol)
        status, reasons = asset.get_ruling()  # Polymorphism: works for both Stock and Crypto
        return asset, status, reasons

    # ---------- Companies Directory ----------
    def list_companies(self, query="", sector="", status="", market="", limit=100):
        return self.db.get_companies(query=query, sector=sector, status=status,
                                     market=market, limit=limit)

    def get_company(self, symbol):
        return self.db.get_company_by_symbol(symbol)

    def company_overview(self):
        return {
            "stats": self.db.get_company_stats(),
            "sectors": self.db.get_sectors(),
            "markets": self.db.get_markets(),
        }

    # ---------- Spot Trading Only ----------
    def buy(self, user_id, symbol, quantity):
        quantity = parse_quantity(quantity)
        user = self._require_user(user_id)
        asset, status, reasons = self.analyze(symbol)
        if status != "halal":
            raise NotHalalError("مينفعش تشتري: " + (" | ".join(reasons) or "السهم مش متوافق"))
        user.withdraw(asset.price * quantity)  # Rejects if cash balance is insufficient
        self.db.save_trade(user.id, round(user.balance, 2), asset.symbol,
                           asset.asset_type, "BUY", quantity, asset.price)
        return asset

    def sell(self, user_id, symbol, quantity):
        # Selling is allowed even if a stock becomes non-compliant so users can exit their position
        quantity = parse_quantity(quantity)
        user = self._require_user(user_id)
        asset = self.fetch(symbol)
        owned = self.db.get_quantity(user.id, asset.symbol)
        if quantity > owned + 1e-9:
            raise InsufficientSharesError(f"بتملك {owned:g} بس (البيع المكشوف ممنوع)")
        user.deposit(asset.price * quantity)
        self.db.save_trade(user.id, round(user.balance, 2), asset.symbol,
                           asset.asset_type, "SELL", quantity, asset.price)
        return asset

    def portfolio(self, user_id):
        return self.db.get_portfolio(user_id), self.db.get_transactions(user_id)

    def owned_quantity(self, user_id, symbol):
        if not user_id:
            return 0.0
        return self.db.get_quantity(user_id, symbol)

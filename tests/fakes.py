"""In-memory test doubles: fake database and stock factory, requiring neither MySQL nor network access."""
from datetime import datetime

from companies_data import SEED_COMPANIES
from models import Stock


def make_stock(**changes):
    """Returns a compliant stock by default; tests override individual fields as needed."""
    values = dict(symbol="TEST", name="Test Co", price=100.0, sector="Technology",
                  industry="Software", total_assets=1000, total_debt=100, cash=100,
                  revenue=500, interest_income=10)
    values.update(changes)
    return Stock(**values)


class FakeDatabase:
    """Implements the same interface as Database using in-memory dictionaries."""
    backend = "memory"

    def __init__(self):
        self.users, self.positions, self.transactions = {}, {}, []
        self.companies = {c["symbol"]: dict(c) for c in SEED_COMPANIES}
        self._next_id = 1

    def create_user(self, username, password_hash):
        user_id, self._next_id = self._next_id, self._next_id + 1
        self.users[user_id] = {"id": user_id, "username": username,
                               "password_hash": password_hash, "balance": 10000.0}
        return user_id

    def get_user_by_name(self, username):
        return next((dict(u) for u in self.users.values() if u["username"] == username), None)

    def get_user_by_id(self, user_id):
        user = self.users.get(user_id)
        return dict(user) if user else None

    def get_quantity(self, user_id, symbol):
        return self.positions.get((user_id, symbol), {}).get("quantity", 0.0)

    def save_trade(self, user_id, new_balance, symbol, asset_type, side, quantity, price):
        self.users[user_id]["balance"] = new_balance
        old = self.get_quantity(user_id, symbol)
        new = old + quantity if side == "BUY" else old - quantity
        if new <= 1e-9:
            self.positions.pop((user_id, symbol), None)
        else:
            self.positions[(user_id, symbol)] = {"asset_symbol": symbol,
                                                 "asset_type": asset_type, "quantity": new}
        self.transactions.append({"user_id": user_id, "symbol": symbol, "type": side,
                                  "quantity": quantity, "price": price,
                                  "created_at": datetime.now()})

    def get_portfolio(self, user_id):
        return [p for (uid, _), p in self.positions.items() if uid == user_id]

    def get_transactions(self, user_id):
        return [t for t in self.transactions if t["user_id"] == user_id]

    # ---------- Companies Directory ----------
    def get_companies(self, query="", sector="", status="", market="", limit=100):
        results = list(self.companies.values())
        if query:
            q = query.strip().lower()
            results = [
                c for c in results
                if q in c["symbol"].lower() or q in c["name"].lower()
                or q in c["name_ar"].lower() or q in c["sector_ar"].lower()
                or q in c["industry"].lower()
            ]
        if sector:
            results = [c for c in results if c["sector_ar"] == sector or c["sector"] == sector]
        if status in ("halal", "haram", "doubtful"):
            results = [c for c in results if c["expected_status"] == status]
        if market:
            results = [c for c in results if c["market"] == market]
        order = {"halal": 1, "doubtful": 2, "haram": 3}
        results.sort(key=lambda c: (order.get(c["expected_status"], 9), c["symbol"]))
        return results[: int(limit)]

    def get_company_by_symbol(self, symbol):
        c = self.companies.get(symbol.upper())
        return dict(c) if c else None

    def get_company_stats(self):
        vals = list(self.companies.values())
        return {
            "total": len(vals),
            "halal": sum(1 for c in vals if c["expected_status"] == "halal"),
            "haram": sum(1 for c in vals if c["expected_status"] == "haram"),
            "doubtful": sum(1 for c in vals if c["expected_status"] == "doubtful"),
            "markets": len({c["market"] for c in vals if c.get("market")}),
        }

    def get_sectors(self):
        return sorted({c["sector_ar"] for c in self.companies.values() if c.get("sector_ar")})

    def get_markets(self):
        return sorted({c["market"] for c in self.companies.values() if c.get("market")})

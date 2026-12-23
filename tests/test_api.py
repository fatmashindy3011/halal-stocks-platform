"""Comprehensive tests for REST API endpoints, web routes, companies database, and SQLite persistence."""
from datetime import datetime, timedelta
import os
import tempfile
import unittest

from app import create_app
from companies_data import SEED_COMPANIES
from database import Database
from models import Crypto, clean_symbol
from services import TradingService
from tests.fakes import make_stock


def _fake_history(symbol):
    now = datetime(2026, 12, 14, 12, 0)
    times = [now - timedelta(minutes=15 * i) for i in range(9, -1, -1)]
    prices = [100.0 + i * 1.5 for i in range(10)]
    return times, prices


class ApiAndDatabaseTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
        self._tmp.close()
        self.db = Database(backend="sqlite", sqlite_path=self._tmp.name)

        self.assets = {
            "AAPL": make_stock(symbol="AAPL", name="Apple Inc.", price=225.5),
            "JPM": make_stock(symbol="JPM", name="JPMorgan Chase & Co.", price=210.0,
                              sector="Financial Services", industry="Banks - Diversified"),
            "BTC-USD": Crypto("BTC-USD", "Bitcoin USD", 92000.0),
        }

        def fake_fetcher(sym):
            cleaned = clean_symbol(sym)
            if cleaned not in self.assets:
                from exceptions import StockNotFoundError
                raise StockNotFoundError(f"الرمز {cleaned} غير موجود")
            return self.assets[cleaned]

        self.service = TradingService(self.db, fetcher=fake_fetcher)
        self.app = create_app(service=self.service, history_fetcher=_fake_history)
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

    def tearDown(self):
        try:
            os.unlink(self._tmp.name)
        except OSError:
            pass

    def test_health_endpoint_reports_db_and_companies(self):
        res = self.client.get("/api/health")
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data["ok"])
        self.assertEqual(data["db_backend"], "sqlite")
        self.assertEqual(data["companies_count"], len(SEED_COMPANIES))

    def test_companies_api_filtering_arabic_english_and_status(self):
        # All companies
        res = self.client.get("/api/companies")
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data["ok"])
        self.assertGreaterEqual(data["count"], 50)

        # Arabic search (Aramco)
        res_ar = self.client.get("/api/companies?q=أرامكو")
        data_ar = res_ar.get_json()
        self.assertEqual(data_ar["count"], 1)
        self.assertEqual(data_ar["companies"][0]["symbol"], "2222.SR")

        # Filter by market (EGX)
        res_egx = self.client.get("/api/companies?market=EGX")
        data_egx = res_egx.get_json()
        self.assertGreaterEqual(data_egx["count"], 3)
        self.assertTrue(all(c["market"] == "EGX" for c in data_egx["companies"]))

        # Filter by Shariah status (haram)
        res_haram = self.client.get("/api/companies?status=haram")
        data_haram = res_haram.get_json()
        self.assertGreaterEqual(data_haram["count"], 8)
        self.assertTrue(all(c["expected_status"] == "haram" for c in data_haram["companies"]))

    def test_analyze_api_halal_haram_crypto_and_errors(self):
        # Halal stock
        res = self.client.get("/api/analyze/AAPL")
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data["ok"])
        self.assertEqual(data["status"], "halal")
        self.assertEqual(len(data["metrics"]), 4)
        self.assertIsNotNone(data["company_profile"])
        self.assertEqual(data["company_profile"]["name_ar"], "أبل")

        # Non-compliant stock
        res_jpm = self.client.get("/api/analyze/JPM")
        self.assertEqual(res_jpm.status_code, 200)
        self.assertEqual(res_jpm.get_json()["status"], "haram")

        # Cryptocurrency
        res_btc = self.client.get("/api/analyze/BTC-USD")
        self.assertEqual(res_btc.status_code, 200)
        self.assertEqual(res_btc.get_json()["status"], "doubtful")

        # Unknown ticker -> 404 JSON
        res_missing = self.client.get("/api/analyze/NOPE123")
        self.assertEqual(res_missing.status_code, 404)
        self.assertFalse(res_missing.get_json()["ok"])

        # Invalid ticker format -> 400 JSON
        res_bad = self.client.get("/api/analyze/BAD;DROP")
        self.assertEqual(res_bad.status_code, 400)
        self.assertFalse(res_bad.get_json()["ok"])

    def test_history_api_and_chart_png_light_and_dark(self):
        res = self.client.get("/api/history/AAPL")
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data["ok"])
        self.assertEqual(data["points"], 10)
        self.assertGreater(data["change"], 0)

        for theme in ("light", "dark"):
            png_res = self.client.get(f"/chart/AAPL.png?status=halal&theme={theme}")
            self.assertEqual(png_res.status_code, 200)
            self.assertEqual(png_res.mimetype, "image/png")
            self.assertTrue(png_res.data.startswith(b"\x89PNG"))

    def test_full_web_pages_and_trade_lifecycle(self):
        # Main pages: home, screening result, companies directory, auth
        for path in ("/", "/?symbol=AAPL", "/companies", "/login"):
            r = self.client.get(path)
            self.assertEqual(r.status_code, 200, msg=f"Failed on {path}")

        # Register -> buy -> inspect portfolio -> sell
        reg = self.client.post("/register", data={"username": "ahmed_halal", "password": "password123"},
                               follow_redirects=True)
        self.assertEqual(reg.status_code, 200)

        buy = self.client.post("/buy", data={"symbol": "AAPL", "quantity": "2"}, follow_redirects=True)
        self.assertEqual(buy.status_code, 200)

        port = self.client.get("/portfolio")
        self.assertEqual(port.status_code, 200)
        body = port.get_data(as_text=True)
        self.assertIn("AAPL", body)
        self.assertIn("أبل", body)

        # Verify buying a non-compliant stock is rejected
        self.client.post("/buy", data={"symbol": "JPM", "quantity": "1"}, follow_redirects=True)
        user = self.service.db.get_user_by_name("ahmed_halal")
        self.assertAlmostEqual(user["balance"], 10000.0 - 2 * 225.5, places=2)

        # Sell the position
        sell = self.client.post("/sell", data={"symbol": "AAPL", "quantity": "2"}, follow_redirects=True)
        self.assertEqual(sell.status_code, 200)
        user_after = self.service.db.get_user_by_name("ahmed_halal")
        self.assertAlmostEqual(user_after["balance"], 10000.0, places=2)


if __name__ == "__main__":
    unittest.main()

import unittest

from exceptions import (AuthError, InsufficientFundsError, InsufficientSharesError,
                        InvalidInputError, NotHalalError)
from services import TradingService, parse_quantity
from tests.fakes import FakeDatabase, make_stock


class ServiceTestCase(unittest.TestCase):
    def setUp(self):
        self.db = FakeDatabase()
        self.stock = make_stock()  # Price: 100
        self.service = TradingService(self.db, fetcher=lambda symbol: self.stock)
        self.user = self.service.register("sara", "secret123")


class AccountTests(ServiceTestCase):
    def test_register_starts_with_10000(self):
        self.assertEqual(self.user.balance, 10000)

    def test_password_is_hashed(self):
        self.assertNotEqual(self.db.users[self.user.id]["password_hash"], "secret123")

    def test_duplicate_username(self):
        with self.assertRaises(AuthError):
            self.service.register("sara", "another123")

    def test_short_password_rejected(self):
        with self.assertRaises(InvalidInputError):
            self.service.register("ahmed", "123")

    def test_login_ok_and_wrong_password(self):
        self.assertEqual(self.service.login("sara", "secret123").id, self.user.id)
        with self.assertRaises(AuthError):
            self.service.login("sara", "wrong-pass")
        with self.assertRaises(AuthError):
            self.service.login("nobody", "secret123")


class BuyTests(ServiceTestCase):
    def test_buy_halal_stock(self):
        self.service.buy(self.user.id, "test", 5)
        self.assertEqual(self.db.users[self.user.id]["balance"], 9500)
        self.assertEqual(self.db.get_quantity(self.user.id, "TEST"), 5)
        self.assertEqual(self.db.transactions[0]["type"], "BUY")

    def test_cannot_buy_haram_stock(self):
        self.stock = make_stock(industry="Casinos")
        with self.assertRaises(NotHalalError):
            self.service.buy(self.user.id, "test", 1)
        self.assertEqual(self.db.users[self.user.id]["balance"], 10000)

    def test_no_margin_trading(self):
        with self.assertRaises(InsufficientFundsError):
            self.service.buy(self.user.id, "test", 101)  # 10,100 > 10,000
        self.assertEqual(self.db.transactions, [])

    def test_requires_login(self):
        with self.assertRaises(AuthError):
            self.service.buy(None, "test", 1)


class SellTests(ServiceTestCase):
    def test_sell_returns_money(self):
        self.service.buy(self.user.id, "test", 5)
        self.stock = make_stock(price=120.0)
        self.service.sell(self.user.id, "test", 5)
        self.assertEqual(self.db.users[self.user.id]["balance"], 10100)
        self.assertEqual(self.db.get_quantity(self.user.id, "TEST"), 0)

    def test_no_short_selling(self):
        with self.assertRaises(InsufficientSharesError):
            self.service.sell(self.user.id, "test", 1)

    def test_can_exit_a_stock_that_became_haram(self):
        self.service.buy(self.user.id, "test", 2)
        self.stock = make_stock(industry="Casinos")
        self.service.sell(self.user.id, "test", 2)  # Allowed to exit position
        self.assertEqual(self.db.get_quantity(self.user.id, "TEST"), 0)


class QuantityTests(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(parse_quantity("2.5"), 2.5)

    def test_invalid(self):
        for bad in ["abc", "", None, "0", "-3", "nan", "inf"]:
            with self.subTest(bad=bad):
                with self.assertRaises(InvalidInputError):
                    parse_quantity(bad)


if __name__ == "__main__":
    unittest.main()

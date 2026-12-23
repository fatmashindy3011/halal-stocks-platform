import unittest

from exceptions import InsufficientFundsError, InvalidInputError
from models import Asset, Crypto, Stock, User, clean_symbol, ratio
from tests.fakes import make_stock


class AbstractionTests(unittest.TestCase):
    def test_cannot_create_abstract_asset(self):
        with self.assertRaises(TypeError):
            Asset("X", "X", 1.0)


class InheritanceTests(unittest.TestCase):
    def test_children_are_assets(self):
        self.assertIsInstance(make_stock(), Asset)
        self.assertIsInstance(Crypto("BTC-USD", "Bitcoin", 50000.0), Asset)


class PolymorphismTests(unittest.TestCase):
    def test_same_call_different_result(self):
        assets = [make_stock(), Crypto("BTC-USD", "Bitcoin", 50000.0)]
        statuses = [asset.get_ruling()[0] for asset in assets]  # Same call for both subclasses
        self.assertEqual(statuses, ["halal", "doubtful"])


class StockRulingTests(unittest.TestCase):
    def test_clean_stock_is_halal(self):
        self.assertEqual(make_stock().get_ruling(), ("halal", []))

    def test_forbidden_business_is_haram(self):
        self.assertEqual(make_stock(industry="Banks - Regional").get_ruling()[0], "haram")

    def test_high_debt_is_haram(self):
        self.assertEqual(make_stock(total_debt=400).get_ruling()[0], "haram")

    def test_ratio_exactly_at_limit_is_allowed(self):
        self.assertEqual(make_stock(total_debt=330).get_ruling()[0], "halal")

    def test_high_interest_income_is_haram(self):
        self.assertEqual(make_stock(interest_income=50).get_ruling()[0], "haram")

    def test_missing_data_is_doubtful(self):
        self.assertEqual(make_stock(interest_income=None).get_ruling()[0], "doubtful")

    def test_failure_beats_missing_data(self):
        stock = make_stock(industry="Casinos", interest_income=None)
        self.assertEqual(stock.get_ruling()[0], "haram")


class EncapsulationTests(unittest.TestCase):
    def test_withdraw_and_deposit(self):
        user = User(1, "sara", 1000)
        user.withdraw(300)
        user.deposit(50)
        self.assertEqual(user.balance, 750)

    def test_cannot_overdraw(self):
        with self.assertRaises(InsufficientFundsError):
            User(1, "sara", 100).withdraw(101)

    def test_balance_is_read_only(self):
        user = User(1, "sara", 100)
        with self.assertRaises(AttributeError):
            user.balance = 999999

    def test_rejects_non_positive_amounts(self):
        for bad in (0, -5):
            with self.assertRaises(InvalidInputError):
                User(1, "sara", 100).deposit(bad)


class HelpersTests(unittest.TestCase):
    def test_clean_symbol(self):
        self.assertEqual(clean_symbol("  aapl "), "AAPL")
        self.assertEqual(clean_symbol("btc-usd"), "BTC-USD")

    def test_clean_symbol_rejects_bad_input(self):
        for bad in ["", "   ", None, "AAPL; DROP", "A" * 20]:
            with self.subTest(bad=bad):
                with self.assertRaises(InvalidInputError):
                    clean_symbol(bad)

    def test_ratio(self):
        self.assertEqual(ratio(1, 4), 0.25)
        self.assertIsNone(ratio(None, 4))
        self.assertIsNone(ratio(1, 0))


if __name__ == "__main__":
    unittest.main()

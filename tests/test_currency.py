"""
Tests for InvoiceForge currency support.
"""

import unittest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from invoiceforge.currency import (
    CurrencyInfo, CurrencyConverter, get_currency_info,
    list_currencies, format_currency, CURRENCIES
)


class TestCurrencyInfo(unittest.TestCase):
    """Tests for the CurrencyInfo class."""

    def test_creation(self):
        """Test creating a CurrencyInfo."""
        info = CurrencyInfo("USD", "US Dollar", "$", 2, "before", False)
        self.assertEqual(info.code, "USD")
        self.assertEqual(info.name, "US Dollar")
        self.assertEqual(info.symbol, "$")
        self.assertEqual(info.decimal_places, 2)
        self.assertEqual(info.symbol_position, "before")
        self.assertFalse(info.space_between)


class TestCurrenciesDatabase(unittest.TestCase):
    """Tests for the currencies database."""

    def test_has_major_currencies(self):
        """Test that major currencies are present."""
        self.assertIn("USD", CURRENCIES)
        self.assertIn("EUR", CURRENCIES)
        self.assertIn("GBP", CURRENCIES)
        self.assertIn("JPY", CURRENCIES)
        self.assertIn("CNY", CURRENCIES)

    def test_currency_count(self):
        """Test that we have 50+ currencies."""
        self.assertGreaterEqual(len(CURRENCIES), 50)

    def test_usd_details(self):
        """Test USD currency details."""
        usd = CURRENCIES["USD"]
        self.assertEqual(usd.name, "US Dollar")
        self.assertEqual(usd.symbol, "$")
        self.assertEqual(usd.decimal_places, 2)

    def test_jpy_zero_decimals(self):
        """Test JPY has zero decimal places."""
        jpy = CURRENCIES["JPY"]
        self.assertEqual(jpy.decimal_places, 0)

    def test_kwd_three_decimals(self):
        """Test KWD has three decimal places."""
        kwd = CURRENCIES["KWD"]
        self.assertEqual(kwd.decimal_places, 3)

    def test_get_currency_info(self):
        """Test get_currency_info function."""
        info = get_currency_info("USD")
        self.assertIsNotNone(info)
        self.assertEqual(info.code, "USD")

    def test_get_currency_info_not_found(self):
        """Test get_currency_info with unknown code."""
        info = get_currency_info("XYZ")
        self.assertIsNone(info)

    def test_get_currency_info_case_insensitive(self):
        """Test get_currency_info is case insensitive."""
        info = get_currency_info("usd")
        self.assertIsNotNone(info)

    def test_list_currencies(self):
        """Test list_currencies function."""
        currencies = list_currencies()
        self.assertIsInstance(currencies, dict)
        self.assertIn("USD", currencies)


class TestFormatCurrency(unittest.TestCase):
    """Tests for the format_currency function."""

    def test_usd_format(self):
        """Test USD formatting."""
        result = format_currency(1234.56, "USD")
        self.assertIn("$", result)
        self.assertIn("1,234.56", result)

    def test_eur_format(self):
        """Test EUR formatting."""
        result = format_currency(1234.56, "EUR")
        self.assertIn("\u20ac", result)

    def test_jpy_format(self):
        """Test JPY formatting (no decimals)."""
        result = format_currency(1234, "JPY")
        self.assertIn("\u00a5", result)
        # Should not have decimal places
        self.assertNotIn(".0", result)

    def test_cny_format(self):
        """Test CNY formatting."""
        result = format_currency(1234.56, "CNY")
        self.assertIn("\u00a5", result)

    def test_unknown_currency(self):
        """Test formatting with unknown currency code."""
        result = format_currency(100.0, "XYZ")
        self.assertIn("XYZ", result)
        self.assertIn("100.00", result)

    def test_zero_amount(self):
        """Test formatting zero amount."""
        result = format_currency(0, "USD")
        self.assertIn("0.00", result)

    def test_negative_amount(self):
        """Test formatting negative amount."""
        result = format_currency(-100.0, "USD")
        self.assertIn("-100.00", result)


class TestCurrencyConverter(unittest.TestCase):
    """Tests for the CurrencyConverter class."""

    def setUp(self):
        """Set up a converter with test rates."""
        self.converter = CurrencyConverter("USD")
        self.converter.set_rate("EUR", 0.85)
        self.converter.set_rate("GBP", 0.73)
        self.converter.set_rate("CNY", 6.45)

    def test_base_rate(self):
        """Test base currency rate is 1.0."""
        self.assertEqual(self.converter.get_rate("USD"), 1.0)

    def test_set_rate(self):
        """Test setting exchange rates."""
        self.converter.set_rate("JPY", 110.0)
        self.assertEqual(self.converter.get_rate("JPY"), 110.0)

    def test_set_rate_invalid_currency(self):
        """Test setting rate for invalid currency."""
        with self.assertRaises(ValueError):
            self.converter.set_rate("INVALID", 1.0)

    def test_set_rate_negative(self):
        """Test setting negative rate."""
        with self.assertRaises(ValueError):
            self.converter.set_rate("EUR", -1.0)

    def test_convert_usd_to_eur(self):
        """Test converting USD to EUR."""
        result = self.converter.convert(100, "USD", "EUR")
        self.assertAlmostEqual(result, 85.0, places=2)

    def test_convert_eur_to_usd(self):
        """Test converting EUR to USD."""
        result = self.converter.convert(100, "EUR", "USD")
        self.assertAlmostEqual(result, 117.65, places=2)

    def test_convert_same_currency(self):
        """Test converting same currency."""
        result = self.converter.convert(100, "USD", "USD")
        self.assertEqual(result, 100)

    def test_convert_missing_rate(self):
        """Test converting with missing rate."""
        with self.assertRaises(ValueError):
            self.converter.convert(100, "USD", "JPY")

    def test_remove_rate(self):
        """Test removing an exchange rate."""
        self.converter.remove_rate("EUR")
        self.assertIsNone(self.converter.get_rate("EUR"))

    def test_remove_base_rate_fails(self):
        """Test that removing base rate raises error."""
        with self.assertRaises(ValueError):
            self.converter.remove_rate("USD")

    def test_get_all_rates(self):
        """Test getting all rates."""
        rates = self.converter.get_all_rates()
        self.assertIn("USD", rates)
        self.assertIn("EUR", rates)
        self.assertIn("GBP", rates)
        self.assertIn("CNY", rates)

    def test_convert_chain(self):
        """Test converting through chain (USD -> EUR -> GBP)."""
        usd_to_gbp = self.converter.convert(100, "USD", "GBP")
        # 100 USD = 85 EUR = 85/0.73 * 0.73 GBP... no, let's calculate:
        # 100 USD -> base: 100/1 = 100 -> GBP: 100 * 0.73 = 73
        self.assertAlmostEqual(usd_to_gbp, 73.0, places=2)


if __name__ == "__main__":
    unittest.main()

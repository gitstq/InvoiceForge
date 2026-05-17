"""
Tests for InvoiceForge tax calculation engine.
"""

import unittest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from invoiceforge.tax import (
    TaxRate, TaxCalculation, calculate_tax, calculate_item_tax,
    calculate_invoice_totals, get_tax_profile, list_tax_profiles
)


class TestTaxRate(unittest.TestCase):
    """Tests for the TaxRate model."""

    def test_tax_rate_creation(self):
        """Test creating a tax rate."""
        rate = TaxRate(name="VAT", rate=19.0)
        self.assertEqual(rate.name, "VAT")
        self.assertEqual(rate.rate, 19.0)
        self.assertFalse(rate.compound)

    def test_tax_rate_compound(self):
        """Test creating a compound tax rate."""
        rate = TaxRate(name="City Tax", rate=5.0, compound=True)
        self.assertTrue(rate.compound)

    def test_tax_rate_to_dict(self):
        """Test converting tax rate to dictionary."""
        rate = TaxRate(name="GST", rate=10.0)
        d = rate.to_dict()
        self.assertEqual(d["name"], "GST")
        self.assertEqual(d["rate"], 10.0)
        self.assertFalse(d["compound"])


class TestCalculateTax(unittest.TestCase):
    """Tests for the calculate_tax function."""

    def test_no_tax(self):
        """Test calculation with no tax rates."""
        result = calculate_tax(100.0, [])
        self.assertEqual(result.subtotal, 100.0)
        self.assertEqual(result.total_tax, 0.0)
        self.assertEqual(result.total, 100.0)
        self.assertEqual(len(result.tax_amounts), 0)

    def test_single_tax(self):
        """Test calculation with a single tax rate."""
        rates = [TaxRate("VAT", 20.0)]
        result = calculate_tax(100.0, rates)
        self.assertEqual(result.subtotal, 100.0)
        self.assertEqual(result.total_tax, 20.0)
        self.assertEqual(result.total, 120.0)

    def test_multiple_non_compound_taxes(self):
        """Test calculation with multiple non-compound taxes."""
        rates = [
            TaxRate("State Tax", 5.0),
            TaxRate("City Tax", 3.0),
        ]
        result = calculate_tax(100.0, rates)
        # Both calculated on base: 5 + 3 = 8
        self.assertEqual(result.total_tax, 8.0)
        self.assertEqual(result.total, 108.0)

    def test_compound_tax(self):
        """Test calculation with compound tax."""
        rates = [
            TaxRate("State Tax", 10.0, compound=False),
            TaxRate("City Tax", 5.0, compound=True),
        ]
        result = calculate_tax(100.0, rates)
        # State: 100 * 0.10 = 10
        # City: (100 + 10) * 0.05 = 5.5
        self.assertEqual(result.total_tax, 15.5)
        self.assertEqual(result.total, 115.5)

    def test_multiple_compound_taxes(self):
        """Test calculation with multiple compound taxes."""
        rates = [
            TaxRate("Tax A", 10.0, compound=False),
            TaxRate("Tax B", 5.0, compound=True),
            TaxRate("Tax C", 2.0, compound=True),
        ]
        result = calculate_tax(100.0, rates)
        # A: 100 * 0.10 = 10
        # B: (100 + 10) * 0.05 = 5.5
        # C: (100 + 10 + 5.5) * 0.02 = 2.31
        self.assertAlmostEqual(result.total_tax, 17.81, places=2)
        self.assertAlmostEqual(result.total, 117.81, places=2)

    def test_tax_inclusive_pricing(self):
        """Test back-calculation from tax-inclusive price."""
        rates = [TaxRate("VAT", 20.0)]
        result = calculate_tax(120.0, rates, tax_inclusive=True)
        # Pre-tax: 120 / 1.20 = 100
        # Tax: 120 - 100 = 20
        self.assertAlmostEqual(result.subtotal, 100.0, places=2)
        self.assertAlmostEqual(result.total_tax, 20.0, places=2)
        self.assertAlmostEqual(result.total, 120.0, places=2)

    def test_tax_inclusive_compound(self):
        """Test back-calculation with compound tax."""
        rates = [
            TaxRate("Tax A", 10.0, compound=False),
            TaxRate("Tax B", 5.0, compound=True),
        ]
        result = calculate_tax(115.5, rates, tax_inclusive=True)
        # Pre-tax: 115.5 / 1.10 / 1.05 = 100
        self.assertAlmostEqual(result.subtotal, 100.0, places=2)
        self.assertAlmostEqual(result.total, 115.5, places=2)

    def test_zero_subtotal(self):
        """Test calculation with zero subtotal."""
        rates = [TaxRate("VAT", 20.0)]
        result = calculate_tax(0.0, rates)
        self.assertEqual(result.total_tax, 0.0)
        self.assertEqual(result.total, 0.0)

    def test_result_to_dict(self):
        """Test converting calculation result to dictionary."""
        rates = [TaxRate("VAT", 20.0)]
        result = calculate_tax(100.0, rates)
        d = result.to_dict()
        self.assertEqual(d["subtotal"], 100.0)
        self.assertEqual(d["total_tax"], 20.0)
        self.assertEqual(d["total"], 120.0)
        self.assertEqual(len(d["tax_amounts"]), 1)


class TestCalculateItemTax(unittest.TestCase):
    """Tests for the calculate_item_tax function."""

    def test_simple_item(self):
        """Test simple item tax calculation."""
        result = calculate_item_tax(2, 50.0, 0, [TaxRate("VAT", 10.0)])
        self.assertEqual(result.subtotal, 100.0)
        self.assertEqual(result.total_tax, 10.0)
        self.assertEqual(result.total, 110.0)

    def test_item_with_discount(self):
        """Test item with discount."""
        result = calculate_item_tax(2, 50.0, 20.0, [TaxRate("VAT", 10.0)])
        # Base: 2*50 - 20 = 80
        # Tax: 80 * 0.10 = 8
        self.assertEqual(result.subtotal, 80.0)
        self.assertEqual(result.total_tax, 8.0)

    def test_item_negative_base(self):
        """Test item where discount exceeds base."""
        result = calculate_item_tax(1, 10.0, 20.0, [TaxRate("VAT", 10.0)])
        # Base should be clamped to 0
        self.assertEqual(result.subtotal, 0.0)
        self.assertEqual(result.total_tax, 0.0)


class TestCalculateInvoiceTotals(unittest.TestCase):
    """Tests for the calculate_invoice_totals function."""

    def test_simple_totals(self):
        """Test simple invoice totals."""
        items = [
            {"quantity": 2, "unit_price": 50.0, "discount": 0, "tax_rate": 10.0},
            {"quantity": 1, "unit_price": 100.0, "discount": 0, "tax_rate": 20.0},
        ]
        totals = calculate_invoice_totals(items)
        # Item 1: 100 base + 10 tax = 110
        # Item 2: 100 base + 20 tax = 120
        # Subtotal: 200, Tax: 30, Total: 230
        self.assertEqual(totals["subtotal"], 200.0)
        self.assertEqual(totals["tax_total"], 30.0)
        self.assertEqual(totals["total"], 230.0)

    def test_totals_with_global_discount(self):
        """Test totals with a global discount."""
        items = [
            {"quantity": 1, "unit_price": 100.0, "discount": 0, "tax_rate": 10.0},
        ]
        totals = calculate_invoice_totals(items, global_discount=10.0)
        # Subtotal: 100, Tax: 10, Discount: 10, Total: 100
        self.assertEqual(totals["subtotal"], 100.0)
        self.assertEqual(totals["tax_total"], 10.0)
        self.assertEqual(totals["discount_total"], 10.0)
        self.assertEqual(totals["total"], 100.0)

    def test_totals_with_item_discounts(self):
        """Test totals with per-item discounts."""
        items = [
            {"quantity": 2, "unit_price": 50.0, "discount": 10.0, "tax_rate": 0.0},
        ]
        totals = calculate_invoice_totals(items)
        # Base: 2*50 - 10 = 90
        self.assertEqual(totals["subtotal"], 90.0)
        self.assertEqual(totals["total"], 90.0)

    def test_empty_items(self):
        """Test with no items."""
        totals = calculate_invoice_totals([])
        self.assertEqual(totals["subtotal"], 0.0)
        self.assertEqual(totals["total"], 0.0)

    def test_totals_tax_inclusive(self):
        """Test tax-inclusive pricing."""
        items = [
            {"quantity": 1, "unit_price": 120.0, "discount": 0, "tax_rate": 20.0},
        ]
        totals = calculate_invoice_totals(items, tax_inclusive=True)
        # 120 is inclusive of 20% tax
        # Pre-tax: 120 / 1.20 = 100
        # Tax: 120 - 100 = 20
        self.assertAlmostEqual(totals["subtotal"], 100.0, places=2)
        self.assertAlmostEqual(totals["tax_total"], 20.0, places=2)
        self.assertAlmostEqual(totals["total"], 120.0, places=2)


class TestTaxProfiles(unittest.TestCase):
    """Tests for predefined tax profiles."""

    def test_get_existing_profile(self):
        """Test getting an existing tax profile."""
        profile = get_tax_profile("CN_GENERAL")
        self.assertIsNotNone(profile)
        self.assertEqual(len(profile), 1)
        self.assertEqual(profile[0].name, "VAT")
        self.assertEqual(profile[0].rate, 13.0)

    def test_get_nonexistent_profile(self):
        """Test getting a non-existent profile."""
        profile = get_tax_profile("NONEXISTENT")
        self.assertIsNone(profile)

    def test_list_tax_profiles(self):
        """Test listing all tax profiles."""
        profiles = list_tax_profiles()
        self.assertIsInstance(profiles, dict)
        self.assertIn("CN_GENERAL", profiles)
        self.assertIn("US_CA", profiles)
        self.assertIn("DE_STANDARD", profiles)

    def test_profile_immutability(self):
        """Test that getting a profile returns a copy."""
        profile1 = get_tax_profile("CN_GENERAL")
        profile1[0].rate = 99.0
        profile2 = get_tax_profile("CN_GENERAL")
        self.assertEqual(profile2[0].rate, 13.0)

    def test_zero_tax_profile(self):
        """Test the zero tax profile."""
        profile = get_tax_profile("ZERO")
        self.assertIsNotNone(profile)
        self.assertEqual(len(profile), 0)

    def test_compound_tax_profile(self):
        """Test a profile with compound taxes (CA_QST)."""
        profile = get_tax_profile("CA_QST")
        self.assertIsNotNone(profile)
        self.assertEqual(len(profile), 2)
        # QST should be compound
        self.assertTrue(profile[1].compound)


if __name__ == "__main__":
    unittest.main()

"""
Tests for InvoiceForge validators.
"""

import unittest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from invoiceforge.validators import (
    validate_email, validate_phone, validate_tax_id,
    validate_currency_code, validate_required_fields,
    validate_client, validate_invoice, validate_invoice_item,
    validate_amount, ValidationError
)
from invoiceforge.models import Client, Invoice, InvoiceItem


class TestValidateEmail(unittest.TestCase):
    """Tests for email validation."""

    def test_valid_emails(self):
        """Test valid email addresses."""
        valid, msg = validate_email("user@example.com")
        self.assertTrue(valid)

        valid, msg = validate_email("test.name+tag@domain.co.uk")
        self.assertTrue(valid)

    def test_invalid_emails(self):
        """Test invalid email addresses."""
        valid, msg = validate_email("notanemail")
        self.assertFalse(valid)

        valid, msg = validate_email("@domain.com")
        self.assertFalse(valid)

        valid, msg = validate_email("user@")
        self.assertFalse(valid)

    def test_empty_email(self):
        """Test that empty email is valid (optional field)."""
        valid, msg = validate_email("")
        self.assertTrue(valid)

    def test_none_email(self):
        """Test that None email is valid (optional field)."""
        valid, msg = validate_email(None)
        self.assertTrue(valid)


class TestValidatePhone(unittest.TestCase):
    """Tests for phone validation."""

    def test_valid_phones(self):
        """Test valid phone numbers."""
        valid, msg = validate_phone("+1-555-1234")
        self.assertTrue(valid)

        valid, msg = validate_phone("+44 20 7946 0958")
        self.assertTrue(valid)

        valid, msg = validate_phone("(555) 123-4567")
        self.assertTrue(valid)

        valid, msg = validate_phone("+86 138 0013 8000")
        self.assertTrue(valid)

    def test_invalid_phones(self):
        """Test invalid phone numbers."""
        valid, msg = validate_phone("123")
        self.assertFalse(valid)

        valid, msg = validate_phone("abc")
        self.assertFalse(valid)

    def test_empty_phone(self):
        """Test that empty phone is valid (optional field)."""
        valid, msg = validate_phone("")
        self.assertTrue(valid)


class TestValidateTaxId(unittest.TestCase):
    """Tests for tax ID validation."""

    def test_eu_vat(self):
        """Test EU VAT number."""
        valid, msg = validate_tax_id("DE123456789")
        self.assertTrue(valid)

    def test_us_ein(self):
        """Test US EIN format."""
        valid, msg = validate_tax_id("12-3456789")
        self.assertTrue(valid)

    def test_us_ssn(self):
        """Test US SSN format."""
        valid, msg = validate_tax_id("123-45-6789")
        self.assertTrue(valid)

    def test_china_tax_id(self):
        """Test China unified social credit code."""
        # 18 characters with valid format
        valid, msg = validate_tax_id("911100006000000000")
        self.assertTrue(valid)

    def test_generic_tax_id(self):
        """Test generic alphanumeric tax ID."""
        valid, msg = validate_tax_id("TAX12345")
        self.assertTrue(valid)

    def test_empty_tax_id(self):
        """Test that empty tax ID is valid (optional field)."""
        valid, msg = validate_tax_id("")
        self.assertTrue(valid)

    def test_invalid_tax_id(self):
        """Test invalid tax ID."""
        valid, msg = validate_tax_id("ab")
        self.assertFalse(valid)


class TestValidateCurrencyCode(unittest.TestCase):
    """Tests for currency code validation."""

    def test_valid_codes(self):
        """Test valid currency codes."""
        for code in ["USD", "EUR", "GBP", "JPY", "CNY"]:
            valid, msg = validate_currency_code(code)
            self.assertTrue(valid, f"{code} should be valid")

    def test_invalid_code(self):
        """Test invalid currency code."""
        valid, msg = validate_currency_code("XYZ")
        self.assertFalse(valid)

    def test_empty_code(self):
        """Test empty currency code."""
        valid, msg = validate_currency_code("")
        self.assertFalse(valid)

    def test_case_insensitive(self):
        """Test that validation is case insensitive."""
        valid, msg = validate_currency_code("usd")
        self.assertTrue(valid)


class TestValidateRequiredFields(unittest.TestCase):
    """Tests for required field validation."""

    def test_all_present(self):
        """Test with all required fields present."""
        errors = validate_required_fields(
            {"name": "Test", "email": "test@test.com"},
            ["name", "email"]
        )
        self.assertEqual(len(errors), 0)

    def test_missing_field(self):
        """Test with missing required field."""
        errors = validate_required_fields(
            {"name": "Test"},
            ["name", "email"]
        )
        self.assertEqual(len(errors), 1)
        self.assertIn("email", errors[0])

    def test_empty_string_field(self):
        """Test with empty string as required field."""
        errors = validate_required_fields(
            {"name": ""},
            ["name"]
        )
        self.assertEqual(len(errors), 1)


class TestValidateClient(unittest.TestCase):
    """Tests for client validation."""

    def test_valid_client(self):
        """Test validating a valid client."""
        client = Client(name="Test Client", email="test@test.com")
        errors = validate_client(client)
        self.assertEqual(len(errors), 0)

    def test_missing_name(self):
        """Test client without name."""
        client = Client()
        errors = validate_client(client)
        self.assertTrue(any("name" in e.lower() for e in errors))

    def test_invalid_email(self):
        """Test client with invalid email."""
        client = Client(name="Test", email="notanemail")
        errors = validate_client(client)
        self.assertTrue(any("email" in e.lower() for e in errors))

    def test_invalid_phone(self):
        """Test client with invalid phone."""
        client = Client(name="Test", phone="abc")
        errors = validate_client(client)
        self.assertTrue(any("phone" in e.lower() for e in errors))


class TestValidateInvoiceItem(unittest.TestCase):
    """Tests for invoice item validation."""

    def test_valid_item(self):
        """Test validating a valid item."""
        item = InvoiceItem(description="Widget", quantity=2, unit_price=10.0)
        errors = validate_invoice_item(item)
        self.assertEqual(len(errors), 0)

    def test_missing_description(self):
        """Test item without description."""
        item = InvoiceItem()
        errors = validate_invoice_item(item)
        self.assertTrue(any("description" in e.lower() for e in errors))

    def test_negative_quantity(self):
        """Test item with negative quantity."""
        item = InvoiceItem(description="Test", quantity=-1)
        errors = validate_invoice_item(item)
        self.assertTrue(any("quantity" in e.lower() for e in errors))

    def test_negative_price(self):
        """Test item with negative price."""
        item = InvoiceItem(description="Test", unit_price=-10.0)
        errors = validate_invoice_item(item)
        self.assertTrue(any("price" in e.lower() for e in errors))


class TestValidateInvoice(unittest.TestCase):
    """Tests for invoice validation."""

    def test_valid_invoice(self):
        """Test validating a valid invoice."""
        inv = Invoice(
            invoice_number="INV-001",
            client_id=1,
            status="draft",
            issue_date="2024-01-01",
            due_date="2024-01-31",
            currency="USD"
        )
        items = [InvoiceItem(description="Test", quantity=1, unit_price=10.0)]
        errors = validate_invoice(inv, items)
        self.assertEqual(len(errors), 0)

    def test_missing_invoice_number(self):
        """Test invoice without number."""
        inv = Invoice(client_id=1, issue_date="2024-01-01", due_date="2024-01-31", currency="USD")
        errors = validate_invoice(inv)
        self.assertTrue(any("number" in e.lower() for e in errors))

    def test_missing_client_id(self):
        """Test invoice without client."""
        inv = Invoice(invoice_number="INV-001", issue_date="2024-01-01", due_date="2024-01-31", currency="USD")
        errors = validate_invoice(inv)
        self.assertTrue(any("client" in e.lower() for e in errors))

    def test_invalid_status(self):
        """Test invoice with invalid status."""
        inv = Invoice(
            invoice_number="INV-001", client_id=1,
            status="invalid", issue_date="2024-01-01",
            due_date="2024-01-31", currency="USD"
        )
        errors = validate_invoice(inv)
        self.assertTrue(any("status" in e.lower() for e in errors))

    def test_invalid_date_format(self):
        """Test invoice with invalid date format."""
        inv = Invoice(
            invoice_number="INV-001", client_id=1,
            issue_date="not-a-date", due_date="2024-01-31", currency="USD"
        )
        errors = validate_invoice(inv)
        self.assertTrue(any("date" in e.lower() for e in errors))

    def test_invalid_currency(self):
        """Test invoice with invalid currency."""
        inv = Invoice(
            invoice_number="INV-001", client_id=1,
            issue_date="2024-01-01", due_date="2024-01-31", currency="INVALID"
        )
        errors = validate_invoice(inv)
        self.assertTrue(any("currency" in e.lower() for e in errors))

    def test_empty_items(self):
        """Test invoice with no items."""
        inv = Invoice(
            invoice_number="INV-001", client_id=1,
            issue_date="2024-01-01", due_date="2024-01-31", currency="USD"
        )
        errors = validate_invoice(inv, [])
        self.assertTrue(any("item" in e.lower() for e in errors))

    def test_items_without_validation(self):
        """Test invoice validation without items list."""
        inv = Invoice(
            invoice_number="INV-001", client_id=1,
            issue_date="2024-01-01", due_date="2024-01-31", currency="USD"
        )
        errors = validate_invoice(inv)
        # Should not complain about items when items=None
        self.assertFalse(any("item" in e.lower() for e in errors))


class TestValidateAmount(unittest.TestCase):
    """Tests for amount validation."""

    def test_positive_amount(self):
        """Test positive amount."""
        valid, msg = validate_amount(100.0)
        self.assertTrue(valid)

    def test_zero_amount(self):
        """Test zero amount."""
        valid, msg = validate_amount(0.0)
        self.assertTrue(valid)

    def test_negative_amount(self):
        """Test negative amount."""
        valid, msg = validate_amount(-10.0)
        self.assertFalse(valid)


class TestValidationError(unittest.TestCase):
    """Tests for ValidationError."""

    def test_error_creation(self):
        """Test creating a validation error."""
        err = ValidationError("email", "Invalid format")
        self.assertEqual(err.field, "email")
        self.assertEqual(err.message, "Invalid format")
        self.assertIn("email", str(err))
        self.assertIn("Invalid format", str(err))


if __name__ == "__main__":
    unittest.main()

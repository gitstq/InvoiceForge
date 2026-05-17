"""
Tests for InvoiceForge data models.
"""

import unittest
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from invoiceforge.models import (
    Client, Invoice, InvoiceItem, Payment, Organization, InvoiceTemplate,
    InvoiceStatus, PaymentMethod
)


class TestClient(unittest.TestCase):
    """Tests for the Client model."""

    def test_create_client_defaults(self):
        """Test creating a client with default values."""
        client = Client()
        self.assertIsNone(client.id)
        self.assertEqual(client.name, "")
        self.assertEqual(client.email, "")

    def test_create_client_with_values(self):
        """Test creating a client with specific values."""
        client = Client(
            name="Acme Corp",
            email="contact@acme.com",
            phone="+1-555-1234",
            city="New York",
            country="US"
        )
        self.assertEqual(client.name, "Acme Corp")
        self.assertEqual(client.email, "contact@acme.com")
        self.assertEqual(client.phone, "+1-555-1234")
        self.assertEqual(client.city, "New York")
        self.assertEqual(client.country, "US")

    def test_client_to_dict(self):
        """Test converting a client to dictionary."""
        client = Client(name="Test", email="test@test.com")
        d = client.to_dict()
        self.assertEqual(d["name"], "Test")
        self.assertEqual(d["email"], "test@test.com")
        self.assertIsNone(d["id"])

    def test_client_from_dict(self):
        """Test creating a client from dictionary."""
        data = {"name": "Test", "email": "test@test.com", "extra": "ignored"}
        client = Client.from_dict(data)
        self.assertEqual(client.name, "Test")
        self.assertEqual(client.email, "test@test.com")
        self.assertFalse(hasattr(client, "extra"))

    def test_client_str(self):
        """Test client string representation."""
        client = Client(name="Acme", email="acme@test.com")
        self.assertIn("Acme", str(client))
        self.assertIn("acme@test.com", str(client))


class TestInvoiceItem(unittest.TestCase):
    """Tests for the InvoiceItem model."""

    def test_create_item_defaults(self):
        """Test creating an item with defaults."""
        item = InvoiceItem()
        self.assertEqual(item.quantity, 1.0)
        self.assertEqual(item.unit_price, 0.0)
        self.assertEqual(item.tax_rate, 0.0)
        self.assertEqual(item.total, 0.0)

    def test_calculate_total_simple(self):
        """Test simple total calculation (no tax, no discount)."""
        item = InvoiceItem(description="Widget", quantity=2, unit_price=10.0)
        total = item.calculate_total()
        self.assertEqual(total, 20.0)

    def test_calculate_total_with_tax(self):
        """Test total calculation with tax."""
        item = InvoiceItem(description="Widget", quantity=2, unit_price=10.0, tax_rate=10.0)
        total = item.calculate_total()
        self.assertEqual(total, 22.0)

    def test_calculate_total_with_discount(self):
        """Test total calculation with discount."""
        item = InvoiceItem(description="Widget", quantity=2, unit_price=10.0, discount=5.0)
        total = item.calculate_total()
        self.assertEqual(total, 15.0)

    def test_calculate_total_with_tax_and_discount(self):
        """Test total calculation with both tax and discount."""
        item = InvoiceItem(
            description="Widget", quantity=3, unit_price=100.0,
            tax_rate=20.0, discount=50.0
        )
        total = item.calculate_total()
        # (3*100 - 50) * 1.20 = 250 * 1.20 = 300
        self.assertEqual(total, 300.0)

    def test_item_to_dict(self):
        """Test converting an item to dictionary."""
        item = InvoiceItem(description="Test", quantity=5, unit_price=2.0)
        d = item.to_dict()
        self.assertEqual(d["description"], "Test")
        self.assertEqual(d["quantity"], 5)
        self.assertEqual(d["unit_price"], 2.0)


class TestInvoice(unittest.TestCase):
    """Tests for the Invoice model."""

    def test_create_invoice_defaults(self):
        """Test creating an invoice with defaults."""
        inv = Invoice()
        self.assertEqual(inv.status, InvoiceStatus.DRAFT.value)
        self.assertEqual(inv.currency, "USD")
        self.assertEqual(inv.total, 0.0)

    def test_invoice_status_enum(self):
        """Test InvoiceStatus enum values."""
        self.assertEqual(InvoiceStatus.DRAFT.value, "draft")
        self.assertEqual(InvoiceStatus.SENT.value, "sent")
        self.assertEqual(InvoiceStatus.PAID.value, "paid")
        self.assertEqual(InvoiceStatus.OVERDUE.value, "overdue")
        self.assertEqual(InvoiceStatus.CANCELLED.value, "cancelled")

    def test_invoice_to_dict(self):
        """Test converting an invoice to dictionary."""
        inv = Invoice(invoice_number="INV-001", total=100.0)
        d = inv.to_dict()
        self.assertEqual(d["invoice_number"], "INV-001")
        self.assertEqual(d["total"], 100.0)

    def test_invoice_from_dict(self):
        """Test creating an invoice from dictionary."""
        data = {"invoice_number": "INV-002", "total": 200.0, "extra": "ignored"}
        inv = Invoice.from_dict(data)
        self.assertEqual(inv.invoice_number, "INV-002")
        self.assertEqual(inv.total, 200.0)


class TestPayment(unittest.TestCase):
    """Tests for the Payment model."""

    def test_payment_defaults(self):
        """Test creating a payment with defaults."""
        pay = Payment()
        self.assertEqual(pay.method, PaymentMethod.BANK_TRANSFER.value)
        self.assertEqual(pay.amount, 0.0)

    def test_payment_methods(self):
        """Test PaymentMethod enum values."""
        self.assertEqual(PaymentMethod.BANK_TRANSFER.value, "bank_transfer")
        self.assertEqual(PaymentMethod.CREDIT_CARD.value, "credit_card")
        self.assertEqual(PaymentMethod.PAYPAL.value, "paypal")
        self.assertEqual(PaymentMethod.CASH.value, "cash")
        self.assertEqual(PaymentMethod.OTHER.value, "other")


class TestOrganization(unittest.TestCase):
    """Tests for the Organization model."""

    def test_organization_defaults(self):
        """Test creating an organization with defaults."""
        org = Organization()
        self.assertEqual(org.name, "")
        self.assertEqual(org.payment_info, "")

    def test_organization_to_dict(self):
        """Test converting organization to dictionary."""
        org = Organization(name="Test Co", email="info@test.com")
        d = org.to_dict()
        self.assertEqual(d["name"], "Test Co")
        self.assertEqual(d["email"], "info@test.com")


class TestInvoiceTemplate(unittest.TestCase):
    """Tests for the InvoiceTemplate model."""

    def test_template_defaults(self):
        """Test creating a template with defaults."""
        tmpl = InvoiceTemplate()
        self.assertEqual(tmpl.name, "Default")
        self.assertEqual(tmpl.primary_color, "#1a73e8")
        self.assertTrue(tmpl.show_logo)
        self.assertTrue(tmpl.show_payment_info)

    def test_template_custom(self):
        """Test creating a custom template."""
        tmpl = InvoiceTemplate(
            name="Dark", primary_color="#333333",
            show_logo=False, font_size=12
        )
        self.assertEqual(tmpl.name, "Dark")
        self.assertEqual(tmpl.primary_color, "#333333")
        self.assertFalse(tmpl.show_logo)
        self.assertEqual(tmpl.font_size, 12)


if __name__ == "__main__":
    unittest.main()

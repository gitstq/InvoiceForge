"""
Tests for InvoiceForge PDF generator.
"""

import unittest
import sys
import os
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from invoiceforge.pdf_generator import (
    PDFBuilder, generate_invoice_pdf, save_invoice_pdf,
    _hex_to_rgb, _add_text_cmd, _add_line_cmd
)
from invoiceforge.models import (
    Invoice, InvoiceItem, Client, Organization, InvoiceTemplate
)


class TestHexToRgb(unittest.TestCase):
    """Tests for the _hex_to_rgb function."""

    def test_basic_colors(self):
        """Test basic color conversions."""
        self.assertEqual(_hex_to_rgb("#000000"), (0, 0, 0))
        self.assertEqual(_hex_to_rgb("#ffffff"), (255, 255, 255))
        self.assertEqual(_hex_to_rgb("#ff0000"), (255, 0, 0))

    def test_no_hash(self):
        """Test color without hash prefix."""
        self.assertEqual(_hex_to_rgb("1a73e8"), (26, 115, 232))

    def test_invalid_color(self):
        """Test invalid color returns black."""
        self.assertEqual(_hex_to_rgb("xyz"), (0, 0, 0))

    def test_short_hex(self):
        """Test short hex returns black."""
        self.assertEqual(_hex_to_rgb("abc"), (0, 0, 0))


class TestPDFBuilder(unittest.TestCase):
    """Tests for the PDFBuilder class."""

    def test_create_builder(self):
        """Test creating a PDF builder."""
        builder = PDFBuilder()
        self.assertIsNotNone(builder)

    def test_new_page(self):
        """Test creating a new page."""
        builder = PDFBuilder()
        idx = builder.new_page()
        self.assertEqual(idx, 0)
        self.assertEqual(len(builder._pages), 1)

    def test_new_page_custom_size(self):
        """Test creating a page with custom size."""
        builder = PDFBuilder()
        builder.new_page(612, 792)  # US Letter
        page = builder._pages[0]
        self.assertEqual(page["width"], 612)
        self.assertEqual(page["height"], 792)

    def test_build_empty_pdf(self):
        """Test building an empty PDF."""
        builder = PDFBuilder()
        builder.new_page()
        pdf_bytes = builder._build_full()
        self.assertIsInstance(pdf_bytes, bytes)
        self.assertTrue(pdf_bytes.startswith(b"%PDF-1.4"))
        self.assertTrue(pdf_bytes.rstrip().endswith(b"%%EOF"))

    def test_build_pdf_with_text(self):
        """Test building a PDF with text content."""
        builder = PDFBuilder()
        builder.new_page()
        streams = builder._pages[0].get("streams", [])
        _add_text_cmd(streams, 100, 700, "Hello, World!")
        builder._pages[0]["streams"] = streams
        pdf_bytes = builder._build_full()
        self.assertIsInstance(pdf_bytes, bytes)
        self.assertIn(b"Hello, World!", pdf_bytes)

    def test_build_pdf_with_line(self):
        """Test building a PDF with lines."""
        builder = PDFBuilder()
        builder.new_page()
        streams = builder._pages[0].get("streams", [])
        _add_line_cmd(streams, 50, 700, 545, 700, width=1.0)
        builder._pages[0]["streams"] = streams
        pdf_bytes = builder._build_full()
        self.assertIsInstance(pdf_bytes, bytes)

    def test_build_pdf_multiple_pages(self):
        """Test building a PDF with multiple pages."""
        builder = PDFBuilder()
        builder.new_page()
        builder.new_page()
        builder.new_page()
        pdf_bytes = builder._build_full()
        self.assertIsInstance(pdf_bytes, bytes)
        # Should contain /Pages with Count=3
        self.assertIn(b"/Count", pdf_bytes)


class TestGenerateInvoicePdf(unittest.TestCase):
    """Tests for the generate_invoice_pdf function."""

    def _make_test_data(self):
        """Create test data for invoice PDF generation."""
        org = Organization(
            name="Test Company Inc.",
            email="info@testcompany.com",
            phone="+1-555-1234",
            address="123 Business Ave",
            city="New York",
            country="US",
            tax_id="US123456789",
            payment_info="Bank: Test Bank\nAccount: 1234567890\nRouting: 021000021"
        )
        client = Client(
            name="Acme Corporation",
            email="billing@acme.com",
            phone="+1-555-5678",
            address="456 Client St",
            city="Los Angeles",
            country="US",
            tax_id="US987654321"
        )
        invoice = Invoice(
            invoice_number="INV-001",
            client_id=1,
            status="sent",
            issue_date="2024-01-15",
            due_date="2024-02-15",
            currency="USD",
            notes="Payment due within 30 days.",
            subtotal=300.0,
            tax_total=30.0,
            discount_total=0.0,
            total=330.0,
        )
        items = [
            InvoiceItem(
                description="Web Development Services",
                quantity=10, unit_price=25.0, tax_rate=10.0, total=275.0
            ),
            InvoiceItem(
                description="Domain Registration (1 year)",
                quantity=1, unit_price=15.0, tax_rate=10.0, total=16.5
            ),
        ]
        return invoice, client, org, items

    def test_generate_basic_pdf(self):
        """Test generating a basic invoice PDF."""
        invoice, client, org, items = self._make_test_data()
        pdf_bytes = generate_invoice_pdf(invoice, client, org, items)
        self.assertIsInstance(pdf_bytes, bytes)
        self.assertTrue(len(pdf_bytes) > 0)

    def test_pdf_starts_with_header(self):
        """Test that PDF starts with proper header."""
        invoice, client, org, items = self._make_test_data()
        pdf_bytes = generate_invoice_pdf(invoice, client, org, items)
        self.assertTrue(pdf_bytes.startswith(b"%PDF-1.4"))

    def test_pdf_ends_with_eof(self):
        """Test that PDF ends with %%EOF."""
        invoice, client, org, items = self._make_test_data()
        pdf_bytes = generate_invoice_pdf(invoice, client, org, items)
        self.assertTrue(pdf_bytes.rstrip().endswith(b"%%EOF"))

    def test_pdf_contains_company_name(self):
        """Test that PDF contains the company name."""
        invoice, client, org, items = self._make_test_data()
        pdf_bytes = generate_invoice_pdf(invoice, client, org, items)
        self.assertIn(b"Test Company Inc.", pdf_bytes)

    def test_pdf_contains_client_name(self):
        """Test that PDF contains the client name."""
        invoice, client, org, items = self._make_test_data()
        pdf_bytes = generate_invoice_pdf(invoice, client, org, items)
        self.assertIn(b"Acme Corporation", pdf_bytes)

    def test_pdf_contains_invoice_number(self):
        """Test that PDF contains the invoice number."""
        invoice, client, org, items = self._make_test_data()
        pdf_bytes = generate_invoice_pdf(invoice, client, org, items)
        self.assertIn(b"INV-001", pdf_bytes)

    def test_pdf_with_custom_template(self):
        """Test PDF generation with custom template."""
        invoice, client, org, items = self._make_test_data()
        template = InvoiceTemplate(
            name="Dark",
            primary_color="#333333",
            footer_text="Custom footer text"
        )
        pdf_bytes = generate_invoice_pdf(invoice, client, org, items, template)
        self.assertIsInstance(pdf_bytes, bytes)
        self.assertIn(b"Custom footer text", pdf_bytes)

    def test_pdf_with_payments(self):
        """Test PDF generation with payment records."""
        from invoiceforge.models import Payment
        invoice, client, org, items = self._make_test_data()
        payments = [
            Payment(amount=100.0, method="bank_transfer", reference="PAY-001"),
            Payment(amount=50.0, method="credit_card", reference="PAY-002"),
        ]
        pdf_bytes = generate_invoice_pdf(invoice, client, org, items, payments=payments)
        self.assertIsInstance(pdf_bytes, bytes)
        self.assertIn(b"Payments Received", pdf_bytes)

    def test_save_pdf_to_file(self):
        """Test saving PDF to a file."""
        invoice, client, org, items = self._make_test_data()
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as f:
            filepath = f.name

        try:
            result = save_invoice_pdf(filepath, invoice, client, org, items)
            self.assertEqual(result, filepath)
            self.assertTrue(os.path.exists(filepath))
            self.assertGreater(os.path.getsize(filepath), 0)

            # Verify it's a valid PDF
            with open(filepath, "rb") as f:
                content = f.read()
            self.assertTrue(content.startswith(b"%PDF-1.4"))
        finally:
            os.unlink(filepath)

    def test_pdf_with_unicode_chars(self):
        """Test PDF with characters that need latin-1 encoding."""
        org = Organization(name="Test Company GmbH")
        client = Client(name="Muller & Sons", city="Munchen")
        invoice = Invoice(
            invoice_number="INV-002", client_id=1,
            status="draft", issue_date="2024-01-01", due_date="2024-01-31",
            currency="EUR", total=100.0
        )
        items = [InvoiceItem(description="Service", quantity=1, unit_price=100.0)]
        pdf_bytes = generate_invoice_pdf(invoice, client, org, items)
        self.assertIsInstance(pdf_bytes, bytes)
        self.assertTrue(pdf_bytes.startswith(b"%PDF-1.4"))


class TestTextAndLineCommands(unittest.TestCase):
    """Tests for text and line command helpers."""

    def test_add_text_cmd(self):
        """Test adding text command."""
        streams = []
        _add_text_cmd(streams, 100, 700, "Test", font="F1", size=12, color=(0, 0, 0))
        self.assertEqual(len(streams), 1)
        cmd = streams[0].decode("latin-1")
        self.assertIn("BT", cmd)
        self.assertIn("ET", cmd)
        self.assertIn("Test", cmd)

    def test_add_text_cmd_with_color(self):
        """Test text command with custom color."""
        streams = []
        _add_text_cmd(streams, 100, 700, "Test", color=(255, 0, 0))
        cmd = streams[0].decode("latin-1")
        self.assertIn("1.000 0.000 0.000 rg", cmd)

    def test_add_line_cmd(self):
        """Test adding line command."""
        streams = []
        _add_line_cmd(streams, 50, 700, 545, 700, width=1.0)
        self.assertEqual(len(streams), 1)
        cmd = streams[0].decode("latin-1")
        self.assertIn("m", cmd)
        self.assertIn("l", cmd)
        self.assertIn("S", cmd)

    def test_add_line_cmd_with_color(self):
        """Test line command with custom color."""
        streams = []
        _add_line_cmd(streams, 50, 700, 545, 700, color=(0, 0, 255))
        cmd = streams[0].decode("latin-1")
        self.assertIn("0.000 0.000 1.000 RG", cmd)


if __name__ == "__main__":
    unittest.main()

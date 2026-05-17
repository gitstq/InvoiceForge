"""
Tests for InvoiceForge database layer.
"""

import unittest
import sys
import os
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from invoiceforge.database import Database
from invoiceforge.models import (
    Client, Invoice, InvoiceItem, Payment, Organization, InvoiceStatus
)


class TestDatabase(unittest.TestCase):
    """Tests for the Database class."""

    def setUp(self):
        """Create a temporary database for each test."""
        self.db_fd, self.db_path = tempfile.mkstemp(suffix=".db")
        self.db = Database(self.db_path)

    def tearDown(self):
        """Clean up the temporary database."""
        self.db.close()
        os.close(self.db_fd)
        os.unlink(self.db_path)

    # ==================== Organization Tests ====================

    def test_get_organization_creates_default(self):
        """Test that getting organization creates a default one."""
        org = self.db.get_organization()
        self.assertIsNotNone(org)
        self.assertEqual(org.name, "")

    def test_create_and_get_organization(self):
        """Test creating and retrieving an organization."""
        org = Organization(
            name="Test Corp", email="info@test.com",
            phone="+1-555-0000", city="Test City"
        )
        self.db.create_organization(org)
        retrieved = self.db.get_organization()
        self.assertEqual(retrieved.name, "Test Corp")
        self.assertEqual(retrieved.email, "info@test.com")

    def test_update_organization(self):
        """Test updating organization."""
        org = Organization(name="Old Name")
        self.db.create_organization(org)
        retrieved = self.db.get_organization()
        retrieved.name = "New Name"
        self.db.update_organization(retrieved)
        updated = self.db.get_organization()
        self.assertEqual(updated.name, "New Name")

    # ==================== Client Tests ====================

    def test_create_client(self):
        """Test creating a client."""
        client = Client(name="Acme Corp", email="acme@test.com")
        client_id = self.db.create_client(client)
        self.assertIsNotNone(client_id)
        self.assertGreater(client_id, 0)

    def test_get_client(self):
        """Test retrieving a client by ID."""
        client = Client(name="Test Client", email="test@test.com")
        client_id = self.db.create_client(client)
        retrieved = self.db.get_client(client_id)
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.name, "Test Client")
        self.assertEqual(retrieved.email, "test@test.com")

    def test_get_client_not_found(self):
        """Test retrieving a non-existent client."""
        retrieved = self.db.get_client(9999)
        self.assertIsNone(retrieved)

    def test_get_all_clients(self):
        """Test retrieving all clients."""
        self.db.create_client(Client(name="Client A"))
        self.db.create_client(Client(name="Client B"))
        clients = self.db.get_all_clients()
        self.assertEqual(len(clients), 2)

    def test_update_client(self):
        """Test updating a client."""
        client = Client(name="Old Name")
        client_id = self.db.create_client(client)
        client.id = client_id
        client.name = "New Name"
        result = self.db.update_client(client)
        self.assertTrue(result)
        retrieved = self.db.get_client(client_id)
        self.assertEqual(retrieved.name, "New Name")

    def test_delete_client(self):
        """Test deleting a client."""
        client = Client(name="To Delete")
        client_id = self.db.create_client(client)
        result = self.db.delete_client(client_id)
        self.assertTrue(result)
        self.assertIsNone(self.db.get_client(client_id))

    def test_search_clients(self):
        """Test searching clients."""
        self.db.create_client(Client(name="Acme Corporation"))
        self.db.create_client(Client(name="Beta Industries"))
        self.db.create_client(Client(name="Gamma LLC"))
        results = self.db.search_clients("acme")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].name, "Acme Corporation")

    def test_search_clients_by_email(self):
        """Test searching clients by email."""
        self.db.create_client(Client(name="Test", email="unique@test.com"))
        results = self.db.search_clients("unique@test.com")
        self.assertEqual(len(results), 1)

    # ==================== Invoice Tests ====================

    def _create_test_client(self) -> int:
        """Helper to create a test client."""
        return self.db.create_client(Client(name="Test Client"))

    def test_create_invoice(self):
        """Test creating an invoice."""
        client_id = self._create_test_client()
        inv = Invoice(
            invoice_number="INV-001",
            client_id=client_id,
            status="draft",
            issue_date="2024-01-01",
            due_date="2024-01-31",
            total=100.0
        )
        inv_id = self.db.create_invoice(inv)
        self.assertIsNotNone(inv_id)

    def test_get_invoice(self):
        """Test retrieving an invoice."""
        client_id = self._create_test_client()
        inv = Invoice(
            invoice_number="INV-002", client_id=client_id,
            issue_date="2024-01-01", due_date="2024-01-31"
        )
        inv_id = self.db.create_invoice(inv)
        retrieved = self.db.get_invoice(inv_id)
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.invoice_number, "INV-002")

    def test_get_all_invoices(self):
        """Test retrieving all invoices."""
        client_id = self._create_test_client()
        for i in range(3):
            inv = Invoice(
                invoice_number=f"INV-{i:03d}", client_id=client_id,
                issue_date="2024-01-01", due_date="2024-01-31"
            )
            self.db.create_invoice(inv)
        invoices = self.db.get_all_invoices()
        self.assertEqual(len(invoices), 3)

    def test_get_invoices_by_status(self):
        """Test filtering invoices by status."""
        client_id = self._create_test_client()
        for status in ["draft", "sent", "paid"]:
            inv = Invoice(
                invoice_number=f"INV-{status}", client_id=client_id,
                status=status, issue_date="2024-01-01", due_date="2024-01-31"
            )
            self.db.create_invoice(inv)

        draft = self.db.get_invoices_by_status("draft")
        self.assertEqual(len(draft), 1)
        self.assertEqual(draft[0].status, "draft")

    def test_get_invoices_by_client(self):
        """Test filtering invoices by client."""
        c1 = self.db.create_client(Client(name="Client 1"))
        c2 = self.db.create_client(Client(name="Client 2"))
        self.db.create_invoice(Invoice(
            invoice_number="INV-001", client_id=c1,
            issue_date="2024-01-01", due_date="2024-01-31"
        ))
        self.db.create_invoice(Invoice(
            invoice_number="INV-002", client_id=c2,
            issue_date="2024-01-01", due_date="2024-01-31"
        ))

        invoices = self.db.get_invoices_by_client(c1)
        self.assertEqual(len(invoices), 1)
        self.assertEqual(invoices[0].invoice_number, "INV-001")

    def test_update_invoice(self):
        """Test updating an invoice."""
        client_id = self._create_test_client()
        inv = Invoice(
            invoice_number="INV-003", client_id=client_id,
            issue_date="2024-01-01", due_date="2024-01-31"
        )
        inv_id = self.db.create_invoice(inv)
        inv.id = inv_id
        inv.status = "sent"
        result = self.db.update_invoice(inv)
        self.assertTrue(result)
        retrieved = self.db.get_invoice(inv_id)
        self.assertEqual(retrieved.status, "sent")

    def test_delete_invoice(self):
        """Test deleting an invoice."""
        client_id = self._create_test_client()
        inv = Invoice(
            invoice_number="INV-004", client_id=client_id,
            issue_date="2024-01-01", due_date="2024-01-31"
        )
        inv_id = self.db.create_invoice(inv)
        result = self.db.delete_invoice(inv_id)
        self.assertTrue(result)
        self.assertIsNone(self.db.get_invoice(inv_id))

    def test_next_invoice_number(self):
        """Test generating next invoice number."""
        num1 = self.db.get_next_invoice_number()
        self.assertEqual(num1, "INV-001")

        client_id = self._create_test_client()
        self.db.create_invoice(Invoice(
            invoice_number="INV-001", client_id=client_id,
            issue_date="2024-01-01", due_date="2024-01-31"
        ))
        num2 = self.db.get_next_invoice_number()
        self.assertEqual(num2, "INV-002")

    # ==================== Invoice Items Tests ====================

    def test_create_invoice_item(self):
        """Test creating an invoice item."""
        client_id = self._create_test_client()
        inv_id = self.db.create_invoice(Invoice(
            invoice_number="INV-005", client_id=client_id,
            issue_date="2024-01-01", due_date="2024-01-31"
        ))
        item = InvoiceItem(
            invoice_id=inv_id, description="Widget",
            quantity=2, unit_price=10.0, total=20.0
        )
        item_id = self.db.create_invoice_item(item)
        self.assertIsNotNone(item_id)

    def test_get_invoice_items(self):
        """Test retrieving items for an invoice."""
        client_id = self._create_test_client()
        inv_id = self.db.create_invoice(Invoice(
            invoice_number="INV-006", client_id=client_id,
            issue_date="2024-01-01", due_date="2024-01-31"
        ))
        self.db.create_invoice_item(InvoiceItem(
            invoice_id=inv_id, description="Item 1",
            quantity=1, unit_price=10.0, total=10.0
        ))
        self.db.create_invoice_item(InvoiceItem(
            invoice_id=inv_id, description="Item 2",
            quantity=2, unit_price=20.0, total=40.0
        ))
        items = self.db.get_invoice_items(inv_id)
        self.assertEqual(len(items), 2)

    # ==================== Payment Tests ====================

    def test_create_payment(self):
        """Test creating a payment."""
        client_id = self._create_test_client()
        inv_id = self.db.create_invoice(Invoice(
            invoice_number="INV-007", client_id=client_id,
            issue_date="2024-01-01", due_date="2024-01-31", total=100.0
        ))
        payment = Payment(invoice_id=inv_id, amount=50.0, method="bank_transfer")
        pay_id = self.db.create_payment(payment)
        self.assertIsNotNone(pay_id)

    def test_get_payments(self):
        """Test retrieving payments for an invoice."""
        client_id = self._create_test_client()
        inv_id = self.db.create_invoice(Invoice(
            invoice_number="INV-008", client_id=client_id,
            issue_date="2024-01-01", due_date="2024-01-31", total=100.0
        ))
        self.db.create_payment(Payment(invoice_id=inv_id, amount=30.0))
        self.db.create_payment(Payment(invoice_id=inv_id, amount=70.0))
        payments = self.db.get_payments(inv_id)
        self.assertEqual(len(payments), 2)

    def test_get_total_paid(self):
        """Test calculating total paid for an invoice."""
        client_id = self._create_test_client()
        inv_id = self.db.create_invoice(Invoice(
            invoice_number="INV-009", client_id=client_id,
            issue_date="2024-01-01", due_date="2024-01-31", total=100.0
        ))
        self.db.create_payment(Payment(invoice_id=inv_id, amount=30.0))
        self.db.create_payment(Payment(invoice_id=inv_id, amount=20.0))
        total = self.db.get_total_paid(inv_id)
        self.assertEqual(total, 50.0)

    # ==================== Stats Tests ====================

    def test_get_dashboard_stats(self):
        """Test getting dashboard statistics."""
        stats = self.db.get_dashboard_stats()
        self.assertIn("total_revenue", stats)
        self.assertIn("outstanding", stats)
        self.assertIn("total_clients", stats)
        self.assertEqual(stats["total_revenue"], 0)
        self.assertEqual(stats["total_clients"], 0)

    def test_get_outstanding_total(self):
        """Test getting outstanding total."""
        total = self.db.get_outstanding_total()
        self.assertEqual(total, 0.0)

    # ==================== Import/Export Tests ====================

    def test_export_all(self):
        """Test exporting all data."""
        data = self.db.export_all()
        self.assertIn("clients", data)
        self.assertIn("invoices", data)
        self.assertIn("invoice_items", data)
        self.assertIn("payments", data)

    def test_import_data(self):
        """Test importing data."""
        import_data = {
            "clients": [
                {"name": "Imported Client", "email": "import@test.com"}
            ],
            "invoices": [
                {
                    "invoice_number": "IMP-001",
                    "client_id": 1,
                    "status": "draft",
                    "issue_date": "2024-01-01",
                    "due_date": "2024-01-31",
                    "currency": "USD",
                }
            ],
            "invoice_items": [],
            "payments": [],
        }
        self.db.import_data(import_data)
        clients = self.db.get_all_clients()
        self.assertEqual(len(clients), 1)
        self.assertEqual(clients[0].name, "Imported Client")


if __name__ == "__main__":
    unittest.main()

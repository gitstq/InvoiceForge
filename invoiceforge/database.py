"""
InvoiceForge - SQLite Database Layer

Provides full CRUD operations for all models using only Python's sqlite3 module.
Auto-creates tables on initialization. Supports configurable database path.
"""

import sqlite3
import os
from datetime import datetime
from typing import List, Optional, Dict, Any, Tuple

from .models import (
    Client, Invoice, InvoiceItem, Payment, Organization, InvoiceTemplate,
    InvoiceStatus, PaymentMethod
)


class Database:
    """SQLite database manager for InvoiceForge.

    Handles all database operations including table creation,
    CRUD for all models, and various query methods.

    Args:
        db_path: Path to the SQLite database file.
            If None, uses the default from config.
    """

    def __init__(self, db_path: Optional[str] = None):
        """Initialize the database connection and create tables.

        Args:
            db_path: Path to the SQLite database file.
        """
        if db_path is None:
            from .config import Config
            cfg = Config()
            db_path = cfg.get_database_path()

        # Ensure the directory exists
        db_dir = os.path.dirname(db_path)
        if db_dir:
            os.makedirs(db_dir, exist_ok=True)

        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA journal_mode=WAL")
        self.conn.execute("PRAGMA foreign_keys=ON")
        self._create_tables()

    def _create_tables(self) -> None:
        """Create all database tables if they don't exist."""
        cursor = self.conn.cursor()

        cursor.executescript("""
            CREATE TABLE IF NOT EXISTS organization (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL DEFAULT '',
                email TEXT DEFAULT '',
                phone TEXT DEFAULT '',
                address TEXT DEFAULT '',
                city TEXT DEFAULT '',
                country TEXT DEFAULT '',
                tax_id TEXT DEFAULT '',
                logo_path TEXT DEFAULT '',
                payment_info TEXT DEFAULT ''
            );

            CREATE TABLE IF NOT EXISTS clients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT DEFAULT '',
                phone TEXT DEFAULT '',
                address TEXT DEFAULT '',
                city TEXT DEFAULT '',
                country TEXT DEFAULT '',
                tax_id TEXT DEFAULT '',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS invoices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                invoice_number TEXT NOT NULL UNIQUE,
                client_id INTEGER NOT NULL,
                status TEXT NOT NULL DEFAULT 'draft',
                issue_date TEXT NOT NULL,
                due_date TEXT NOT NULL,
                currency TEXT NOT NULL DEFAULT 'USD',
                notes TEXT DEFAULT '',
                subtotal REAL NOT NULL DEFAULT 0,
                tax_total REAL NOT NULL DEFAULT 0,
                discount_total REAL NOT NULL DEFAULT 0,
                total REAL NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY (client_id) REFERENCES clients(id)
            );

            CREATE TABLE IF NOT EXISTS invoice_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                invoice_id INTEGER NOT NULL,
                description TEXT NOT NULL,
                quantity REAL NOT NULL DEFAULT 1,
                unit_price REAL NOT NULL DEFAULT 0,
                tax_rate REAL NOT NULL DEFAULT 0,
                discount REAL NOT NULL DEFAULT 0,
                total REAL NOT NULL DEFAULT 0,
                FOREIGN KEY (invoice_id) REFERENCES invoices(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS payments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                invoice_id INTEGER NOT NULL,
                amount REAL NOT NULL DEFAULT 0,
                method TEXT NOT NULL DEFAULT 'bank_transfer',
                reference TEXT DEFAULT '',
                paid_at TEXT NOT NULL,
                FOREIGN KEY (invoice_id) REFERENCES invoices(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS invoice_templates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL DEFAULT 'Default',
                primary_color TEXT NOT NULL DEFAULT '#1a73e8',
                secondary_color TEXT NOT NULL DEFAULT '#f8f9fa',
                font_size INTEGER NOT NULL DEFAULT 10,
                show_logo INTEGER NOT NULL DEFAULT 1,
                show_payment_info INTEGER NOT NULL DEFAULT 1,
                show_tax_id INTEGER NOT NULL DEFAULT 1,
                show_status INTEGER NOT NULL DEFAULT 0,
                footer_text TEXT DEFAULT 'Thank you for your business!'
            );
        """)

        # Migration: add show_status column if missing
        try:
            cursor.execute("ALTER TABLE invoice_templates ADD COLUMN show_status INTEGER NOT NULL DEFAULT 0")
        except Exception:
            pass  # Column already exists

        self.conn.commit()

    def close(self) -> None:
        """Close the database connection."""
        self.conn.close()

    def _now(self) -> str:
        """Get current timestamp in ISO format.

        Returns:
            Current UTC timestamp string.
        """
        return datetime.utcnow().isoformat()

    # ==================== Organization ====================

    def get_organization(self) -> Optional[Organization]:
        """Get the organization record. Creates a default one if none exists.

        Returns:
            Organization object.
        """
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM organization LIMIT 1")
        row = cursor.fetchone()

        if row is None:
            # Create default organization
            org = Organization()
            org.id = self.create_organization(org)
            return org

        return Organization(**dict(row))

    def create_organization(self, org: Organization) -> int:
        """Create or update the organization record.

        Args:
            org: Organization object to save.

        Returns:
            The organization's ID.
        """
        cursor = self.conn.cursor()
        # Delete existing and insert new (only one org record)
        cursor.execute("DELETE FROM organization")
        cursor.execute(
            """INSERT INTO organization
               (name, email, phone, address, city, country, tax_id, logo_path, payment_info)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (org.name, org.email, org.phone, org.address,
             org.city, org.country, org.tax_id, org.logo_path, org.payment_info)
        )
        self.conn.commit()
        return cursor.lastrowid

    def update_organization(self, org: Organization) -> bool:
        """Update the organization record.

        Args:
            org: Organization object with updated values.

        Returns:
            True if updated successfully.
        """
        cursor = self.conn.cursor()
        cursor.execute(
            """UPDATE organization SET
               name=?, email=?, phone=?, address=?, city=?, country=?,
               tax_id=?, logo_path=?, payment_info=?
               WHERE id=?""",
            (org.name, org.email, org.phone, org.address,
             org.city, org.country, org.tax_id, org.logo_path,
             org.payment_info, org.id)
        )
        self.conn.commit()
        return cursor.rowcount > 0

    # ==================== Clients ====================

    def create_client(self, client: Client) -> int:
        """Create a new client.

        Args:
            client: Client object to create.

        Returns:
            The new client's ID.
        """
        now = self._now()
        cursor = self.conn.cursor()
        cursor.execute(
            """INSERT INTO clients
               (name, email, phone, address, city, country, tax_id, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (client.name, client.email, client.phone, client.address,
             client.city, client.country, client.tax_id, now, now)
        )
        self.conn.commit()
        return cursor.lastrowid

    def get_client(self, client_id: int) -> Optional[Client]:
        """Get a client by ID.

        Args:
            client_id: The client's ID.

        Returns:
            Client object, or None if not found.
        """
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM clients WHERE id=?", (client_id,))
        row = cursor.fetchone()
        if row is None:
            return None
        return Client(**dict(row))

    def get_all_clients(self) -> List[Client]:
        """Get all clients.

        Returns:
            List of Client objects.
        """
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM clients ORDER BY name")
        return [Client(**dict(row)) for row in cursor.fetchall()]

    def update_client(self, client: Client) -> bool:
        """Update an existing client.

        Args:
            client: Client object with updated values.

        Returns:
            True if updated successfully.
        """
        now = self._now()
        cursor = self.conn.cursor()
        cursor.execute(
            """UPDATE clients SET
               name=?, email=?, phone=?, address=?, city=?, country=?,
               tax_id=?, updated_at=?
               WHERE id=?""",
            (client.name, client.email, client.phone, client.address,
             client.city, client.country, client.tax_id, now, client.id)
        )
        self.conn.commit()
        return cursor.rowcount > 0

    def delete_client(self, client_id: int) -> bool:
        """Delete a client.

        Args:
            client_id: The client's ID.

        Returns:
            True if deleted successfully.
        """
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM clients WHERE id=?", (client_id,))
        self.conn.commit()
        return cursor.rowcount > 0

    def search_clients(self, query: str) -> List[Client]:
        """Search clients by name, email, or city.

        Args:
            query: Search string.

        Returns:
            List of matching Client objects.
        """
        cursor = self.conn.cursor()
        pattern = f"%{query}%"
        cursor.execute(
            """SELECT * FROM clients
               WHERE name LIKE ? OR email LIKE ? OR city LIKE ?
               ORDER BY name""",
            (pattern, pattern, pattern)
        )
        return [Client(**dict(row)) for row in cursor.fetchall()]

    # ==================== Invoices ====================

    def create_invoice(self, invoice: Invoice) -> int:
        """Create a new invoice.

        Args:
            invoice: Invoice object to create.

        Returns:
            The new invoice's ID.
        """
        now = self._now()
        cursor = self.conn.cursor()
        cursor.execute(
            """INSERT INTO invoices
               (invoice_number, client_id, status, issue_date, due_date,
                currency, notes, subtotal, tax_total, discount_total, total,
                created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (invoice.invoice_number, invoice.client_id, invoice.status,
             invoice.issue_date, invoice.due_date, invoice.currency,
             invoice.notes, invoice.subtotal, invoice.tax_total,
             invoice.discount_total, invoice.total, now, now)
        )
        self.conn.commit()
        return cursor.lastrowid

    def get_invoice(self, invoice_id: int) -> Optional[Invoice]:
        """Get an invoice by ID.

        Args:
            invoice_id: The invoice's ID.

        Returns:
            Invoice object, or None if not found.
        """
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM invoices WHERE id=?", (invoice_id,))
        row = cursor.fetchone()
        if row is None:
            return None
        return Invoice(**dict(row))

    def get_invoice_by_number(self, invoice_number: str) -> Optional[Invoice]:
        """Get an invoice by its invoice number.

        Args:
            invoice_number: The invoice number string.

        Returns:
            Invoice object, or None if not found.
        """
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT * FROM invoices WHERE invoice_number=?", (invoice_number,)
        )
        row = cursor.fetchone()
        if row is None:
            return None
        return Invoice(**dict(row))

    def get_all_invoices(self) -> List[Invoice]:
        """Get all invoices ordered by creation date (newest first).

        Returns:
            List of Invoice objects.
        """
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM invoices ORDER BY created_at DESC")
        return [Invoice(**dict(row)) for row in cursor.fetchall()]

    def get_invoices_by_status(self, status: str) -> List[Invoice]:
        """Get invoices filtered by status.

        Args:
            status: Invoice status string.

        Returns:
            List of Invoice objects with the given status.
        """
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT * FROM invoices WHERE status=? ORDER BY created_at DESC",
            (status,)
        )
        return [Invoice(**dict(row)) for row in cursor.fetchall()]

    def get_invoices_by_client(self, client_id: int) -> List[Invoice]:
        """Get all invoices for a specific client.

        Args:
            client_id: The client's ID.

        Returns:
            List of Invoice objects.
        """
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT * FROM invoices WHERE client_id=? ORDER BY created_at DESC",
            (client_id,)
        )
        return [Invoice(**dict(row)) for row in cursor.fetchall()]

    def get_overdue_invoices(self) -> List[Invoice]:
        """Get all overdue invoices.

        An invoice is overdue if its status is 'sent' and the due date has passed.

        Returns:
            List of overdue Invoice objects.
        """
        today = datetime.utcnow().date().isoformat()
        cursor = self.conn.cursor()
        cursor.execute(
            """SELECT * FROM invoices
               WHERE status='sent' AND due_date < ?
               ORDER BY due_date ASC""",
            (today,)
        )
        return [Invoice(**dict(row)) for row in cursor.fetchall()]

    def update_invoice(self, invoice: Invoice) -> bool:
        """Update an existing invoice.

        Args:
            invoice: Invoice object with updated values.

        Returns:
            True if updated successfully.
        """
        now = self._now()
        cursor = self.conn.cursor()
        cursor.execute(
            """UPDATE invoices SET
               invoice_number=?, client_id=?, status=?, issue_date=?, due_date=?,
               currency=?, notes=?, subtotal=?, tax_total=?, discount_total=?,
               total=?, updated_at=?
               WHERE id=?""",
            (invoice.invoice_number, invoice.client_id, invoice.status,
             invoice.issue_date, invoice.due_date, invoice.currency,
             invoice.notes, invoice.subtotal, invoice.tax_total,
             invoice.discount_total, invoice.total, now, invoice.id)
        )
        self.conn.commit()
        return cursor.rowcount > 0

    def delete_invoice(self, invoice_id: int) -> bool:
        """Delete an invoice and its items and payments.

        Args:
            invoice_id: The invoice's ID.

        Returns:
            True if deleted successfully.
        """
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM invoice_items WHERE invoice_id=?", (invoice_id,))
        cursor.execute("DELETE FROM payments WHERE invoice_id=?", (invoice_id,))
        cursor.execute("DELETE FROM invoices WHERE id=?", (invoice_id,))
        self.conn.commit()
        return cursor.rowcount > 0

    def get_next_invoice_number(self) -> str:
        """Generate the next sequential invoice number based on date + sequence.

        Returns:
            A string like "20260708-001", "20260708-002", etc.
        """
        from datetime import date
        today = date.today().strftime("%Y%m%d")

        cursor = self.conn.cursor()
        # Find invoices created today (by invoice_number prefix)
        cursor.execute(
            "SELECT invoice_number FROM invoices "
            "WHERE invoice_number LIKE ? ORDER BY id DESC LIMIT 1",
            (f"{today}-%",)
        )
        row = cursor.fetchone()

        if row is None:
            return f"{today}-001"

        last_number = row["invoice_number"]
        parts = last_number.split("-")
        if len(parts) == 2 and parts[-1].isdigit():
            next_num = int(parts[-1]) + 1
            return f"{today}-{next_num:03d}"
        else:
            return f"{today}-001"

    def mark_overdue_invoices(self) -> int:
        """Mark sent invoices as overdue if their due date has passed.

        Returns:
            Number of invoices marked as overdue.
        """
        today = datetime.utcnow().date().isoformat()
        cursor = self.conn.cursor()
        cursor.execute(
            """UPDATE invoices SET status='overdue', updated_at=?
               WHERE status='sent' AND due_date < ?""",
            (self._now(), today)
        )
        self.conn.commit()
        return cursor.rowcount

    # ==================== Invoice Items ====================

    def create_invoice_item(self, item: InvoiceItem) -> int:
        """Create a new invoice item.

        Args:
            item: InvoiceItem object to create.

        Returns:
            The new item's ID.
        """
        cursor = self.conn.cursor()
        cursor.execute(
            """INSERT INTO invoice_items
               (invoice_id, description, quantity, unit_price, tax_rate, discount, total)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (item.invoice_id, item.description, item.quantity,
             item.unit_price, item.tax_rate, item.discount, item.total)
        )
        self.conn.commit()
        return cursor.lastrowid

    def get_invoice_items(self, invoice_id: int) -> List[InvoiceItem]:
        """Get all items for an invoice.

        Args:
            invoice_id: The invoice's ID.

        Returns:
            List of InvoiceItem objects.
        """
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT * FROM invoice_items WHERE invoice_id=? ORDER BY id",
            (invoice_id,)
        )
        return [InvoiceItem(**dict(row)) for row in cursor.fetchall()]

    def update_invoice_item(self, item: InvoiceItem) -> bool:
        """Update an existing invoice item.

        Args:
            item: InvoiceItem object with updated values.

        Returns:
            True if updated successfully.
        """
        cursor = self.conn.cursor()
        cursor.execute(
            """UPDATE invoice_items SET
               description=?, quantity=?, unit_price=?, tax_rate=?, discount=?, total=?
               WHERE id=?""",
            (item.description, item.quantity, item.unit_price,
             item.tax_rate, item.discount, item.total, item.id)
        )
        self.conn.commit()
        return cursor.rowcount > 0

    def delete_invoice_item(self, item_id: int) -> bool:
        """Delete an invoice item.

        Args:
            item_id: The item's ID.

        Returns:
            True if deleted successfully.
        """
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM invoice_items WHERE id=?", (item_id,))
        self.conn.commit()
        return cursor.rowcount > 0

    def delete_invoice_items(self, invoice_id: int) -> int:
        """Delete all items for an invoice.

        Args:
            invoice_id: The invoice's ID.

        Returns:
            Number of items deleted.
        """
        cursor = self.conn.cursor()
        cursor.execute(
            "DELETE FROM invoice_items WHERE invoice_id=?", (invoice_id,)
        )
        self.conn.commit()
        return cursor.rowcount

    # ==================== Payments ====================

    def create_payment(self, payment: Payment) -> int:
        """Record a payment for an invoice.

        Args:
            payment: Payment object to create.

        Returns:
            The new payment's ID.
        """
        cursor = self.conn.cursor()
        cursor.execute(
            """INSERT INTO payments
               (invoice_id, amount, method, reference, paid_at)
               VALUES (?, ?, ?, ?, ?)""",
            (payment.invoice_id, payment.amount, payment.method,
             payment.reference, payment.paid_at or self._now())
        )
        self.conn.commit()
        return cursor.lastrowid

    def get_payments(self, invoice_id: int) -> List[Payment]:
        """Get all payments for an invoice.

        Args:
            invoice_id: The invoice's ID.

        Returns:
            List of Payment objects.
        """
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT * FROM payments WHERE invoice_id=? ORDER BY paid_at DESC",
            (invoice_id,)
        )
        return [Payment(**dict(row)) for row in cursor.fetchall()]

    def get_all_payments(self) -> List[Payment]:
        """Get all payments.

        Returns:
            List of all Payment objects.
        """
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM payments ORDER BY paid_at DESC")
        return [Payment(**dict(row)) for row in cursor.fetchall()]

    def delete_payment(self, payment_id: int) -> bool:
        """Delete a payment record.

        Args:
            payment_id: The payment's ID.

        Returns:
            True if deleted successfully.
        """
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM payments WHERE id=?", (payment_id,))
        self.conn.commit()
        return cursor.rowcount > 0

    def get_total_paid(self, invoice_id: int) -> float:
        """Get the total amount paid for an invoice.

        Args:
            invoice_id: The invoice's ID.

        Returns:
            Sum of all payment amounts.
        """
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT COALESCE(SUM(amount), 0) as total FROM payments WHERE invoice_id=?",
            (invoice_id,)
        )
        row = cursor.fetchone()
        return row["total"] if row else 0.0

    # ==================== Invoice Templates ====================

    def create_template(self, template: InvoiceTemplate) -> int:
        """Create a new invoice template.

        Args:
            template: InvoiceTemplate object to create.

        Returns:
            The new template's ID.
        """
        cursor = self.conn.cursor()
        cursor.execute(
            """INSERT INTO invoice_templates
               (name, primary_color, secondary_color, font_size,
                show_logo, show_payment_info, show_tax_id, show_status, footer_text)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (template.name, template.primary_color, template.secondary_color,
             template.font_size, int(template.show_logo),
             int(template.show_payment_info), int(template.show_tax_id),
             int(template.show_status), template.footer_text)
        )
        self.conn.commit()
        return cursor.lastrowid

    def update_template(self, template: InvoiceTemplate) -> bool:
        """Update an existing invoice template.

        Args:
            template: InvoiceTemplate object with updated fields.

        Returns:
            True if updated, False if not found.
        """
        cursor = self.conn.cursor()
        cursor.execute(
            """UPDATE invoice_templates SET
               name=?, primary_color=?, secondary_color=?, font_size=?,
               show_logo=?, show_payment_info=?, show_tax_id=?, show_status=?, footer_text=?
               WHERE id=?""",
            (template.name, template.primary_color, template.secondary_color,
             template.font_size, int(template.show_logo),
             int(template.show_payment_info), int(template.show_tax_id),
             int(template.show_status), template.footer_text, template.id)
        )
        self.conn.commit()
        return cursor.rowcount > 0

    def delete_template(self, template_id: int) -> bool:
        """Delete an invoice template.

        Args:
            template_id: ID of the template to delete.

        Returns:
            True if deleted, False if not found.
        """
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM invoice_templates WHERE id=?", (template_id,))
        self.conn.commit()
        return cursor.rowcount > 0

    def get_template(self, template_id: int) -> Optional[InvoiceTemplate]:
        """Get a template by ID."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM invoice_templates WHERE id=?", (template_id,))
        row = cursor.fetchone()
        if row is None:
            return None
        data = dict(row)
        data["show_logo"] = bool(data["show_logo"])
        data["show_payment_info"] = bool(data["show_payment_info"])
        data["show_tax_id"] = bool(data["show_tax_id"])
        data["show_status"] = bool(data.get("show_status", 0))
        return InvoiceTemplate(**{k: v for k, v in data.items() if k in InvoiceTemplate.__dataclass_fields__})

    def get_default_template(self) -> InvoiceTemplate:
        """Get the default template, creating one if needed."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM invoice_templates LIMIT 1")
        row = cursor.fetchone()
        if row is None:
            template = InvoiceTemplate()
            template.id = self.create_template(template)
            return template
        data = dict(row)
        data["show_logo"] = bool(data["show_logo"])
        data["show_payment_info"] = bool(data["show_payment_info"])
        data["show_tax_id"] = bool(data["show_tax_id"])
        data["show_status"] = bool(data.get("show_status", 0))
        return InvoiceTemplate(**{k: v for k, v in data.items() if k in InvoiceTemplate.__dataclass_fields__})

    def get_all_templates(self) -> List[InvoiceTemplate]:
        """Get all invoice templates."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM invoice_templates ORDER BY id")
        templates = []
        for row in cursor.fetchall():
            data = dict(row)
            data["show_logo"] = bool(data["show_logo"])
            data["show_payment_info"] = bool(data["show_payment_info"])
            data["show_tax_id"] = bool(data["show_tax_id"])
            data["show_status"] = bool(data.get("show_status", 0))
            templates.append(InvoiceTemplate(**{k: v for k, v in data.items() if k in InvoiceTemplate.__dataclass_fields__}))
        return templates

    # ==================== Revenue Queries ====================

    def get_revenue_by_period(self, start_date: str, end_date: str) -> float:
        """Get total revenue for paid invoices within a date range.

        Args:
            start_date: Start date in ISO format (inclusive).
            end_date: End date in ISO format (inclusive).

        Returns:
            Total revenue amount.
        """
        cursor = self.conn.cursor()
        cursor.execute(
            """SELECT COALESCE(SUM(total), 0) as total
               FROM invoices
               WHERE status='paid' AND issue_date >= ? AND issue_date <= ?""",
            (start_date, end_date)
        )
        row = cursor.fetchone()
        return row["total"] if row else 0.0

    def get_outstanding_total(self) -> float:
        """Get total outstanding amount (unpaid invoices).

        Returns:
            Sum of totals for all sent and overdue invoices.
        """
        cursor = self.conn.cursor()
        cursor.execute(
            """SELECT COALESCE(SUM(total), 0) as total
               FROM invoices
               WHERE status IN ('sent', 'overdue', 'draft')"""
        )
        row = cursor.fetchone()
        return row["total"] if row else 0.0

    def get_overdue_total(self) -> float:
        """Get total overdue amount.

        Returns:
            Sum of totals for all overdue invoices.
        """
        cursor = self.conn.cursor()
        cursor.execute(
            """SELECT COALESCE(SUM(total), 0) as total
               FROM invoices
               WHERE status='overdue'"""
        )
        row = cursor.fetchone()
        return row["total"] if row else 0.0

    def get_monthly_revenue(self, year: Optional[int] = None) -> List[Dict[str, Any]]:
        """Get monthly revenue breakdown for a given year.

        Args:
            year: Year to query. If None, uses current year.

        Returns:
            List of dicts with keys: month, revenue.
        """
        if year is None:
            year = datetime.utcnow().year

        cursor = self.conn.cursor()
        cursor.execute(
            """SELECT strftime('%m', issue_date) as month,
                      COALESCE(SUM(total), 0) as revenue
               FROM invoices
               WHERE status='paid' AND strftime('%Y', issue_date)=?
               GROUP BY month
               ORDER BY month""",
            (str(year),)
        )
        return [{"month": int(row["month"]), "revenue": row["revenue"]}
                for row in cursor.fetchall()]

    def get_client_revenue(self) -> List[Dict[str, Any]]:
        """Get revenue breakdown by client.

        Returns:
            List of dicts with keys: client_id, client_name, total_revenue.
        """
        cursor = self.conn.cursor()
        cursor.execute(
            """SELECT c.id as client_id, c.name as client_name,
                      COALESCE(SUM(i.total), 0) as total_revenue
               FROM clients c
               LEFT JOIN invoices i ON c.id = i.client_id AND i.status='paid'
               GROUP BY c.id
               ORDER BY total_revenue DESC"""
        )
        return [dict(row) for row in cursor.fetchall()]

    def get_dashboard_stats(self) -> Dict[str, Any]:
        """Get overview statistics for the dashboard.

        Returns:
            Dictionary with keys: total_revenue, outstanding, overdue,
            total_clients, total_invoices, paid_invoices, draft_invoices.
        """
        cursor = self.conn.cursor()

        # Total revenue (paid invoices)
        cursor.execute(
            "SELECT COALESCE(SUM(total), 0) as val FROM invoices WHERE status='paid'"
        )
        total_revenue = cursor.fetchone()["val"]

        # Outstanding
        cursor.execute(
            "SELECT COALESCE(SUM(total), 0) as val FROM invoices WHERE status IN ('sent', 'overdue', 'draft')"
        )
        outstanding = cursor.fetchone()["val"]

        # Overdue
        cursor.execute(
            "SELECT COALESCE(SUM(total), 0) as val FROM invoices WHERE status='overdue'"
        )
        overdue = cursor.fetchone()["val"]

        # Counts
        cursor.execute("SELECT COUNT(*) as val FROM clients")
        total_clients = cursor.fetchone()["val"]

        cursor.execute("SELECT COUNT(*) as val FROM invoices")
        total_invoices = cursor.fetchone()["val"]

        cursor.execute("SELECT COUNT(*) as val FROM invoices WHERE status='paid'")
        paid_invoices = cursor.fetchone()["val"]

        cursor.execute("SELECT COUNT(*) as val FROM invoices WHERE status='draft'")
        draft_invoices = cursor.fetchone()["val"]

        cursor.execute("SELECT COUNT(*) as val FROM invoices WHERE status='overdue'")
        overdue_invoices = cursor.fetchone()["val"]

        return {
            "total_revenue": total_revenue,
            "outstanding": outstanding,
            "overdue": overdue,
            "total_clients": total_clients,
            "total_invoices": total_invoices,
            "paid_invoices": paid_invoices,
            "draft_invoices": draft_invoices,
            "overdue_invoices": overdue_invoices,
        }

    # ==================== Import/Export Helpers ====================

    def export_all(self) -> Dict[str, Any]:
        """Export all data as a dictionary.

        Returns:
            Dictionary with all database data.
        """
        return {
            "organization": self.get_organization().to_dict() if self.get_organization() else None,
            "clients": [c.to_dict() for c in self.get_all_clients()],
            "invoices": [i.to_dict() for i in self.get_all_invoices()],
            "invoice_items": [
                item.to_dict()
                for inv in self.get_all_invoices()
                for item in self.get_invoice_items(inv.id)
            ],
            "payments": [
                p.to_dict()
                for inv in self.get_all_invoices()
                for p in self.get_payments(inv.id)
            ],
        }

    def import_data(self, data: Dict[str, Any]) -> None:
        """Import data from a dictionary.

        Clears existing data and imports the provided data.

        Args:
            data: Dictionary with 'clients', 'invoices', 'invoice_items', 'payments' keys.
        """
        # Clear existing data
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM payments")
        cursor.execute("DELETE FROM invoice_items")
        cursor.execute("DELETE FROM invoices")
        cursor.execute("DELETE FROM clients")
        cursor.execute("DELETE FROM organization")

        # Import organization
        if "organization" in data and data["organization"]:
            org = Organization.from_dict(data["organization"])
            self.create_organization(org)

        # Import clients
        client_id_map = {}  # old_id -> new_id
        for client_data in data.get("clients", []):
            client = Client.from_dict(client_data)
            old_id = client.id
            client.id = None
            new_id = self.create_client(client)
            if old_id is not None:
                client_id_map[old_id] = new_id

        # Import invoices
        invoice_id_map = {}
        for inv_data in data.get("invoices", []):
            inv = Invoice.from_dict(inv_data)
            old_id = inv.id
            inv.id = None
            # Map old client_id to new
            if inv.client_id is not None and inv.client_id in client_id_map:
                inv.client_id = client_id_map[inv.client_id]
            new_id = self.create_invoice(inv)
            if old_id is not None:
                invoice_id_map[old_id] = new_id

        # Import invoice items
        for item_data in data.get("invoice_items", []):
            item = InvoiceItem.from_dict(item_data)
            item.id = None
            if item.invoice_id is not None and item.invoice_id in invoice_id_map:
                item.invoice_id = invoice_id_map[item.invoice_id]
            self.create_invoice_item(item)

        # Import payments
        for pay_data in data.get("payments", []):
            pay = Payment.from_dict(pay_data)
            pay.id = None
            if pay.invoice_id is not None and pay.invoice_id in invoice_id_map:
                pay.invoice_id = invoice_id_map[pay.invoice_id]
            self.create_payment(pay)

        self.conn.commit()

"""
InvoiceForge - Data Exporters

Export invoices and clients to JSON and CSV formats.
Uses only Python standard library (json, csv, io).
"""

import json
import csv
import io
from typing import List, Optional

from .models import Invoice, InvoiceItem, Client, Payment
from .database import Database


def export_invoices_to_json(db: Database, filepath: Optional[str] = None) -> str:
    """Export all invoices with items and payments to JSON.

    Args:
        db: Database instance.
        filepath: Output file path. If None, returns JSON string.

    Returns:
        JSON string if filepath is None, otherwise the filepath.
    """
    data = db.export_all()

    json_str = json.dumps(data, indent=2, ensure_ascii=False, default=str)

    if filepath:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(json_str)
        return filepath

    return json_str


def export_invoices_to_csv(db: Database, filepath: str,
                           status: Optional[str] = None) -> str:
    """Export invoices to CSV format.

    Args:
        db: Database instance.
        filepath: Output file path.
        status: Optional status filter.

    Returns:
        The output filepath.
    """
    if status:
        invoices = db.get_invoices_by_status(status)
    else:
        invoices = db.get_all_invoices()

    with open(filepath, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "ID", "Invoice Number", "Client ID", "Status",
            "Issue Date", "Due Date", "Currency",
            "Subtotal", "Tax Total", "Discount Total", "Total",
            "Created At", "Updated At"
        ])

        for inv in invoices:
            writer.writerow([
                inv.id,
                inv.invoice_number,
                inv.client_id,
                inv.status,
                inv.issue_date,
                inv.due_date,
                inv.currency,
                inv.subtotal,
                inv.tax_total,
                inv.discount_total,
                inv.total,
                inv.created_at,
                inv.updated_at,
            ])

    return filepath


def export_clients_to_csv(db: Database, filepath: str) -> str:
    """Export clients to CSV format.

    Args:
        db: Database instance.
        filepath: Output file path.

    Returns:
        The output filepath.
    """
    clients = db.get_all_clients()

    with open(filepath, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "ID", "Name", "Email", "Phone",
            "Address", "City", "Country", "Tax ID",
            "Created At", "Updated At"
        ])

        for client in clients:
            writer.writerow([
                client.id,
                client.name,
                client.email,
                client.phone,
                client.address,
                client.city,
                client.country,
                client.tax_id,
                client.created_at,
                client.updated_at,
            ])

    return filepath


def export_invoice_detail_csv(db: Database, invoice_id: int, filepath: str) -> str:
    """Export a single invoice with its items to CSV.

    Args:
        db: Database instance.
        invoice_id: The invoice ID to export.
        filepath: Output file path.

    Returns:
        The output filepath.
    """
    invoice = db.get_invoice(invoice_id)
    if invoice is None:
        raise ValueError(f"Invoice {invoice_id} not found")

    items = db.get_invoice_items(invoice_id)
    payments = db.get_payments(invoice_id)

    with open(filepath, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)

        # Invoice header
        writer.writerow(["Invoice", invoice.invoice_number])
        writer.writerow(["Status", invoice.status])
        writer.writerow(["Issue Date", invoice.issue_date])
        writer.writerow(["Due Date", invoice.due_date])
        writer.writerow(["Currency", invoice.currency])
        writer.writerow([])

        # Items
        writer.writerow(["Items"])
        writer.writerow(["Description", "Quantity", "Unit Price", "Tax Rate", "Discount", "Total"])
        for item in items:
            writer.writerow([
                item.description,
                item.quantity,
                item.unit_price,
                item.tax_rate,
                item.discount,
                item.total,
            ])
        writer.writerow([])

        # Totals
        writer.writerow(["Subtotal", invoice.subtotal])
        writer.writerow(["Tax Total", invoice.tax_total])
        writer.writerow(["Discount Total", invoice.discount_total])
        writer.writerow(["Grand Total", invoice.total])
        writer.writerow([])

        # Payments
        if payments:
            writer.writerow(["Payments"])
            writer.writerow(["Amount", "Method", "Reference", "Paid At"])
            for pay in payments:
                writer.writerow([
                    pay.amount,
                    pay.method,
                    pay.reference,
                    pay.paid_at,
                ])

    return filepath


def import_from_json(db: Database, filepath: str) -> None:
    """Import data from a JSON file.

    Args:
        db: Database instance.
        filepath: Path to the JSON file to import.
    """
    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)

    db.import_data(data)

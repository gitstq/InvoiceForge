"""
InvoiceForge - CLI Argument Parsing and Commands

Provides command-line interface for all InvoiceForge operations.
Uses only Python's argparse from the standard library.
"""

import argparse
import sys
import os
from datetime import date, datetime
from typing import Optional

from .config import Config
from .database import Database
from .models import (
    Client, Invoice, InvoiceItem, Payment, Organization,
    InvoiceStatus, PaymentMethod
)
from .validators import validate_client, validate_invoice
from .stats import StatsEngine
from .exporters import (
    export_invoices_to_json, export_invoices_to_csv,
    export_clients_to_csv, import_from_json
)
from .pdf_generator import save_invoice_pdf
from .currency import format_currency, list_currencies


def create_parser() -> argparse.ArgumentParser:
    """Create the argument parser for the CLI.

    Returns:
        Configured ArgumentParser instance.
    """
    parser = argparse.ArgumentParser(
        prog="invoiceforge",
        description="InvoiceForge - Lightweight invoice and billing management engine",
    )
    parser.add_argument(
        "--version", action="version",
        version=f"InvoiceForge {get_version()}"
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # serve command
    serve_parser = subparsers.add_parser("serve", help="Start the web server")
    serve_parser.add_argument(
        "--host", default=None,
        help="Server host (default: from config or 0.0.0.0)"
    )
    serve_parser.add_argument(
        "--port", type=int, default=None,
        help="Server port (default: from config or 8080)"
    )
    serve_parser.add_argument(
        "--db", default=None,
        help="Database file path"
    )

    # create-invoice command
    inv_parser = subparsers.add_parser("create-invoice", help="Create a new invoice")
    inv_parser.add_argument("--client", required=True, help="Client name or ID")
    inv_parser.add_argument("--currency", default=None, help="Currency code (e.g., USD)")
    inv_parser.add_argument("--issue-date", default=None, help="Issue date (YYYY-MM-DD)")
    inv_parser.add_argument("--due-date", default=None, help="Due date (YYYY-MM-DD)")
    inv_parser.add_argument("--notes", default="", help="Invoice notes")
    inv_parser.add_argument("--items", nargs="+", help="Items as 'description:qty:price:tax_rate'")
    inv_parser.add_argument("--non-interactive", action="store_true", help="Non-interactive mode")

    # list command
    list_parser = subparsers.add_parser("list", help="List invoices or clients")
    list_parser.add_argument(
        "type", choices=["invoices", "clients"],
        help="What to list"
    )
    list_parser.add_argument("--status", default=None, help="Filter by status")
    list_parser.add_argument("--search", default=None, help="Search query")

    # pdf command
    pdf_parser = subparsers.add_parser("pdf", help="Generate PDF for an invoice")
    pdf_parser.add_argument("id", type=int, help="Invoice ID")
    pdf_parser.add_argument("--output", "-o", default=None, help="Output file path")

    # stats command
    stats_parser = subparsers.add_parser("stats", help="Show revenue statistics")
    stats_parser.add_argument("--year", type=int, default=None, help="Year to analyze")

    # export command
    export_parser = subparsers.add_parser("export", help="Export data to JSON or CSV")
    export_parser.add_argument(
        "type", choices=["invoices-json", "invoices-csv", "clients-csv"],
        help="What to export"
    )
    export_parser.add_argument("--output", "-o", required=True, help="Output file path")
    export_parser.add_argument("--status", default=None, help="Filter by status")

    # import command
    import_parser = subparsers.add_parser("import", help="Import data from JSON")
    import_parser.add_argument("file", help="JSON file to import")

    # setup command
    setup_parser = subparsers.add_parser("setup", help="Initial organization setup wizard")

    return parser


def get_version() -> str:
    """Get the current version string.

    Returns:
        Version string.
    """
    return "0.1.0"


def cmd_serve(args) -> None:
    """Handle the 'serve' command - start the web server.

    Args:
        args: Parsed command-line arguments.
    """
    from .api import start_server

    cfg = Config()
    host = args.host or cfg.get_server_host()
    port = args.port or cfg.get_server_port()
    db_path = args.db or cfg.get_database_path()

    start_server(host=host, port=port, db_path=db_path)


def cmd_create_invoice(args) -> None:
    """Handle the 'create-invoice' command.

    Args:
        args: Parsed command-line arguments.
    """
    db = Database()
    cfg = Config()

    # Find or create client
    client = _resolve_client(db, args.client)
    if client is None:
        print(f"Error: Client '{args.client}' not found.")
        print("Use 'invoiceforge list clients' to see available clients.")
        sys.exit(1)

    currency = args.currency or cfg.get_default_currency()
    issue_date = args.issue_date or date.today().isoformat()
    due_date = args.due_date or (date.today().replace(day=date.today().day + 30)).isoformat()

    # Collect items
    items = []
    if args.items:
        for item_str in args.items:
            parts = item_str.split(":")
            desc = parts[0] if len(parts) > 0 else "Item"
            qty = float(parts[1]) if len(parts) > 1 else 1.0
            price = float(parts[2]) if len(parts) > 2 else 0.0
            tax = float(parts[3]) if len(parts) > 3 else cfg.get_default_tax_rate()
            item = InvoiceItem(
                description=desc, quantity=qty,
                unit_price=price, tax_rate=tax
            )
            item.calculate_total()
            items.append(item)
    elif not args.non_interactive:
        # Interactive item collection
        print("\nAdd invoice items (leave description empty to finish):")
        while True:
            desc = input("  Description: ").strip()
            if not desc:
                break
            try:
                qty = float(input("  Quantity: ") or "1")
                price = float(input("  Unit Price: ") or "0")
                tax = float(input("  Tax Rate %: ") or str(cfg.get_default_tax_rate()))
            except ValueError:
                print("  Invalid input, skipping item.")
                continue
            item = InvoiceItem(
                description=desc, quantity=qty,
                unit_price=price, tax_rate=tax
            )
            item.calculate_total()
            items.append(item)

    if not items:
        print("Error: Invoice must have at least one item.")
        sys.exit(1)

    # Calculate totals
    subtotal = sum(i.total for i in items)
    tax_total = sum(round(i.quantity * i.unit_price * i.tax_rate / 100, 2) for i in items)
    total = round(subtotal, 2)

    # Create invoice
    invoice = Invoice(
        invoice_number=db.get_next_invoice_number(),
        client_id=client.id,
        status=InvoiceStatus.DRAFT.value,
        issue_date=issue_date,
        due_date=due_date,
        currency=currency,
        notes=args.notes,
        subtotal=subtotal,
        tax_total=tax_total,
        total=total,
    )

    errors = validate_invoice(invoice, items)
    if errors:
        print("Validation errors:")
        for e in errors:
            print(f"  - {e}")
        sys.exit(1)

    invoice_id = db.create_invoice(invoice)
    invoice.id = invoice_id

    for item in items:
        item.invoice_id = invoice_id
        db.create_invoice_item(item)

    print(f"Invoice created successfully!")
    print(f"  Number: {invoice.invoice_number}")
    print(f"  Client: {client.name}")
    print(f"  Total:  {format_currency(invoice.total, currency)}")
    print(f"  Status: {invoice.status}")

    db.close()


def cmd_list(args) -> None:
    """Handle the 'list' command.

    Args:
        args: Parsed command-line arguments.
    """
    db = Database()

    if args.type == "invoices":
        if args.status:
            invoices = db.get_invoices_by_status(args.status)
        else:
            invoices = db.get_all_invoices()

        if not invoices:
            print("No invoices found.")
        else:
            print(f"{'ID':<6} {'Number':<12} {'Client':<20} {'Status':<10} {'Total':>12} {'Date':<12}")
            print("-" * 75)
            for inv in invoices:
                client = db.get_client(inv.client_id)
                client_name = client.name if client else "Unknown"
                total_str = f"{format_currency(inv.total, inv.currency):>12}"
                print(f"{inv.id:<6} {inv.invoice_number:<12} {client_name:<20} {inv.status:<10} {total_str} {inv.issue_date}")

    elif args.type == "clients":
        if args.search:
            clients = db.search_clients(args.search)
        else:
            clients = db.get_all_clients()

        if not clients:
            print("No clients found.")
        else:
            print(f"{'ID':<6} {'Name':<25} {'Email':<30} {'City':<15} {'Country':<15}")
            print("-" * 95)
            for c in clients:
                print(f"{c.id:<6} {c.name:<25} {c.email:<30} {c.city:<15} {c.country:<15}")

    db.close()


def cmd_pdf(args) -> None:
    """Handle the 'pdf' command - generate PDF for an invoice.

    Args:
        args: Parsed command-line arguments.
    """
    db = Database()

    invoice = db.get_invoice(args.id)
    if invoice is None:
        print(f"Error: Invoice {args.id} not found.")
        sys.exit(1)

    client = db.get_client(invoice.client_id)
    if client is None:
        print(f"Error: Client for invoice {args.id} not found.")
        sys.exit(1)

    org = db.get_organization()
    items = db.get_invoice_items(invoice.id)
    payments = db.get_payments(invoice.id)

    output = args.output or f"{invoice.invoice_number}.pdf"
    save_invoice_pdf(output, invoice, client, org, items, payments=payments)
    print(f"PDF saved to: {output}")
    db.close()


def cmd_stats(args) -> None:
    """Handle the 'stats' command - show revenue statistics.

    Args:
        args: Parsed command-line arguments.
    """
    db = Database()
    stats = StatsEngine(db)

    print("=" * 50)
    print("  InvoiceForge Revenue Statistics")
    print("=" * 50)

    dashboard = stats.get_dashboard_stats()
    print(f"\n  Total Revenue:     {dashboard['total_revenue']:>12.2f}")
    print(f"  Outstanding:       {dashboard['outstanding']:>12.2f}")
    print(f"  Overdue:           {dashboard['overdue']:>12.2f}")
    print(f"  Total Clients:     {dashboard['total_clients']:>12}")
    print(f"  Total Invoices:    {dashboard['total_invoices']:>12}")
    print(f"  Paid Invoices:     {dashboard['paid_invoices']:>12}")
    print(f"  Draft Invoices:    {dashboard['draft_invoices']:>12}")
    print(f"  Overdue Invoices:  {dashboard['overdue_invoices']:>12}")

    # Monthly breakdown
    year = args.year or date.today().year
    print(f"\n  Monthly Revenue ({year}):")
    print(f"  {'Month':<12} {'Revenue':>12}")
    print(f"  {'-' * 25}")
    monthly = stats.get_monthly_revenue(year)
    for m in monthly:
        if m["revenue"] > 0:
            print(f"  {m['month_name']:<12} {m['revenue']:>12.2f}")

    # Top clients
    top = stats.get_top_clients(5)
    if top:
        print(f"\n  Top Clients:")
        for c in top:
            print(f"    {c['client_name']:<25} {c['total_revenue']:>12.2f}")

    db.close()


def cmd_export(args) -> None:
    """Handle the 'export' command.

    Args:
        args: Parsed command-line arguments.
    """
    db = Database()

    try:
        if args.type == "invoices-json":
            export_invoices_to_json(db, args.output)
            print(f"Invoices exported to {args.output}")
        elif args.type == "invoices-csv":
            export_invoices_to_csv(db, args.output, args.status)
            print(f"Invoices exported to {args.output}")
        elif args.type == "clients-csv":
            export_clients_to_csv(db, args.output)
            print(f"Clients exported to {args.output}")
    except Exception as e:
        print(f"Export error: {e}")
        sys.exit(1)

    db.close()


def cmd_import(args) -> None:
    """Handle the 'import' command.

    Args:
        args: Parsed command-line arguments.
    """
    if not os.path.exists(args.file):
        print(f"Error: File '{args.file}' not found.")
        sys.exit(1)

    db = Database()
    try:
        import_from_json(db, args.file)
        print(f"Data imported from {args.file}")
    except Exception as e:
        print(f"Import error: {e}")
        sys.exit(1)
    db.close()


def cmd_setup(args) -> None:
    """Handle the 'setup' command - organization setup wizard.

    Args:
        args: Parsed command-line arguments.
    """
    print("=" * 50)
    print("  InvoiceForge Setup Wizard")
    print("=" * 50)
    print("\nLet's configure your organization.\n")

    org = Organization(
        name=input("  Company/Organization Name: ").strip(),
        email=input("  Email: ").strip(),
        phone=input("  Phone: ").strip(),
        address=input("  Address: ").strip(),
        city=input("  City: ").strip(),
        country=input("  Country: ").strip(),
        tax_id=input("  Tax ID (optional): ").strip(),
        payment_info=input("  Payment Info (bank details, etc.): ").strip(),
    )

    print("\n  Default Settings:")
    default_currency = input("  Default Currency [USD]: ").strip().upper() or "USD"
    default_tax = input("  Default Tax Rate % [0]: ").strip() or "0"
    locale = input("  Locale [en_US]: ").strip() or "en_US"

    # Save configuration
    cfg = Config()
    cfg.set_organization(org.to_dict())
    cfg.set("default_currency", default_currency)
    cfg.set("default_tax_rate", float(default_tax))
    cfg.set("locale", locale)
    cfg.save()

    # Initialize database with organization
    db = Database()
    db.create_organization(org)
    db.close()

    print("\n  Setup complete!")
    print(f"  Config saved to: {cfg.config_path}")
    print(f"  Database: {cfg.get_database_path()}")
    print("\n  You can now run 'invoiceforge serve' to start the web server.")
    print("  Or use 'invoiceforge create-invoice' to create your first invoice.")


def _resolve_client(db: Database, identifier: str) -> Optional[Client]:
    """Resolve a client by name or ID.

    Args:
        db: Database instance.
        identifier: Client name or ID string.

    Returns:
        Client object, or None if not found.
    """
    # Try by ID first
    try:
        client_id = int(identifier)
        return db.get_client(client_id)
    except ValueError:
        pass

    # Try by name
    clients = db.search_clients(identifier)
    if len(clients) == 1:
        return clients[0]
    elif len(clients) > 1:
        print(f"Multiple clients found matching '{identifier}':")
        for c in clients:
            print(f"  [{c.id}] {c.name}")
        return None

    return None


def main(argv: Optional[list] = None) -> None:
    """Main entry point for the CLI.

    Args:
        argv: Command-line arguments (defaults to sys.argv).
    """
    parser = create_parser()
    args = parser.parse_args(argv)

    if args.command is None:
        parser.print_help()
        return

    commands = {
        "serve": cmd_serve,
        "create-invoice": cmd_create_invoice,
        "list": cmd_list,
        "pdf": cmd_pdf,
        "stats": cmd_stats,
        "export": cmd_export,
        "import": cmd_import,
        "setup": cmd_setup,
    }

    handler = commands.get(args.command)
    if handler:
        handler(args)
    else:
        parser.print_help()

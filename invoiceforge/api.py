"""
InvoiceForge - HTTP API Server

Built-in REST API server using only Python's http.server from stdlib.
Provides CRUD endpoints for invoices, clients, payments, and statistics.
"""

import json
import re
import os
from http.server import HTTPServer, BaseHTTPRequestHandler
from typing import Optional, Dict, Any, Tuple
from urllib.parse import urlparse, parse_qs

from .database import Database
from .models import (
    Client, Invoice, InvoiceItem, Payment, Organization,
    InvoiceStatus, PaymentMethod, InvoiceTemplate
)
from .validators import (
    validate_client, validate_invoice, validate_invoice_item,
    validate_currency_code
)
from .stats import StatsEngine
from .pdf_generator import generate_invoice_pdf
from .currency import format_currency


class APIHandler(BaseHTTPRequestHandler):
    """HTTP request handler for the InvoiceForge REST API.

    Handles all API endpoints with JSON request/response format.
    """

    # Database instance (set by the server)
    db: Database = None  # type: ignore
    stats: StatsEngine = None  # type: ignore

    def log_message(self, format, *args):
        """Override to provide cleaner logging."""
        print(f"[API] {args[0]}")

    def _send_json(self, data: Any, status: int = 200) -> None:
        """Send a JSON response.

        Args:
            data: Data to serialize as JSON.
            status: HTTP status code.
        """
        body = json.dumps(data, ensure_ascii=False, default=str).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self._send_cors_headers()
        self.end_headers()
        self.wfile.write(body)

    def _send_error(self, message: str, status: int = 400) -> None:
        """Send a JSON error response.

        Args:
            message: Error message.
            status: HTTP status code.
        """
        self._send_json({"error": message}, status)

    def _send_cors_headers(self) -> None:
        """Send CORS headers for local development."""
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods",
                         "GET, POST, PUT, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers",
                         "Content-Type, Authorization")

    def _read_body(self) -> bytes:
        """Read the request body.

        Returns:
            Raw body bytes.
        """
        content_length = int(self.headers.get("Content-Length", 0))
        return self.rfile.read(content_length)

    def _parse_body(self) -> Dict[str, Any]:
        """Parse JSON request body.

        Returns:
            Parsed JSON dictionary.

        Raises:
            ValueError: If body is not valid JSON.
        """
        body = self._read_body()
        if not body:
            return {}
        return json.loads(body.decode("utf-8"))

    def _route(self, method: str) -> None:
        """Route a request to the appropriate handler.

        Args:
            method: HTTP method (GET, POST, PUT, DELETE).
        """
        parsed = urlparse(self.path)
        path = parsed.path.rstrip("/")
        query = parse_qs(parsed.query)

        # CORS preflight
        if method == "OPTIONS":
            self.send_response(204)
            self._send_cors_headers()
            self.end_headers()
            return

        try:
            # Serve web dashboard for non-API routes
            if path == "" or path == "/":
                self._serve_webapp()
                return

            if path == "/app.js":
                self._serve_webapp_js()
                return

            if not path.startswith("/api/"):
                self._send_error("Not found", 404)
                return

            # API routing
            # Clients
            if path == "/api/clients" and method == "GET":
                self._handle_list_clients(query)
            elif path == "/api/clients" and method == "POST":
                self._handle_create_client()
            elif re.match(r"^/api/clients/(\d+)$", path):
                match = re.match(r"^/api/clients/(\d+)$", path)
                client_id = int(match.group(1))
                if method == "GET":
                    self._handle_get_client(client_id)
                elif method == "PUT":
                    self._handle_update_client(client_id)
                elif method == "DELETE":
                    self._handle_delete_client(client_id)

            # Invoices
            elif path == "/api/invoices" and method == "GET":
                self._handle_list_invoices(query)
            elif path == "/api/invoices" and method == "POST":
                self._handle_create_invoice()

            elif re.match(r"^/api/invoices/(\d+)$", path):
                match = re.match(r"^/api/invoices/(\d+)$", path)
                invoice_id = int(match.group(1))
                if method == "GET":
                    self._handle_get_invoice(invoice_id)
                elif method == "PUT":
                    self._handle_update_invoice(invoice_id)
                elif method == "DELETE":
                    self._handle_delete_invoice(invoice_id)

            elif re.match(r"^/api/invoices/(\d+)/send$", path):
                match = re.match(r"^/api/invoices/(\d+)/send$", path)
                invoice_id = int(match.group(1))
                self._handle_send_invoice(invoice_id)

            elif re.match(r"^/api/invoices/(\d+)/pay$", path):
                match = re.match(r"^/api/invoices/(\d+)/pay$", path)
                invoice_id = int(match.group(1))
                self._handle_pay_invoice(invoice_id)

            elif re.match(r"^/api/invoices/(\d+)/pdf$", path):
                match = re.match(r"^/api/invoices/(\d+)/pdf$", path)
                invoice_id = int(match.group(1))
                self._handle_invoice_pdf(invoice_id)

            # Stats
            elif path == "/api/stats/revenue":
                self._handle_revenue_stats(query)
            elif path == "/api/stats/overview":
                self._handle_overview_stats()

            # Organization
            elif path == "/api/organization" and method == "GET":
                self._handle_get_organization()
            elif path == "/api/organization" and method == "PUT":
                self._handle_update_organization()

            # Tax profiles
            elif path == "/api/tax-profiles" and method == "GET":
                self._handle_list_tax_profiles()

            # Currencies
            elif path == "/api/currencies" and method == "GET":
                self._handle_list_currencies()

            # Templates
            elif path == "/api/templates" and method == "GET":
                self._handle_list_templates()
            elif path == "/api/templates" and method == "POST":
                self._handle_create_template()
            elif re.match(r"^/api/templates/(\d+)$", path):
                match = re.match(r"^/api/templates/(\d+)$", path)
                tmpl_id = int(match.group(1))
                if method == "GET":
                    self._handle_get_template(tmpl_id)
                elif method == "PUT":
                    self._handle_update_template(tmpl_id)
                elif method == "DELETE":
                    self._handle_delete_template(tmpl_id)
            elif re.match(r"^/api/templates/(\d+)/preview$", path):
                match = re.match(r"^/api/templates/(\d+)/preview$", path)
                tmpl_id = int(match.group(1))
                self._handle_template_preview(tmpl_id)

            else:
                self._send_error("Not found", 404)

        except json.JSONDecodeError:
            self._send_error("Invalid JSON in request body")
        except Exception as e:
            self._send_error(f"Internal server error: {str(e)}", 500)

    # ==================== HTTP Method Handlers ====================

    def do_GET(self):
        """Handle GET requests."""
        self._route("GET")

    def do_POST(self):
        """Handle POST requests."""
        self._route("POST")

    def do_PUT(self):
        """Handle PUT requests."""
        self._route("PUT")

    def do_DELETE(self):
        """Handle DELETE requests."""
        self._route("DELETE")

    def do_OPTIONS(self):
        """Handle OPTIONS requests (CORS preflight)."""
        self._route("OPTIONS")

    # ==================== Client Handlers ====================

    def _handle_list_clients(self, query: dict) -> None:
        """List all clients or search."""
        search = query.get("search", [None])[0]
        if search:
            clients = self.db.search_clients(search)
        else:
            clients = self.db.get_all_clients()
        self._send_json([c.to_dict() for c in clients])

    def _handle_create_client(self) -> None:
        """Create a new client."""
        data = self._parse_body()
        client = Client.from_dict(data)

        errors = validate_client(client)
        if errors:
            self._send_error("; ".join(errors), 422)
            return

        client_id = self.db.create_client(client)
        client.id = client_id
        self._send_json(client.to_dict(), 201)

    def _handle_get_client(self, client_id: int) -> None:
        """Get a single client."""
        client = self.db.get_client(client_id)
        if client is None:
            self._send_error("Client not found", 404)
            return
        self._send_json(client.to_dict())

    def _handle_update_client(self, client_id: int) -> None:
        """Update a client."""
        data = self._parse_body()
        client = self.db.get_client(client_id)
        if client is None:
            self._send_error("Client not found", 404)
            return

        for key, value in data.items():
            if hasattr(client, key):
                setattr(client, key, value)

        errors = validate_client(client)
        if errors:
            self._send_error("; ".join(errors), 422)
            return

        self.db.update_client(client)
        self._send_json(client.to_dict())

    def _handle_delete_client(self, client_id: int) -> None:
        """Delete a client."""
        success = self.db.delete_client(client_id)
        if not success:
            self._send_error("Client not found", 404)
            return
        self._send_json({"deleted": True})

    # ==================== Invoice Handlers ====================

    def _handle_list_invoices(self, query: dict) -> None:
        """List invoices, optionally filtered by status or client."""
        status = query.get("status", [None])[0]
        client_id = query.get("client_id", [None])[0]

        if status:
            invoices = self.db.get_invoices_by_status(status)
        elif client_id:
            invoices = self.db.get_invoices_by_client(int(client_id))
        else:
            invoices = self.db.get_all_invoices()

        result = []
        for inv in invoices:
            inv_dict = inv.to_dict()
            # Attach client name
            client = self.db.get_client(inv.client_id)
            inv_dict["client_name"] = client.name if client else ""
            result.append(inv_dict)

        self._send_json(result)

    def _handle_create_invoice(self) -> None:
        """Create a new invoice with items."""
        data = self._parse_body()

        # Extract items
        items_data = data.pop("items", [])
        items = [InvoiceItem.from_dict(d) for d in items_data]

        invoice = Invoice.from_dict(data)

        # Generate invoice number if not provided
        if not invoice.invoice_number:
            invoice.invoice_number = self.db.get_next_invoice_number()

        # Validate
        errors = validate_invoice(invoice, items)
        if errors:
            self._send_error("; ".join(errors), 422)
            return

        # Calculate totals
        from .tax import calculate_invoice_totals
        totals = calculate_invoice_totals(
            [i.to_dict() for i in items],
            data.get("discount_total", 0)
        )
        invoice.subtotal = totals["subtotal"]
        invoice.tax_total = totals["tax_total"]
        invoice.discount_total = totals["discount_total"]
        invoice.total = totals["total"]

        # Create invoice
        invoice_id = self.db.create_invoice(invoice)
        invoice.id = invoice_id

        # Create items
        for item in items:
            item.invoice_id = invoice_id
            item.calculate_total()
            self.db.create_invoice_item(item)

        self._send_json(invoice.to_dict(), 201)

    def _handle_get_invoice(self, invoice_id: int) -> None:
        """Get a single invoice with items and payments."""
        invoice = self.db.get_invoice(invoice_id)
        if invoice is None:
            self._send_error("Invoice not found", 404)
            return

        result = invoice.to_dict()
        result["items"] = [i.to_dict() for i in self.db.get_invoice_items(invoice_id)]
        result["payments"] = [p.to_dict() for p in self.db.get_payments(invoice_id)]
        result["total_paid"] = self.db.get_total_paid(invoice_id)

        client = self.db.get_client(invoice.client_id)
        result["client"] = client.to_dict() if client else None

        self._send_json(result)

    def _handle_update_invoice(self, invoice_id: int) -> None:
        """Update an invoice."""
        data = self._parse_body()
        invoice = self.db.get_invoice(invoice_id)
        if invoice is None:
            self._send_error("Invoice not found", 404)
            return

        # Handle items update
        if "items" in data:
            items_data = data.pop("items")
            # Delete old items
            self.db.delete_invoice_items(invoice_id)
            # Create new items
            for item_data in items_data:
                item = InvoiceItem.from_dict(item_data)
                item.invoice_id = invoice_id
                item.calculate_total()
                self.db.create_invoice_item(item)

        # Update invoice fields
        for key, value in data.items():
            if hasattr(invoice, key) and key not in ("id", "created_at"):
                setattr(invoice, key, value)

        # Recalculate totals
        items = self.db.get_invoice_items(invoice_id)
        from .tax import calculate_invoice_totals
        totals = calculate_invoice_totals(
            [i.to_dict() for i in items],
            invoice.discount_total
        )
        invoice.subtotal = totals["subtotal"]
        invoice.tax_total = totals["tax_total"]
        invoice.total = totals["total"]

        self.db.update_invoice(invoice)
        self._send_json(invoice.to_dict())

    def _handle_delete_invoice(self, invoice_id: int) -> None:
        """Delete an invoice."""
        success = self.db.delete_invoice(invoice_id)
        if not success:
            self._send_error("Invoice not found", 404)
            return
        self._send_json({"deleted": True})

    def _handle_send_invoice(self, invoice_id: int) -> None:
        """Mark an invoice as sent."""
        invoice = self.db.get_invoice(invoice_id)
        if invoice is None:
            self._send_error("Invoice not found", 404)
            return

        invoice.status = InvoiceStatus.SENT.value
        self.db.update_invoice(invoice)
        self._send_json(invoice.to_dict())

    def _handle_pay_invoice(self, invoice_id: int) -> None:
        """Record a payment for an invoice."""
        data = self._parse_body()
        invoice = self.db.get_invoice(invoice_id)
        if invoice is None:
            self._send_error("Invoice not found", 404)
            return

        payment = Payment(
            invoice_id=invoice_id,
            amount=data.get("amount", 0),
            method=data.get("method", "bank_transfer"),
            reference=data.get("reference", ""),
        )
        payment_id = self.db.create_payment(payment)

        # Check if fully paid
        total_paid = self.db.get_total_paid(invoice_id)
        if total_paid >= invoice.total:
            invoice.status = InvoiceStatus.PAID.value
            self.db.update_invoice(invoice)

        self._send_json({
            "payment_id": payment_id,
            "total_paid": total_paid,
            "status": invoice.status,
        })

    def _handle_invoice_pdf(self, invoice_id: int) -> None:
        """Generate and download PDF for an invoice."""
        invoice = self.db.get_invoice(invoice_id)
        if invoice is None:
            self._send_error("Invoice not found", 404)
            return

        client = self.db.get_client(invoice.client_id)
        if client is None:
            self._send_error("Client not found", 404)
            return

        org = self.db.get_organization()
        items = self.db.get_invoice_items(invoice_id)
        payments = self.db.get_payments(invoice_id)

        # Check query parameters
        from urllib.parse import urlparse, parse_qs
        parsed = urlparse(self.path)
        query = parse_qs(parsed.query)

        # Template selection
        template_id = query.get("template_id", [None])[0]
        if template_id:
            template = self.db.get_template(int(template_id))
            if template is None:
                template = self.db.get_default_template()
        else:
            template = self.db.get_default_template()

        # Override show_status if query param is set
        show_status = query.get("show_status", ["0"])[0] in ("1", "true", "yes")
        if show_status:
            template.show_status = True

        pdf_bytes = generate_invoice_pdf(
            invoice, client, org, items, template=template, payments=payments
        )

        filename = f"{invoice.invoice_number}.pdf"
        self.send_response(200)
        self.send_header("Content-Type", "application/pdf")
        self.send_header("Content-Disposition",
                         f"inline; filename=\"{filename}\"")
        self.send_header("Content-Length", str(len(pdf_bytes)))
        self._send_cors_headers()
        self.end_headers()
        self.wfile.write(pdf_bytes)

    # ==================== Stats Handlers ====================

    def _handle_revenue_stats(self, query: dict) -> None:
        """Get revenue statistics."""
        year = query.get("year", [None])[0]
        if year:
            monthly = self.stats.get_monthly_revenue(int(year))
        else:
            monthly = self.stats.get_monthly_revenue()

        self._send_json({
            "monthly": monthly,
            "yearly": self.stats.get_yearly_revenue(),
            "total": self.stats.get_total_revenue(),
            "outstanding": self.stats.get_outstanding_amount(),
            "overdue": self.stats.get_overdue_amount(),
        })

    def _handle_overview_stats(self) -> None:
        """Get dashboard overview statistics."""
        stats = self.stats.get_dashboard_stats()
        stats["top_clients"] = self.stats.get_top_clients()
        stats["avg_invoice"] = self.stats.get_average_invoice_value()
        self._send_json(stats)

    # ==================== Organization Handlers ====================

    def _handle_get_organization(self) -> None:
        """Get organization info."""
        org = self.db.get_organization()
        self._send_json(org.to_dict() if org else {})

    def _handle_update_organization(self) -> None:
        """Update organization info."""
        data = self._parse_body()
        org = self.db.get_organization()
        if org is None:
            org = Organization()

        for key, value in data.items():
            if hasattr(org, key):
                setattr(org, key, value)

        self.db.update_organization(org)
        self._send_json(org.to_dict())

    # ==================== Template Handlers ====================

    def _handle_list_templates(self) -> None:
        """List all invoice templates."""
        templates = self.db.get_all_templates()
        self._send_json([t.to_dict() for t in templates])

    def _handle_get_template(self, tmpl_id: int) -> None:
        """Get a single template."""
        tmpl = self.db.get_template(tmpl_id)
        if tmpl is None:
            self._send_error("Template not found", 404)
            return
        self._send_json(tmpl.to_dict())

    def _handle_create_template(self) -> None:
        """Create a new template."""
        data = self._parse_body()
        tmpl = InvoiceTemplate.from_dict(data)
        tmpl_id = self.db.create_template(tmpl)
        tmpl.id = tmpl_id
        self._send_json(tmpl.to_dict(), 201)

    def _handle_update_template(self, tmpl_id: int) -> None:
        """Update an existing template."""
        data = self._parse_body()
        tmpl = self.db.get_template(tmpl_id)
        if tmpl is None:
            self._send_error("Template not found", 404)
            return
        for key, value in data.items():
            if hasattr(tmpl, key) and key != "id":
                setattr(tmpl, key, value)
        self.db.update_template(tmpl)
        self._send_json(tmpl.to_dict())

    def _handle_delete_template(self, tmpl_id: int) -> None:
        """Delete a template."""
        success = self.db.delete_template(tmpl_id)
        if not success:
            self._send_error("Template not found", 404)
            return
        self._send_json({"deleted": True})

    def _handle_template_preview(self, tmpl_id: int) -> None:
        """Generate a sample PDF preview for a template."""
        tmpl = self.db.get_template(tmpl_id)
        if tmpl is None:
            self._send_error("Template not found", 404)
            return

        # Create sample data for preview
        from .models import Invoice, InvoiceItem, Client, Organization
        sample_org = self.db.get_organization() or Organization(name="Your Company")
        sample_client = Client(
            name="Sample Client Ltd.",
            email="client@example.com",
            address="123 Main Street",
            city="Hong Kong",
            country="HK",
        )
        sample_invoice = Invoice(
            invoice_number="20260101-001",
            client_id=1,
            status="paid",
            issue_date="2026-01-01",
            due_date="2026-01-15",
            currency="USD",
            subtotal=1000.00,
            tax_total=100.00,
            discount_total=0,
            total=1100.00,
        )
        sample_items = [
            InvoiceItem(description="Web Development", quantity=10, unit_price=80.00,
                        tax_rate=10, discount=0, total=880.00),
            InvoiceItem(description="UI Design", quantity=5, unit_price=40.00,
                        tax_rate=10, discount=0, total=220.00),
        ]

        pdf_bytes = generate_invoice_pdf(
            sample_invoice, sample_client, sample_org, sample_items,
            template=tmpl, payments=[]
        )

        self.send_response(200)
        self.send_header("Content-Type", "application/pdf")
        self.send_header("Content-Disposition", "inline; filename=\"preview.pdf\"")
        self.send_header("Content-Length", str(len(pdf_bytes)))
        self._send_cors_headers()
        self.end_headers()
        self.wfile.write(pdf_bytes)

    # ==================== Utility Handlers ====================

    def _handle_list_tax_profiles(self) -> None:
        """List available tax profiles."""
        from .tax import list_tax_profiles
        self._send_json(list_tax_profiles())

    def _handle_list_currencies(self) -> None:
        """List supported currencies."""
        from .currency import CURRENCIES
        result = {}
        for code, info in CURRENCIES.items():
            result[code] = {
                "name": info.name,
                "symbol": info.symbol,
                "decimal_places": info.decimal_places,
            }
        self._send_json(result)

    # ==================== Web Dashboard ====================

    def _serve_webapp(self) -> None:
        """Serve the web dashboard HTML."""
        from .webapp import DASHBOARD_HTML
        body = DASHBOARD_HTML.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _serve_webapp_js(self) -> None:
        """Serve the web dashboard JavaScript."""
        from .webapp import DASHBOARD_JS
        body = DASHBOARD_JS.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/javascript; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def start_server(host: str = "0.0.0.0", port: int = 8080,
                 db_path: Optional[str] = None) -> None:
    """Start the InvoiceForge API server.

    Args:
        host: Server host address.
        port: Server port number.
        db_path: Optional database file path.
    """
    db = Database(db_path)
    stats = StatsEngine(db)

    # Mark overdue invoices on startup
    db.mark_overdue_invoices()

    APIHandler.db = db
    APIHandler.stats = stats

    server = HTTPServer((host, port), APIHandler)
    print(f"InvoiceForge server running at http://{host}:{port}")
    print(f"Database: {db.db_path}")
    print("Press Ctrl+C to stop")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down...")
        server.shutdown()
        db.close()

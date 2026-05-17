"""
InvoiceForge - PDF Generator

Generates PDF invoices using ONLY Python standard library.
Builds PDF files manually using raw bytes - no external dependencies.

PDF is a structured text format. This module creates valid PDF 1.4 files
with text, lines, and rectangles for professional invoice documents.
"""

import io
import struct
from typing import Optional, List, Tuple
from datetime import datetime

from .models import Invoice, InvoiceItem, Client, Organization, InvoiceTemplate
from .currency import format_currency


class PDFBuilder:
    """Low-level PDF builder that constructs valid PDF files from raw bytes.

    Handles PDF object management, cross-reference table, and file structure.
    """

    def __init__(self):
        """Initialize a new PDF document."""
        self._objects = []  # List of PDF object byte strings
        self._pages = []    # List of page object indices
        self._current_page_streams = []  # Content streams for current page

    def _add_object(self, content: bytes) -> int:
        """Add a PDF object and return its 1-based index.

        Args:
            content: The object content (between << and >> for dictionaries).

        Returns:
            1-based object number.
        """
        self._objects.append(content)
        return len(self._objects)

    def _make_dict(self, entries: List[Tuple[str, str]]) -> bytes:
        """Create a PDF dictionary object.

        Args:
            entries: List of (key, value) pairs.

        Returns:
            Dictionary bytes.
        """
        parts = [b"<< "]
        for key, value in entries:
            parts.append(f"/{key} {value} ".encode("latin-1"))
        parts.append(b">>")
        return b"".join(parts)

    def _make_stream(self, data: bytes) -> bytes:
        """Create a PDF stream object.

        Args:
            data: Raw stream data.

        Returns:
            Complete stream object bytes.
        """
        header = self._make_dict([
            ("Length", str(len(data)))
        ])
        return header + b"\nstream\n" + data + b"\nendstream"

    def new_page(self, width: float = 595.0, height: float = 842.0) -> int:
        """Start a new page (A4 size by default).

        Args:
            width: Page width in points (default 595 = A4).
            height: Page height in points (default 842 = A4).

        Returns:
            Page object index.
        """
        self._current_page_streams = []

        # We'll create the content stream object later
        # For now, just record the page dimensions
        self._pages.append({
            "width": width,
            "height": height,
            "stream_index": None,
        })
        return len(self._pages) - 1

    def add_text(self, x: float, y: float, text: str,
                 font: str = "F1", size: float = 10.0,
                 color: Tuple[int, int, int] = (0, 0, 0)) -> None:
        """Add text to the current page.

        Args:
            x: X position in points.
            y: Y position in points (from bottom).
            text: Text string to render.
            font: Font name reference.
            size: Font size in points.
            color: RGB color tuple (0-255 each).
        """
        # Escape special PDF characters
        escaped = text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
        # Encode to latin-1 for PDF compatibility
        try:
            encoded = escaped.encode("latin-1")
        except UnicodeEncodeError:
            # Replace non-latin-1 characters with ?
            encoded = escaped.encode("latin-1", errors="replace")

        r, g, b = color[0] / 255.0, color[1] / 255.0, color[2] / 255.0
        cmd = (
            f"{r:.3f} {g:.3f} {b:.3f} rg\n"
            f"BT\n"
            f"/{font} {size} Tf\n"
            f"{x} {y} Td\n"
            f"({encoded.decode('latin-1')}) Tj\n"
            f"ET\n"
        )
        self._current_page_streams.append(cmd.encode("latin-1"))

    def add_line(self, x1: float, y1: float, x2: float, y2: float,
                 width: float = 0.5,
                 color: Tuple[int, int, int] = (0, 0, 0)) -> None:
        """Draw a line on the current page.

        Args:
            x1, y1: Start point.
            x2, y2: End point.
            width: Line width in points.
            color: RGB color tuple.
        """
        r, g, b = color[0] / 255.0, color[1] / 255.0, color[2] / 255.0
        cmd = (
            f"{r:.3f} {g:.3f} {b:.3f} RG\n"
            f"{width} w\n"
            f"{x1} {y1} m\n"
            f"{x2} {y2} l\n"
            f"S\n"
        )
        self._current_page_streams.append(cmd.encode("latin-1"))

    def add_rect(self, x: float, y: float, width: float, height: float,
                 fill_color: Optional[Tuple[int, int, int]] = None,
                 stroke_color: Optional[Tuple[int, int, int]] = None,
                 stroke_width: float = 0.5) -> None:
        """Draw a rectangle on the current page.

        Args:
            x, y: Bottom-left corner.
            width, height: Dimensions.
            fill_color: Fill color (None for no fill).
            stroke_color: Stroke color (None for no stroke).
            stroke_width: Stroke width.
        """
        cmd = ""
        if fill_color:
            r, g, b = fill_color[0] / 255.0, fill_color[1] / 255.0, fill_color[2] / 255.0
            cmd += f"{r:.3f} {g:.3f} {b:.3f} rg\n"

        if stroke_color:
            r, g, b = stroke_color[0] / 255.0, stroke_color[1] / 255.0, stroke_color[2] / 255.0
            cmd += f"{r:.3f} {g:.3f} {b:.3f} RG\n"
            cmd += f"{stroke_width} w\n"

        op = "B" if fill_color and stroke_color else ("f" if fill_color else "S")
        cmd += f"{x} {y} {width} {height} re {op}\n"
        self._current_page_streams.append(cmd.encode("latin-1"))

    def build(self) -> bytes:
        """Build the complete PDF file.

        Returns:
            Complete PDF file as bytes.
        """
        # We need to build the PDF structure now
        # 1. Catalog
        # 2. Pages
        # 3. For each page: Page object, Content stream
        # 4. Fonts
        # 5. Cross-reference table
        # 6. Trailer

        buf = io.BytesIO()

        # PDF header
        buf.write(b"%PDF-1.4\n")
        buf.write(b"%\xe2\xe3\xcf\xd3\n")  # Binary comment for PDF compliance

        obj_offsets = {}  # obj_num -> byte offset

        # Object 1: Catalog
        obj_offsets[1] = buf.tell()
        buf.write(b"1 0 obj\n")
        buf.write(self._make_dict([
            ("Type", "/Catalog"),
            ("Pages", "2 0 R"),
        ]))
        buf.write(b"\nendobj\n")

        # Object 2: Pages (placeholder, will update)
        obj_offsets[2] = buf.tell()
        buf.write(b"2 0 obj\n")
        # Kids array will be filled later
        buf.write(self._make_dict([
            ("Type", "/Pages"),
            ("Kids", "[]"),
            ("Count", "0"),
        ]))
        buf.write(b"\nendobj\n")

        # Object 3: Font Helvetica
        obj_offsets[3] = buf.tell()
        buf.write(b"3 0 obj\n")
        buf.write(self._make_dict([
            ("Type", "/Font"),
            ("Subtype", "/Type1"),
            ("BaseFont", "/Helvetica"),
            ("Encoding", "/WinAnsiEncoding"),
        ]))
        buf.write(b"\nendobj\n")

        # Object 4: Font Helvetica-Bold
        obj_offsets[4] = buf.tell()
        buf.write(b"4 0 obj\n")
        buf.write(self._make_dict([
            ("Type", "/Font"),
            ("Subtype", "/Type1"),
            ("BaseFont", "/Helvetica-Bold"),
            ("Encoding", "/WinAnsiEncoding"),
        ]))
        buf.write(b"\nendobj\n")

        # Object 5: Font Courier (for amounts)
        obj_offsets[5] = buf.tell()
        buf.write(b"5 0 obj\n")
        buf.write(self._make_dict([
            ("Type", "/Font"),
            ("Subtype", "/Type1"),
            ("BaseFont", "/Courier"),
            ("Encoding", "/WinAnsiEncoding"),
        ]))
        buf.write(b"\nendobj\n")

        next_obj = 6
        page_refs = []

        # Build each page
        for page_info in self._pages:
            # Content stream
            stream_data = b"".join(self._current_page_streams)
            # But we need per-page streams... Let me restructure
            pass

        # Actually, let me restructure to build pages properly
        # We need to finalize pages first
        # Rebuild: finalize all pages
        buf.seek(0, 2)  # Seek to end
        buf.truncate(obj_offsets[2])  # Truncate after Pages object start

        # Rebuild pages properly
        # We need to store per-page streams
        # Let me redo this more carefully

        return self._build_full()

    def _build_full(self) -> bytes:
        """Build the complete PDF with proper page handling.

        Returns:
            Complete PDF file as bytes.
        """
        buf = io.BytesIO()

        # PDF header
        buf.write(b"%PDF-1.4\n")
        buf.write(b"%\xe2\xe3\xcf\xd3\n")

        obj_offsets = {}
        next_obj = 1

        # Object 1: Catalog
        obj_offsets[next_obj] = buf.tell()
        buf.write(f"{next_obj} 0 obj\n".encode())
        buf.write(self._make_dict([
            ("Type", "/Catalog"),
            ("Pages", f"{next_obj + 1} 0 R"),
        ]))
        buf.write(b"\nendobj\n")
        next_obj += 1

        # Object 2: Pages
        pages_obj = next_obj
        obj_offsets[next_obj] = buf.tell()
        buf.write(f"{next_obj} 0 obj\n".encode())
        buf.write(self._make_dict([
            ("Type", "/Pages"),
            ("Kids", "[]"),  # Placeholder
            ("Count", "0"),  # Placeholder
        ]))
        buf.write(b"\nendobj\n")
        next_obj += 1

        # Object 3-5: Fonts
        fonts = [
            ("F1", "Helvetica"),
            ("F2", "Helvetica-Bold"),
            ("F3", "Courier"),
        ]
        font_refs = {}
        for font_name, base_font in fonts:
            obj_offsets[next_obj] = buf.tell()
            font_refs[font_name] = next_obj
            buf.write(f"{next_obj} 0 obj\n".encode())
            buf.write(self._make_dict([
                ("Type", "/Font"),
                ("Subtype", "/Type1"),
                ("BaseFont", f"/{base_font}"),
                ("Encoding", "/WinAnsiEncoding"),
            ]))
            buf.write(b"\nendobj\n")
            next_obj += 1

        # Build pages
        page_obj_refs = []
        for page_idx, page_info in enumerate(self._pages):
            # Content stream object
            stream_data = b"".join(page_info.get("streams", []))
            obj_offsets[next_obj] = buf.tell()
            stream_obj = next_obj
            buf.write(f"{next_obj} 0 obj\n".encode())
            buf.write(self._make_stream(stream_data))
            buf.write(b"\nendobj\n")
            next_obj += 1

            # Resources dictionary
            obj_offsets[next_obj] = buf.tell()
            resources_obj = next_obj
            buf.write(f"{next_obj} 0 obj\n".encode())
            font_dict_entries = " ".join(
                f"/{name} {ref} 0 R" for name, ref in font_refs.items()
            )
            buf.write(self._make_dict([
                ("Font", f"<< {font_dict_entries} >>"),
            ]))
            buf.write(b"\nendobj\n")
            next_obj += 1

            # Page object
            obj_offsets[next_obj] = buf.tell()
            page_obj = next_obj
            page_obj_refs.append(page_obj)
            buf.write(f"{next_obj} 0 obj\n".encode())
            buf.write(self._make_dict([
                ("Type", "/Page"),
                ("Parent", f"{pages_obj} 0 R"),
                ("MediaBox", f"[0 0 {page_info['width']} {page_info['height']}]"),
                ("Contents", f"{stream_obj} 0 R"),
                ("Resources", f"{resources_obj} 0 R"),
            ]))
            buf.write(b"\nendobj\n")
            next_obj += 1

        # Now go back and fix the Pages object
        kids = " ".join(f"{ref} 0 R" for ref in page_obj_refs)
        pages_data = self._make_dict([
            ("Type", "/Pages"),
            ("Kids", f"[{kids}]"),
            ("Count", str(len(page_obj_refs))),
        ])

        # We need to rewrite the Pages object at its original offset
        current_pos = buf.tell()
        buf.seek(obj_offsets[pages_obj])
        buf.write(f"{pages_obj} 0 obj\n".encode())
        buf.write(pages_data)
        buf.write(b"\nendobj\n")
        buf.seek(current_pos)

        # Cross-reference table
        xref_offset = buf.tell()
        buf.write(b"xref\n")
        buf.write(f"0 {next_obj}\n".encode())
        buf.write(b"0000000000 65535 f \n")
        for i in range(1, next_obj):
            buf.write(f"{obj_offsets[i]:010d} 00000 n \n".encode())

        # Trailer
        buf.write(b"trailer\n")
        buf.write(self._make_dict([
            ("Size", str(next_obj)),
            ("Root", f"1 0 R"),
        ]))
        buf.write(b"\nstartxref\n")
        buf.write(f"{xref_offset}\n".encode())
        buf.write(b"%%EOF\n")

        return buf.getvalue()


def generate_invoice_pdf(
    invoice: Invoice,
    client: Client,
    organization: Organization,
    items: List[InvoiceItem],
    template: Optional[InvoiceTemplate] = None,
    payments: Optional[list] = None,
) -> bytes:
    """Generate a PDF invoice document.

    Creates a professional-looking invoice PDF with company info,
    client info, item table, totals, and payment information.

    Args:
        invoice: The Invoice object.
        client: The Client object.
        organization: The Organization object.
        items: List of InvoiceItem objects.
        template: Optional InvoiceTemplate for styling.
        payments: Optional list of Payment objects.

    Returns:
        Complete PDF file as bytes.
    """
    if template is None:
        template = InvoiceTemplate()

    if payments is None:
        payments = []

    pdf = PDFBuilder()

    # Page dimensions (A4)
    page_w = 595.0
    page_h = 842.0
    margin = 50.0
    content_width = page_w - 2 * margin

    # Parse colors
    primary = _hex_to_rgb(template.primary_color)
    secondary = _hex_to_rgb(template.secondary_color)

    # Start page
    page_idx = pdf.new_page(page_w, page_h)
    page = pdf._pages[page_idx]
    streams = []

    # === Header: Company name and invoice title ===
    y = page_h - margin - 20

    # Company name (large, bold)
    _add_text_cmd(streams, margin, y, organization.name or "Your Company",
                  font="F2", size=20, color=primary)
    y -= 18

    # Company details
    if organization.email:
        _add_text_cmd(streams, margin, y, organization.email,
                      font="F1", size=9, color=(100, 100, 100))
        y -= 13
    if organization.phone:
        _add_text_cmd(streams, margin, y, organization.phone,
                      font="F1", size=9, color=(100, 100, 100))
        y -= 13
    if organization.address:
        addr_line = organization.address
        if organization.city:
            addr_line += f", {organization.city}"
        if organization.country:
            addr_line += f", {organization.country}"
        _add_text_cmd(streams, margin, y, addr_line,
                      font="F1", size=9, color=(100, 100, 100))
        y -= 13
    if organization.tax_id:
        _add_text_cmd(streams, margin, y, f"Tax ID: {organization.tax_id}",
                      font="F1", size=9, color=(100, 100, 100))
        y -= 13

    # Invoice title (right side)
    _add_text_cmd(streams, page_w - margin - 150, page_h - margin - 20,
                  "INVOICE", font="F2", size=24, color=primary)
    _add_text_cmd(streams, page_w - margin - 150, page_h - margin - 40,
                  invoice.invoice_number, font="F1", size=12, color=(80, 80, 80))

    # Status badge
    status_colors = {
        "draft": (150, 150, 150),
        "sent": (52, 152, 219),
        "paid": (46, 204, 113),
        "overdue": (231, 76, 60),
        "cancelled": (149, 165, 166),
    }
    status_color = status_colors.get(invoice.status, (100, 100, 100))
    _add_text_cmd(streams, page_w - margin - 150, page_h - margin - 58,
                  invoice.status.upper(), font="F2", size=10, color=status_color)

    # === Divider line ===
    y = max(y, page_h - margin - 140)
    _add_line_cmd(streams, margin, y, page_w - margin, y, width=1.0, color=primary)
    y -= 25

    # === Client and Invoice details (two columns) ===
    left_col = margin
    right_col = page_w / 2 + 20

    # Bill To
    _add_text_cmd(streams, left_col, y, "Bill To:", font="F2", size=10, color=primary)
    y -= 15
    _add_text_cmd(streams, left_col, y, client.name, font="F2", size=11, color=(0, 0, 0))
    y -= 14
    if client.address:
        _add_text_cmd(streams, left_col, y, client.address, font="F1", size=9, color=(80, 80, 80))
        y -= 12
    if client.city or client.country:
        city_line = ""
        if client.city:
            city_line = client.city
        if client.country:
            if city_line:
                city_line += f", {client.country}"
            else:
                city_line = client.country
        _add_text_cmd(streams, left_col, y, city_line, font="F1", size=9, color=(80, 80, 80))
        y -= 12
    if client.email:
        _add_text_cmd(streams, left_col, y, client.email, font="F1", size=9, color=(80, 80, 80))
        y -= 12
    if client.tax_id:
        _add_text_cmd(streams, left_col, y, f"Tax ID: {client.tax_id}", font="F1", size=9, color=(80, 80, 80))

    # Invoice details (right column)
    detail_y = page_h - margin - 165
    details = [
        ("Issue Date:", invoice.issue_date),
        ("Due Date:", invoice.due_date),
        ("Currency:", invoice.currency),
    ]
    for label, value in details:
        _add_text_cmd(streams, right_col, detail_y, label, font="F1", size=9, color=(100, 100, 100))
        _add_text_cmd(streams, right_col + 80, detail_y, str(value), font="F2", size=9, color=(0, 0, 0))
        detail_y -= 14

    # === Items table ===
    y = max(y, detail_y) - 25
    _add_line_cmd(streams, margin, y, page_w - margin, y, width=0.5, color=(200, 200, 200))
    y -= 15

    # Table header
    col_desc = margin + 5
    col_qty = margin + 300
    col_price = margin + 360
    col_tax = margin + 430
    col_total = page_w - margin - 70

    _add_text_cmd(streams, col_desc, y, "Description", font="F2", size=9, color=(100, 100, 100))
    _add_text_cmd(streams, col_qty, y, "Qty", font="F2", size=9, color=(100, 100, 100))
    _add_text_cmd(streams, col_price, y, "Price", font="F2", size=9, color=(100, 100, 100))
    _add_text_cmd(streams, col_tax, y, "Tax", font="F2", size=9, color=(100, 100, 100))
    _add_text_cmd(streams, col_total, y, "Total", font="F2", size=9, color=(100, 100, 100))
    y -= 5
    _add_line_cmd(streams, margin, y, page_w - margin, y, width=0.5, color=primary)
    y -= 15

    # Table rows
    for i, item in enumerate(items):
        if y < margin + 150:
            break  # Would overflow page

        desc = item.description
        if len(desc) > 45:
            desc = desc[:42] + "..."

        _add_text_cmd(streams, col_desc, y, desc, font="F1", size=9, color=(0, 0, 0))
        _add_text_cmd(streams, col_qty, y, f"{item.quantity:g}", font="F1", size=9, color=(0, 0, 0))
        _add_text_cmd(streams, col_price, y, f"{item.unit_price:,.2f}", font="F1", size=9, color=(0, 0, 0))
        _add_text_cmd(streams, col_tax, y, f"{item.tax_rate:g}%", font="F1", size=9, color=(0, 0, 0))
        _add_text_cmd(streams, col_total, y, f"{item.total:,.2f}", font="F1", size=9, color=(0, 0, 0))

        y -= 18
        if i < len(items) - 1:
            _add_line_cmd(streams, margin, y + 5, page_w - margin, y + 5,
                          width=0.3, color=(230, 230, 230))

    # Bottom line of table
    y -= 5
    _add_line_cmd(streams, margin, y, page_w - margin, y, width=0.5, color=(200, 200, 200))

    # === Totals ===
    y -= 20
    totals_x = page_w - margin - 180

    _add_text_cmd(streams, totals_x, y, "Subtotal:", font="F1", size=9, color=(100, 100, 100))
    _add_text_cmd(streams, col_total, y, f"{invoice.subtotal:,.2f}", font="F1", size=9, color=(0, 0, 0))
    y -= 14

    _add_text_cmd(streams, totals_x, y, "Tax:", font="F1", size=9, color=(100, 100, 100))
    _add_text_cmd(streams, col_total, y, f"{invoice.tax_total:,.2f}", font="F1", size=9, color=(0, 0, 0))
    y -= 14

    if invoice.discount_total > 0:
        _add_text_cmd(streams, totals_x, y, "Discount:", font="F1", size=9, color=(100, 100, 100))
        _add_text_cmd(streams, col_total, y, f"-{invoice.discount_total:,.2f}", font="F1", size=9, color=(0, 0, 0))
        y -= 14

    # Total line
    _add_line_cmd(streams, totals_x - 10, y - 3, page_w - margin, y - 3, width=1.0, color=primary)
    y -= 5
    _add_text_cmd(streams, totals_x, y, "TOTAL:", font="F2", size=12, color=primary)
    total_str = f"{invoice.currency} {invoice.total:,.2f}"
    _add_text_cmd(streams, col_total - 20, y, total_str, font="F2", size=12, color=primary)

    # === Payments section ===
    if payments:
        y -= 30
        _add_text_cmd(streams, margin, y, "Payments Received:", font="F2", size=10, color=primary)
        y -= 15
        total_paid = sum(p.amount for p in payments)
        _add_text_cmd(streams, margin + 10, y,
                      f"Total Paid: {invoice.currency} {total_paid:,.2f}",
                      font="F1", size=9, color=(0, 0, 0))
        y -= 14
        balance = invoice.total - total_paid
        _add_text_cmd(streams, margin + 10, y,
                      f"Balance Due: {invoice.currency} {balance:,.2f}",
                      font="F2", size=10, color=(231, 76, 60) if balance > 0 else (46, 204, 113))

    # === Payment info ===
    if organization.payment_info and template.show_payment_info:
        y -= 35
        _add_line_cmd(streams, margin, y, page_w - margin, y, width=0.5, color=(200, 200, 200))
        y -= 18
        _add_text_cmd(streams, margin, y, "Payment Information:", font="F2", size=10, color=primary)
        y -= 14
        for line in organization.payment_info.split("\n"):
            if y < margin + 30:
                break
            _add_text_cmd(streams, margin + 10, y, line.strip(),
                          font="F1", size=9, color=(80, 80, 80))
            y -= 12

    # === Notes ===
    if invoice.notes:
        y -= 15
        _add_text_cmd(streams, margin, y, "Notes:", font="F2", size=10, color=primary)
        y -= 14
        for line in invoice.notes.split("\n"):
            if y < margin + 30:
                break
            _add_text_cmd(streams, margin + 10, y, line.strip(),
                          font="F1", size=9, color=(80, 80, 80))
            y -= 12

    # === Footer ===
    footer_y = margin - 15
    if template.footer_text:
        _add_text_cmd(streams, margin, footer_y, template.footer_text,
                      font="F1", size=8, color=(150, 150, 150))
    _add_text_cmd(streams, page_w - margin - 120, footer_y,
                  f"Generated by InvoiceForge",
                  font="F1", size=8, color=(180, 180, 180))

    # Store streams for this page
    page["streams"] = streams

    return pdf._build_full()


def save_invoice_pdf(
    filepath: str,
    invoice: Invoice,
    client: Client,
    organization: Organization,
    items: List[InvoiceItem],
    template: Optional[InvoiceTemplate] = None,
    payments: Optional[list] = None,
) -> str:
    """Generate and save a PDF invoice to a file.

    Args:
        filepath: Output file path.
        invoice: The Invoice object.
        client: The Client object.
        organization: The Organization object.
        items: List of InvoiceItem objects.
        template: Optional InvoiceTemplate.
        payments: Optional list of Payment objects.

    Returns:
        The filepath where the PDF was saved.
    """
    pdf_bytes = generate_invoice_pdf(invoice, client, organization, items, template, payments)
    with open(filepath, "wb") as f:
        f.write(pdf_bytes)
    return filepath


def _hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
    """Convert a hex color string to RGB tuple.

    Args:
        hex_color: Color in "#RRGGBB" format.

    Returns:
        Tuple of (R, G, B) values (0-255).
    """
    hex_color = hex_color.lstrip("#")
    if len(hex_color) != 6:
        return (0, 0, 0)
    try:
        return (
            int(hex_color[0:2], 16),
            int(hex_color[2:4], 16),
            int(hex_color[4:6], 16),
        )
    except ValueError:
        return (0, 0, 0)


def _add_text_cmd(streams: list, x: float, y: float, text: str,
                  font: str = "F1", size: float = 10.0,
                  color: Tuple[int, int, int] = (0, 0, 0)) -> None:
    """Add a text drawing command to a stream list.

    Args:
        streams: List to append the command to.
        x: X position.
        y: Y position.
        text: Text string.
        font: Font reference name.
        size: Font size.
        color: RGB color tuple.
    """
    escaped = text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
    try:
        encoded = escaped.encode("latin-1")
    except UnicodeEncodeError:
        encoded = escaped.encode("latin-1", errors="replace")

    r, g, b = color[0] / 255.0, color[1] / 255.0, color[2] / 255.0
    cmd = (
        f"{r:.3f} {g:.3f} {b:.3f} rg\n"
        f"BT\n"
        f"/{font} {size} Tf\n"
        f"{x} {y} Td\n"
        f"({encoded.decode('latin-1')}) Tj\n"
        f"ET\n"
    )
    streams.append(cmd.encode("latin-1"))


def _add_line_cmd(streams: list, x1: float, y1: float, x2: float, y2: float,
                  width: float = 0.5,
                  color: Tuple[int, int, int] = (0, 0, 0)) -> None:
    """Add a line drawing command to a stream list.

    Args:
        streams: List to append the command to.
        x1, y1: Start point.
        x2, y2: End point.
        width: Line width.
        color: RGB color tuple.
    """
    r, g, b = color[0] / 255.0, color[1] / 255.0, color[2] / 255.0
    cmd = (
        f"{r:.3f} {g:.3f} {b:.3f} RG\n"
        f"{width} w\n"
        f"{x1} {y1} m\n"
        f"{x2} {y2} l\n"
        f"S\n"
    )
    streams.append(cmd.encode("latin-1"))

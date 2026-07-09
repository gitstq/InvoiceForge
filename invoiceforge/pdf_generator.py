"""
InvoiceForge - PDF Generator

Generates PDF invoices using ONLY Python standard library.
Builds PDF files manually using raw bytes - no external dependencies.

Supports CJK (Chinese/Japanese/Korean) characters via standard CIDFont.
"""

import io
from typing import Optional, List, Tuple
from .models import Invoice, InvoiceItem, Client, Organization, InvoiceTemplate
from .currency import format_currency


def _has_cjk(text: str) -> bool:
    """Check if text contains CJK characters."""
    for ch in text:
        cp = ord(ch)
        if (0x4E00 <= cp <= 0x9FFF or 0x3400 <= cp <= 0x4DBF or
            0xF900 <= cp <= 0xFAFF or 0x3000 <= cp <= 0x303F or
            0xFF00 <= cp <= 0xFFEF or 0x2E80 <= cp <= 0x2EFF or
            0x3200 <= cp <= 0x32FF or 0xFE30 <= cp <= 0xFE4F):
            return True
    return False


def _pdf_escape(text: str) -> str:
    """Escape special PDF string characters."""
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def _hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
    """Convert hex color to RGB tuple (0-255)."""
    hex_color = hex_color.lstrip("#")
    if len(hex_color) != 6:
        return (0, 0, 0)
    try:
        return (int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16))
    except ValueError:
        return (0, 0, 0)


def _estimate_text_width(text: str, size: float, bold: bool = False) -> float:
    """Estimate text width in points using approximate glyph widths."""
    width = 0.0
    for ch in text:
        cp = ord(ch)
        if (0x4E00 <= cp <= 0x9FFF or 0x3400 <= cp <= 0x4DBF or
            0xF900 <= cp <= 0xFAFF or 0x3000 <= cp <= 0x303F or
            0xFF00 <= cp <= 0xFFEF or 0x2E80 <= cp <= 0x2EFF):
            # CJK characters are roughly full-width
            width += 1.0
        elif ch in "MWmw":
            width += 0.85
        elif ch in "ABCDEFGHIJKLNOPQRSTUVXYZ":
            width += 0.7
        elif ch in "abcdeghknopqrstuvxyz0123456789":
            width += 0.55
        elif ch in "fijlt":
            width += 0.32
        elif ch in " ":
            width += 0.3
        elif ch in ".,;:!":
            width += 0.3
        else:
            width += 0.55
    return width * size


class PDFWriter:
    """Builds a valid PDF 1.4 file with CJK font support."""

    def __init__(self):
        self._objects: List[bytes] = []
        self._streams: List[bytes] = []  # current page content commands

    def _obj(self, content: bytes) -> int:
        """Add an object, return 1-based object number."""
        self._objects.append(content)
        return len(self._objects)

    def text(self, x: float, y: float, text: str,
             font: str = "F1", size: float = 10.0,
             color: Tuple[int, int, int] = (0, 0, 0)) -> None:
        """Add text. Automatically uses CJK font for CJK chars."""
        if not text:
            return
        r, g, b = color[0] / 255.0, color[1] / 255.0, color[2] / 255.0

        # Split text into CJK and non-CJK segments
        segments = self._split_cjk_segments(text)
        cur_x = x
        for seg_text, is_cjk in segments:
            if is_cjk:
                # Use CJK font (F4) and UTF-16BE hex encoding
                hex_str = seg_text.encode("utf-16-be").hex()
                cmd = (
                    f"{r:.3f} {g:.3f} {b:.3f} rg\n"
                    f"BT\n/{font.replace('F1','F4').replace('F2','F5').replace('F3','F4')} "
                    f"{size} Tf\n"
                    f"{cur_x:.2f} {y:.2f} Td\n"
                    f"<{hex_str}> Tj\nET\n"
                )
                self._streams.append(cmd.encode("latin-1"))
                cur_x += _estimate_text_width(seg_text, size)
            else:
                escaped = _pdf_escape(seg_text)
                try:
                    encoded = escaped.encode("latin-1")
                except UnicodeEncodeError:
                    encoded = escaped.encode("latin-1", errors="replace")
                cmd = (
                    f"{r:.3f} {g:.3f} {b:.3f} rg\n"
                    f"BT\n/{font} {size} Tf\n"
                    f"{cur_x:.2f} {y:.2f} Td\n"
                    f"({encoded.decode('latin-1')}) Tj\nET\n"
                )
                self._streams.append(cmd.encode("latin-1"))
                cur_x += _estimate_text_width(seg_text, size, bold=(font == "F2"))

    def _split_cjk_segments(self, text: str) -> List[Tuple[str, bool]]:
        """Split text into alternating CJK and non-CJK segments."""
        segments = []
        current = ""
        current_is_cjk = False
        for ch in text:
            ch_is_cjk = _has_cjk(ch)
            if current and ch_is_cjk != current_is_cjk:
                segments.append((current, current_is_cjk))
                current = ""
            current += ch
            current_is_cjk = ch_is_cjk
        if current:
            segments.append((current, current_is_cjk))
        return segments

    def line(self, x1: float, y1: float, x2: float, y2: float,
             width: float = 0.5, color: Tuple[int, int, int] = (0, 0, 0)) -> None:
        """Draw a line."""
        r, g, b = color[0] / 255.0, color[1] / 255.0, color[2] / 255.0
        cmd = (
            f"{r:.3f} {g:.3f} {b:.3f} RG\n"
            f"{width} w\n"
            f"{x1:.2f} {y1:.2f} m\n"
            f"{x2:.2f} {y2:.2f} l\nS\n"
        )
        self._streams.append(cmd.encode("latin-1"))

    def rect(self, x: float, y: float, w: float, h: float,
             fill: Optional[Tuple[int, int, int]] = None) -> None:
        """Draw a filled rectangle."""
        if fill is None:
            return
        r, g, b = fill[0] / 255.0, fill[1] / 255.0, fill[2] / 255.0
        cmd = f"{r:.3f} {g:.3f} {b:.3f} rg\n{x:.2f} {y:.2f} {w:.2f} {h:.2f} re f\n"
        self._streams.append(cmd.encode("latin-1"))

    def build(self, page_w: float = 595.0, page_h: float = 842.0) -> bytes:
        """Build the complete PDF file bytes."""
        buf = io.BytesIO()
        buf.write(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")

        offsets = {}
        obj_num = 0

        def write_obj(data: bytes) -> int:
            nonlocal obj_num
            obj_num += 1
            offsets[obj_num] = buf.tell()
            buf.write(f"{obj_num} 0 obj\n".encode())
            buf.write(data)
            buf.write(b"\nendobj\n")
            return obj_num

        # 1: Catalog
        catalog = write_obj(b"<< /Type /Catalog /Pages 2 0 R >>")

        # 2: Pages (placeholder - rewrite later)
        pages_offset = buf.tell()
        pages_obj = write_obj(b"<< /Type /Pages /Kids [] /Count 0 >>")

        # 3: Font F1 - Helvetica
        f1 = write_obj(
            b"<< /Type /Font /Subtype /Type1 "
            b"/BaseFont /Helvetica /Encoding /WinAnsiEncoding >>"
        )

        # 4: Font F2 - Helvetica-Bold
        f2 = write_obj(
            b"<< /Type /Font /Subtype /Type1 "
            b"/BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>"
        )

        # 5: Font F3 - Courier
        f3 = write_obj(
            b"<< /Type /Font /Subtype /Type1 "
            b"/BaseFont /Courier /Encoding /WinAnsiEncoding >>"
        )

        # 6: CIDFont for CJK - STSong-Light (standard PDF CJK font)
        # CIDSystemInfo dictionary
        cid_si = write_obj(
            b"<< /Registry (Adobe) /Ordering (GB1) /Supplement 2 >>"
        )

        # DescendantFont (CIDFont)
        desc_font = write_obj(
            f"<< /Type /Font /Subtype /CIDFontType0 "
            f"/BaseFont /STSong-Light "
            f"/CIDSystemInfo {cid_si} 0 R "
            f"/DW 1000 >>".encode()
        )

        # F4: Type0 composite font for CJK
        f4 = write_obj(
            f"<< /Type /Font /Subtype /Type0 "
            f"/BaseFont /STSong-Light "
            f"/Encoding /UniGB-UTF16-H "
            f"/DescendantFonts [{desc_font} 0 R] >>".encode()
        )

        # F5: Bold CJK (use same font, PDF readers render it)
        f5 = write_obj(
            f"<< /Type /Font /Subtype /Type0 "
            f"/BaseFont /STSong-Light "
            f"/Encoding /UniGB-UTF16-H "
            f"/DescendantFonts [{desc_font} 0 R] >>".encode()
        )

        # Content stream
        stream_data = b"".join(self._streams)
        stream_obj = write_obj(
            f"<< /Length {len(stream_data)} >>\nstream\n".encode()
            + stream_data + b"\nendstream"
        )

        # Resources
        resources = write_obj(
            f"<< /Font << /F1 {f1} 0 R /F2 {f2} 0 R /F3 {f3} 0 R "
            f"/F4 {f4} 0 R /F5 {f5} 0 R >> >>".encode()
        )

        # Page
        page_obj = write_obj(
            f"<< /Type /Page /Parent 2 0 R "
            f"/MediaBox [0 0 {page_w} {page_h}] "
            f"/Contents {stream_obj} 0 R "
            f"/Resources {resources} 0 R >>".encode()
        )

        # Rewrite Pages object
        current_pos = buf.tell()
        buf.seek(offsets[2])
        pages_data = (
            f"2 0 obj\n<< /Type /Pages /Kids [{page_obj} 0 R] "
            f"/Count 1 >>\nendobj\n"
        ).encode()
        buf.write(pages_data)
        buf.seek(current_pos)

        # Xref
        xref_offset = buf.tell()
        buf.write(b"xref\n")
        buf.write(f"0 {obj_num + 1}\n".encode())
        buf.write(b"0000000000 65535 f \n")
        for i in range(1, obj_num + 1):
            buf.write(f"{offsets[i]:010d} 00000 n \n".encode())

        # Trailer
        buf.write(
            f"trailer\n<< /Size {obj_num + 1} /Root 1 0 R >>\n"
            f"startxref\n{xref_offset}\n%%EOF\n".encode()
        )

        return buf.getvalue()


def generate_invoice_pdf(
    invoice: Invoice,
    client: Client,
    organization: Organization,
    items: List[InvoiceItem],
    template: Optional[InvoiceTemplate] = None,
    payments: Optional[list] = None,
) -> bytes:
    """Generate a PDF invoice with CJK support and clean layout."""
    if template is None:
        template = InvoiceTemplate()
    if payments is None:
        payments = []

    pdf = PDFWriter()
    page_w, page_h = 595.0, 842.0
    margin = 50.0
    right_col_x = 390.0  # Right column starts here
    primary = _hex_to_rgb(template.primary_color)

    y = page_h - margin - 20

    # === HEADER ===
    # Left: Company name
    pdf.text(margin, y, organization.name or "Your Company",
             font="F2", size=18, color=primary)
    # Right: INVOICE title
    pdf.text(right_col_x, y, "INVOICE",
             font="F2", size=22, color=primary)

    # Left: company details
    y_left = y - 20
    if organization.email:
        pdf.text(margin, y_left, organization.email, size=9, color=(100, 100, 100))
        y_left -= 13
    if organization.phone:
        pdf.text(margin, y_left, organization.phone, size=9, color=(100, 100, 100))
        y_left -= 13
    if organization.address:
        addr = organization.address
        if organization.city:
            addr += f", {organization.city}"
        if organization.country:
            addr += f", {organization.country}"
        # Split long address into two lines if needed
        max_chars = 52
        if len(addr) > max_chars:
            # Find a good break point
            break_at = addr.rfind(", ", 0, max_chars)
            if break_at == -1:
                break_at = addr.rfind(" ", 0, max_chars)
            if break_at == -1:
                break_at = max_chars
            pdf.text(margin, y_left, addr[:break_at + 1].rstrip(),
                     size=9, color=(100, 100, 100))
            y_left -= 13
            pdf.text(margin, y_left, addr[break_at + 1:].lstrip(),
                     size=9, color=(100, 100, 100))
            y_left -= 13
        else:
            pdf.text(margin, y_left, addr, size=9, color=(100, 100, 100))
            y_left -= 13
    if organization.tax_id and template.show_tax_id:
        pdf.text(margin, y_left, f"Tax ID: {organization.tax_id}",
                 size=9, color=(100, 100, 100))
        y_left -= 13

    # Right: Invoice number, status, dates
    y_right = y - 20
    pdf.text(right_col_x, y_right, f"No: {invoice.invoice_number}",
             font="F1", size=10, color=(80, 80, 80))
    y_right -= 14

    status_colors = {
        "draft": (150, 150, 150), "sent": (52, 152, 219),
        "paid": (46, 204, 113), "overdue": (231, 76, 60),
        "cancelled": (149, 165, 166),
    }
    if template.show_status:
        pdf.text(right_col_x, y_right, f"Status: {invoice.status.upper()}",
                 font="F2", size=10,
                 color=status_colors.get(invoice.status, (100, 100, 100)))
        y_right -= 14

    det_val_x = right_col_x + 75
    for label, value in [("Issue Date:", invoice.issue_date),
                         ("Due Date:", invoice.due_date),
                         ("Currency:", invoice.currency)]:
        pdf.text(right_col_x, y_right, label, size=9, color=(100, 100, 100))
        pdf.text(det_val_x, y_right, str(value), font="F2", size=9, color=(0, 0, 0))
        y_right -= 14

    # Divider line
    y = min(y_left, y_right) - 8
    pdf.line(margin, y, page_w - margin, y, width=1.5, color=primary)
    y -= 22

    # === BILL TO (full width below divider) ===
    pdf.text(margin, y, "Bill To:", font="F2", size=10, color=primary)
    y -= 16
    pdf.text(margin, y, client.name, font="F2", size=11, color=(0, 0, 0))
    y -= 14
    if client.address:
        pdf.text(margin, y, client.address, size=9, color=(80, 80, 80))
        y -= 12
    if client.city or client.country:
        loc = ", ".join(filter(None, [client.city, client.country]))
        pdf.text(margin, y, loc, size=9, color=(80, 80, 80))
        y -= 12
    if client.email:
        pdf.text(margin, y, client.email, size=9, color=(80, 80, 80))
        y -= 12
    if client.tax_id and template.show_tax_id:
        pdf.text(margin, y, f"Tax ID: {client.tax_id}", size=9, color=(80, 80, 80))
        y -= 12

    # === ITEMS TABLE ===
    y -= 18

    # Column positions (Description takes most space, numbers right-aligned)
    col_desc_x = margin + 5
    col_qty_x = 330
    col_price_x = 390
    col_total_x = 480

    # Table header background
    secondary = _hex_to_rgb(template.secondary_color)
    pdf.rect(margin, y - 4, page_w - 2 * margin, 16, fill=secondary)

    # Header text
    pdf.text(col_desc_x, y, "Description", font="F2", size=9, color=(80, 80, 80))
    pdf.text(col_qty_x, y, "Qty", font="F2", size=9, color=(80, 80, 80))
    pdf.text(col_price_x, y, "Unit Price", font="F2", size=9, color=(80, 80, 80))
    pdf.text(col_total_x, y, "Amount", font="F2", size=9, color=(80, 80, 80))

    y -= 20

    # Table rows
    for i, item in enumerate(items):
        if y < margin + 150:
            break

        desc = item.description
        if len(desc) > 50:
            desc = desc[:47] + "..."

        pdf.text(col_desc_x, y, desc, size=9, color=(0, 0, 0))
        pdf.text(col_qty_x, y, f"{item.quantity:g}", size=9, color=(0, 0, 0))
        pdf.text(col_price_x, y, f"{item.unit_price:,.2f}", size=9, color=(0, 0, 0))
        pdf.text(col_total_x, y, f"{item.total:,.2f}", size=9, color=(0, 0, 0))

        y -= 20
        if i < len(items) - 1:
            pdf.line(margin, y + 8, page_w - margin, y + 8,
                     width=0.3, color=(230, 230, 230))

    # Bottom border of table
    pdf.line(margin, y + 5, page_w - margin, y + 5, width=0.5, color=(200, 200, 200))

    # === TOTALS (right-aligned) ===
    y -= 15
    label_x = col_price_x
    value_x = col_total_x

    pdf.text(label_x, y, "Subtotal:", size=9, color=(100, 100, 100))
    pdf.text(value_x, y, f"{invoice.subtotal:,.2f}", size=9, color=(0, 0, 0))
    y -= 16

    pdf.text(label_x, y, "Tax:", size=9, color=(100, 100, 100))
    pdf.text(value_x, y, f"{invoice.tax_total:,.2f}", size=9, color=(0, 0, 0))
    y -= 16

    if invoice.discount_total > 0:
        pdf.text(label_x, y, "Discount:", size=9, color=(100, 100, 100))
        pdf.text(value_x, y, f"-{invoice.discount_total:,.2f}", size=9, color=(0, 0, 0))
        y -= 16

    # Total with emphasis
    pdf.line(label_x, y + 3, page_w - margin, y + 3, width=0.8, color=primary)
    y -= 14
    pdf.text(label_x, y, "TOTAL:", font="F2", size=12, color=primary)
    total_str = f"{invoice.currency} {invoice.total:,.2f}"
    pdf.text(value_x, y, total_str, font="F2", size=12, color=primary)

    # === PAYMENTS ===
    if payments and template.show_payment_info:
        y -= 30
        pdf.text(margin, y, "Payments Received:", font="F2", size=10, color=primary)
        y -= 16
        total_paid = sum(p.amount for p in payments)
        pdf.text(margin + 10, y,
                 f"Total Paid: {invoice.currency} {total_paid:,.2f}",
                 size=9, color=(0, 0, 0))
        y -= 14
        balance = invoice.total - total_paid
        balance_color = (231, 76, 60) if balance > 0 else (46, 204, 113)
        pdf.text(margin + 10, y,
                 f"Balance Due: {invoice.currency} {balance:,.2f}",
                 font="F2", size=10, color=balance_color)

    # === NOTES ===
    if invoice.notes:
        y -= 30
        pdf.text(margin, y, "Notes:", font="F2", size=10, color=primary)
        y -= 14
        for line in invoice.notes.split("\n")[:5]:
            if y < margin + 30:
                break
            pdf.text(margin + 10, y, line.strip(), size=9, color=(80, 80, 80))
            y -= 12

    # === FOOTER ===
    if template.footer_text:
        pdf.text(margin, margin - 15, template.footer_text,
                 size=8, color=(150, 150, 150))
    pdf.text(page_w - margin - 120, margin - 15, "Generated by InvoiceForge",
             size=7, color=(200, 200, 200))

    return pdf.build(page_w, page_h)


def save_invoice_pdf(
    filepath: str,
    invoice: Invoice,
    client: Client,
    organization: Organization,
    items: List[InvoiceItem],
    template: Optional[InvoiceTemplate] = None,
    payments: Optional[list] = None,
) -> str:
    """Generate and save a PDF invoice to a file."""
    pdf_bytes = generate_invoice_pdf(invoice, client, organization, items, template, payments)
    with open(filepath, "wb") as f:
        f.write(pdf_bytes)
    return filepath

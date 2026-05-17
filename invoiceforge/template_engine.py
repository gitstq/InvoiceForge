"""
InvoiceForge - Template Engine

Provides HTML template rendering for invoice PDFs.
Uses simple string-based templating (no external dependencies).
"""

from typing import Optional, Dict, Any
from .models import Invoice, InvoiceItem, Client, Organization, InvoiceTemplate
from .currency import format_currency


# Default HTML template for invoice rendering
DEFAULT_INVOICE_TEMPLATE = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Invoice {{invoice_number}}</title>
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body { font-family: Helvetica, Arial, sans-serif; color: #333; font-size: 12px; }
  .invoice { max-width: 800px; margin: 0 auto; padding: 40px; }
  .header { display: flex; justify-content: space-between; margin-bottom: 40px; }
  .company-name { font-size: 24px; font-weight: bold; color: {{primary_color}}; }
  .company-info { font-size: 11px; color: #666; margin-top: 5px; }
  .invoice-title { font-size: 32px; font-weight: bold; color: {{primary_color}}; text-align: right; }
  .invoice-number { font-size: 14px; color: #666; text-align: right; margin-top: 5px; }
  .status { font-size: 12px; font-weight: bold; text-align: right; margin-top: 5px; }
  .status-draft { color: #999; }
  .status-sent { color: #3498db; }
  .status-paid { color: #2ecc71; }
  .status-overdue { color: #e74c3c; }
  .divider { border-top: 2px solid {{primary_color}}; margin: 20px 0; }
  .details { display: flex; justify-content: space-between; margin-bottom: 30px; }
  .bill-to { flex: 1; }
  .invoice-details { flex: 1; text-align: right; }
  .section-title { font-size: 10px; text-transform: uppercase; color: {{primary_color}}; letter-spacing: 1px; margin-bottom: 10px; }
  .client-name { font-size: 16px; font-weight: bold; }
  .client-info { font-size: 11px; color: #666; margin-top: 3px; }
  .detail-row { margin-bottom: 5px; }
  .detail-label { font-size: 11px; color: #999; }
  .detail-value { font-size: 11px; font-weight: bold; }
  table { width: 100%; border-collapse: collapse; margin-bottom: 20px; }
  th { background-color: {{primary_color}}; color: white; padding: 10px; text-align: left; font-size: 11px; text-transform: uppercase; }
  td { padding: 10px; border-bottom: 1px solid #eee; font-size: 11px; }
  .amount { text-align: right; }
  .totals { display: flex; justify-content: flex-end; margin-bottom: 30px; }
  .totals-table { width: 300px; }
  .totals-row { display: flex; justify-content: space-between; padding: 5px 0; }
  .totals-label { color: #666; }
  .totals-value { font-weight: bold; }
  .grand-total { border-top: 2px solid {{primary_color}}; padding-top: 10px; font-size: 16px; color: {{primary_color}}; font-weight: bold; }
  .payment-info { background-color: #f8f9fa; padding: 15px; border-radius: 5px; margin-bottom: 20px; }
  .notes { margin-top: 20px; }
  .notes-text { font-size: 11px; color: #666; }
  .footer { text-align: center; margin-top: 40px; padding-top: 20px; border-top: 1px solid #eee; font-size: 10px; color: #999; }
</style>
</head>
<body>
<div class="invoice">
  <div class="header">
    <div>
      <div class="company-name">{{company_name}}</div>
      <div class="company-info">{{company_email}}</div>
      <div class="company-info">{{company_phone}}</div>
      <div class="company-info">{{company_address}}</div>
      {%if company_tax_id%}<div class="company-info">Tax ID: {{company_tax_id}}</div>{%endif%}
    </div>
    <div>
      <div class="invoice-title">INVOICE</div>
      <div class="invoice-number">{{invoice_number}}</div>
      <div class="status status-{{status}}">{{status_upper}}</div>
    </div>
  </div>

  <div class="divider"></div>

  <div class="details">
    <div class="bill-to">
      <div class="section-title">Bill To</div>
      <div class="client-name">{{client_name}}</div>
      <div class="client-info">{{client_address}}</div>
      <div class="client-info">{{client_city_country}}</div>
      <div class="client-info">{{client_email}}</div>
      {%if client_tax_id%}<div class="client-info">Tax ID: {{client_tax_id}}</div>{%endif%}
    </div>
    <div class="invoice-details">
      <div class="detail-row"><span class="detail-label">Issue Date:</span> <span class="detail-value">{{issue_date}}</span></div>
      <div class="detail-row"><span class="detail-label">Due Date:</span> <span class="detail-value">{{due_date}}</span></div>
      <div class="detail-row"><span class="detail-label">Currency:</span> <span class="detail-value">{{currency}}</span></div>
    </div>
  </div>

  <table>
    <thead>
      <tr>
        <th>Description</th>
        <th class="amount">Qty</th>
        <th class="amount">Unit Price</th>
        <th class="amount">Tax</th>
        <th class="amount">Total</th>
      </tr>
    </thead>
    <tbody>
      {{items_rows}}
    </tbody>
  </table>

  <div class="totals">
    <div class="totals-table">
      <div class="totals-row"><span class="totals-label">Subtotal</span><span class="totals-value">{{subtotal}}</span></div>
      <div class="totals-row"><span class="totals-label">Tax</span><span class="totals-value">{{tax_total}}</span></div>
      {%if discount_total_gt_zero%}
      <div class="totals-row"><span class="totals-label">Discount</span><span class="totals-value">-{{discount_total}}</span></div>
      {%endif%}
      <div class="totals-row grand-total"><span>TOTAL</span><span>{{grand_total}}</span></div>
    </div>
  </div>

  {%if payment_info%}
  <div class="payment-info">
    <div class="section-title">Payment Information</div>
    <div class="notes-text">{{payment_info}}</div>
  </div>
  {%endif%}

  {%if notes%}
  <div class="notes">
    <div class="section-title">Notes</div>
    <div class="notes-text">{{notes}}</div>
  </div>
  {%endif%}

  <div class="footer">
    {{footer_text}}
  </div>
</div>
</body>
</html>"""


class TemplateEngine:
    """Simple template engine for rendering invoice HTML templates.

    Supports variable substitution with {{variable}} syntax
    and conditional blocks with {%if var%}...{%endif%}.
    """

    def __init__(self, template: Optional[str] = None):
        """Initialize the template engine.

        Args:
            template: HTML template string. If None, uses the default template.
        """
        self.template = template or DEFAULT_INVOICE_TEMPLATE

    def render(self, context: Dict[str, Any]) -> str:
        """Render the template with the given context.

        Args:
            context: Dictionary of variable names to values.

        Returns:
            Rendered HTML string.
        """
        result = self.template

        # Process conditional blocks first: {%if var%}...{%endif%}
        result = self._process_conditionals(result, context)

        # Process variable substitutions: {{variable}}
        result = self._process_variables(result, context)

        return result

    def _process_variables(self, template: str, context: Dict[str, Any]) -> str:
        """Replace {{variable}} placeholders with context values.

        Args:
            template: Template string with placeholders.
            context: Variable values.

        Returns:
            Template with variables replaced.
        """
        import re

        def replace_var(match):
            var_name = match.group(1).strip()
            value = context.get(var_name, match.group(0))
            if value is None:
                return match.group(0)
            return str(value)

        return re.sub(r'\{\{(\w+)\}\}', replace_var, template)

    def _process_conditionals(self, template: str, context: Dict[str, Any]) -> str:
        """Process {%if var%}...{%endif%} conditional blocks.

        Args:
            template: Template string with conditionals.
            context: Variable values.

        Returns:
            Template with conditionals evaluated.
        """
        import re

        # Process {%if var%}...{%endif%} blocks
        pattern = r'\{%if\s+(\w+)\%}(.*?)\{%endif%\}'

        def replace_conditional(match):
            var_name = match.group(1)
            content = match.group(2)
            value = context.get(var_name)
            if value:
                return content
            return ""

        # Process multiple times for nested conditionals
        prev = None
        result = template
        while result != prev:
            prev = result
            result = re.sub(pattern, replace_conditional, result, flags=re.DOTALL)

        return result


def render_invoice_html(
    invoice: Invoice,
    client: Client,
    organization: Organization,
    items: list,
    template_obj: Optional[InvoiceTemplate] = None,
) -> str:
    """Render an invoice as HTML using the template engine.

    Args:
        invoice: The Invoice object.
        client: The Client object.
        organization: The Organization object.
        items: List of InvoiceItem objects.
        template_obj: Optional InvoiceTemplate for styling.

    Returns:
        Rendered HTML string.
    """
    if template_obj is None:
        template_obj = InvoiceTemplate()

    # Build item rows
    items_rows = ""
    for item in items:
        items_rows += f"""      <tr>
        <td>{_escape_html(item.description)}</td>
        <td class="amount">{item.quantity:g}</td>
        <td class="amount">{format_currency(item.unit_price, invoice.currency)}</td>
        <td class="amount">{item.tax_rate:g}%</td>
        <td class="amount">{format_currency(item.total, invoice.currency)}</td>
      </tr>\n"""

    # Build context
    context = {
        "primary_color": template_obj.primary_color,
        "secondary_color": template_obj.secondary_color,
        "company_name": _escape_html(organization.name),
        "company_email": _escape_html(organization.email),
        "company_phone": _escape_html(organization.phone),
        "company_address": _escape_html(
            f"{organization.address}, {organization.city}, {organization.country}".strip(", ")
        ),
        "company_tax_id": organization.tax_id,
        "invoice_number": _escape_html(invoice.invoice_number),
        "status": invoice.status,
        "status_upper": invoice.status.upper(),
        "client_name": _escape_html(client.name),
        "client_address": _escape_html(client.address),
        "client_city_country": _escape_html(
            f"{client.city}, {client.country}".strip(", ")
        ),
        "client_email": _escape_html(client.email),
        "client_tax_id": client.tax_id,
        "issue_date": invoice.issue_date,
        "due_date": invoice.due_date,
        "currency": invoice.currency,
        "items_rows": items_rows,
        "subtotal": format_currency(invoice.subtotal, invoice.currency),
        "tax_total": format_currency(invoice.tax_total, invoice.currency),
        "discount_total": format_currency(invoice.discount_total, invoice.currency),
        "discount_total_gt_zero": invoice.discount_total > 0,
        "grand_total": format_currency(invoice.total, invoice.currency),
        "payment_info": _escape_html(organization.payment_info) if organization.payment_info else None,
        "notes": _escape_html(invoice.notes) if invoice.notes else None,
        "footer_text": _escape_html(template_obj.footer_text),
    }

    engine = TemplateEngine()
    return engine.render(context)


def _escape_html(text: str) -> str:
    """Escape HTML special characters.

    Args:
        text: Raw text string.

    Returns:
        HTML-escaped string.
    """
    if not text:
        return ""
    return (text
            .replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace('"', "&quot;")
            .replace("'", "&#39;"))

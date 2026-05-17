"""
InvoiceForge - Input Validation

Provides validation functions for emails, phone numbers,
tax IDs, invoice data, and currency codes.
"""

import re
from typing import Tuple, List, Optional
from .models import Invoice, InvoiceItem, Client


# Predefined currency codes (ISO 4217)
VALID_CURRENCY_CODES = {
    "USD", "EUR", "GBP", "JPY", "CNY", "KRW", "INR", "AUD", "CAD", "CHF",
    "HKD", "SGD", "TWD", "NZD", "SEK", "NOK", "DKK", "ZAR", "MXN", "BRL",
    "THB", "MYR", "IDR", "PHP", "VND", "RUB", "TRY", "PLN", "CZK", "HUF",
    "ILS", "CLP", "PEN", "COP", "ARS", "EGP", "NGN", "KES", "SAR", "AED",
    "QAR", "KWD", "BHD", "OMR", "JOD", "LBP", "TND", "MAD", "DZD", "UAH",
}


class ValidationError(Exception):
    """Raised when validation fails."""
    def __init__(self, field: str, message: str):
        self.field = field
        self.message = message
        super().__init__(f"{field}: {message}")


def validate_email(email: str) -> Tuple[bool, str]:
    """Validate an email address format.

    Args:
        email: The email address to validate.

    Returns:
        A tuple of (is_valid, error_message).
    """
    if not email:
        return True, ""  # Email is optional

    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(pattern, email):
        return False, "Invalid email format"
    return True, ""


def validate_phone(phone: str) -> Tuple[bool, str]:
    """Validate a phone number format.

    Allows international formats with +, digits, spaces, hyphens, and parentheses.

    Args:
        phone: The phone number to validate.

    Returns:
        A tuple of (is_valid, error_message).
    """
    if not phone:
        return True, ""  # Phone is optional

    # Strip whitespace for validation
    cleaned = phone.strip()
    if not cleaned:
        return True, ""

    pattern = r'^[\+]?[\d\s\-\(\)]{7,20}$'
    if not re.match(pattern, cleaned):
        return False, "Invalid phone number format"
    return True, ""


def validate_tax_id(tax_id: str) -> Tuple[bool, str]:
    """Validate a tax identification number.

    Supports common formats: EU VAT, US EIN/SSN, China unified social credit code.

    Args:
        tax_id: The tax ID to validate.

    Returns:
        A tuple of (is_valid, error_message).
    """
    if not tax_id:
        return True, ""  # Tax ID is optional

    cleaned = tax_id.strip().upper()

    # EU VAT number format (e.g., DE123456789, GB123456789)
    eu_vat_pattern = r'^[A-Z]{2}\d{8,12}$'
    if re.match(eu_vat_pattern, cleaned):
        return True, ""

    # US EIN format (XX-XXXXXXX)
    us_ein_pattern = r'^\d{2}-\d{7}$'
    if re.match(us_ein_pattern, tax_id):
        return True, ""

    # US SSN format (XXX-XX-XXXX)
    us_ssn_pattern = r'^\d{3}-\d{2}-\d{4}$'
    if re.match(us_ssn_pattern, tax_id):
        return True, ""

    # China unified social credit code (18 characters)
    cn_pattern = r'^[0-9A-HJ-NP-RT-UW-Y]{2}\d{6}[0-9A-HJ-NP-RT-UW-Y]{10}$'
    if re.match(cn_pattern, cleaned):
        return True, ""

    # Generic alphanumeric tax ID (at least 5 characters)
    generic_pattern = r'^[A-Z0-9\-]{5,20}$'
    if re.match(generic_pattern, cleaned):
        return True, ""

    return False, "Invalid tax ID format"


def validate_currency_code(code: str) -> Tuple[bool, str]:
    """Validate an ISO 4217 currency code.

    Args:
        code: The currency code to validate.

    Returns:
        A tuple of (is_valid, error_message).
    """
    if not code:
        return False, "Currency code is required"

    if code.upper() not in VALID_CURRENCY_CODES:
        return False, f"Unsupported currency code: {code}"
    return True, ""


def validate_required_fields(data: dict, fields: List[str]) -> List[str]:
    """Validate that required fields are present and non-empty.

    Args:
        data: Dictionary of field values.
        fields: List of required field names.

    Returns:
        List of error messages for missing fields.
    """
    errors = []
    for f in fields:
        val = data.get(f)
        if val is None or (isinstance(val, str) and not val.strip()):
            errors.append(f"Field '{f}' is required")
    return errors


def validate_client(client: Client) -> List[str]:
    """Validate a Client object.

    Args:
        client: The Client to validate.

    Returns:
        List of validation error messages.
    """
    errors = []

    if not client.name or not client.name.strip():
        errors.append("Client name is required")

    valid, msg = validate_email(client.email)
    if not valid:
        errors.append(f"Email: {msg}")

    valid, msg = validate_phone(client.phone)
    if not valid:
        errors.append(f"Phone: {msg}")

    valid, msg = validate_tax_id(client.tax_id)
    if not valid:
        errors.append(f"Tax ID: {msg}")

    return errors


def validate_invoice_item(item: InvoiceItem) -> List[str]:
    """Validate an InvoiceItem object.

    Args:
        item: The InvoiceItem to validate.

    Returns:
        List of validation error messages.
    """
    errors = []

    if not item.description or not item.description.strip():
        errors.append("Item description is required")

    if item.quantity < 0:
        errors.append("Item quantity cannot be negative")

    if item.unit_price < 0:
        errors.append("Item unit price cannot be negative")

    if item.tax_rate < 0:
        errors.append("Item tax rate cannot be negative")

    if item.discount < 0:
        errors.append("Item discount cannot be negative")

    return errors


def validate_invoice(invoice: Invoice, items: Optional[List[InvoiceItem]] = None) -> List[str]:
    """Validate an Invoice object.

    Args:
        invoice: The Invoice to validate.
        items: Optional list of InvoiceItems to validate.

    Returns:
        List of validation error messages.
    """
    errors = []

    if not invoice.invoice_number or not invoice.invoice_number.strip():
        errors.append("Invoice number is required")

    if invoice.client_id is None:
        errors.append("Client ID is required")

    if invoice.status not in [s.value for s in __import__('invoiceforge.models', fromlist=['InvoiceStatus']).InvoiceStatus]:
        from .models import InvoiceStatus
        errors.append(f"Invalid invoice status: {invoice.status}")

    if not invoice.issue_date:
        errors.append("Issue date is required")

    if not invoice.due_date:
        errors.append("Due date is required")

    # Validate date format
    if invoice.issue_date:
        try:
            from datetime import date
            date.fromisoformat(invoice.issue_date)
        except (ValueError, TypeError):
            errors.append("Invalid issue date format (expected YYYY-MM-DD)")

    if invoice.due_date:
        try:
            from datetime import date
            date.fromisoformat(invoice.due_date)
        except (ValueError, TypeError):
            errors.append("Invalid due date format (expected YYYY-MM-DD)")

    valid, msg = validate_currency_code(invoice.currency)
    if not valid:
        errors.append(f"Currency: {msg}")

    if items is not None:
        if len(items) == 0:
            errors.append("Invoice must have at least one item")
        for i, item in enumerate(items):
            item_errors = validate_invoice_item(item)
            for err in item_errors:
                errors.append(f"Item {i + 1}: {err}")

    return errors


def validate_amount(amount: float) -> Tuple[bool, str]:
    """Validate a monetary amount.

    Args:
        amount: The amount to validate.

    Returns:
        A tuple of (is_valid, error_message).
    """
    if amount < 0:
        return False, "Amount cannot be negative"
    return True, ""

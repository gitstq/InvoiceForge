"""
InvoiceForge - Data Models

Defines all core data models used throughout the application.
Uses Python dataclasses for clean, type-hinted data structures.
"""

from dataclasses import dataclass, field, asdict
from datetime import datetime, date
from enum import Enum
from typing import Optional, List
import json


class InvoiceStatus(str, Enum):
    """Possible statuses for an invoice."""
    DRAFT = "draft"
    SENT = "sent"
    PAID = "paid"
    OVERDUE = "overdue"
    CANCELLED = "cancelled"


class PaymentMethod(str, Enum):
    """Supported payment methods."""
    BANK_TRANSFER = "bank_transfer"
    CREDIT_CARD = "credit_card"
    PAYPAL = "paypal"
    CASH = "cash"
    OTHER = "other"


@dataclass
class Client:
    """Represents a client/customer in the system.

    Attributes:
        id: Unique identifier (None for new clients).
        name: Client's full name or company name.
        email: Client's email address.
        phone: Client's phone number.
        address: Street address.
        city: City name.
        country: Country name or code.
        tax_id: Tax identification number (e.g., VAT number).
        created_at: Timestamp when the client was created.
        updated_at: Timestamp when the client was last updated.
    """
    id: Optional[int] = None
    name: str = ""
    email: str = ""
    phone: str = ""
    address: str = ""
    city: str = ""
    country: str = ""
    tax_id: str = ""
    created_at: Optional[str] = None
    updated_at: Optional[str] = None

    def to_dict(self) -> dict:
        """Convert to dictionary, handling None values and enums."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Client":
        """Create a Client from a dictionary."""
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})

    def __str__(self) -> str:
        return f"Client({self.name}, {self.email})"


@dataclass
class InvoiceItem:
    """Represents a single line item on an invoice.

    Attributes:
        id: Unique identifier (None for new items).
        invoice_id: Foreign key to the parent Invoice.
        description: Item description.
        quantity: Number of units.
        unit_price: Price per unit (before tax).
        tax_rate: Tax rate as a percentage (e.g., 10.0 for 10%).
        discount: Discount amount for this line item.
        total: Pre-calculated total for this item.
    """
    id: Optional[int] = None
    invoice_id: Optional[int] = None
    description: str = ""
    quantity: float = 1.0
    unit_price: float = 0.0
    tax_rate: float = 0.0
    discount: float = 0.0
    total: float = 0.0

    def calculate_total(self) -> float:
        """Calculate the line total: (quantity * unit_price - discount) * (1 + tax_rate/100)."""
        base = (self.quantity * self.unit_price) - self.discount
        self.total = round(base * (1 + self.tax_rate / 100), 2)
        return self.total

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "InvoiceItem":
        """Create an InvoiceItem from a dictionary."""
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})


@dataclass
class Invoice:
    """Represents an invoice document.

    Attributes:
        id: Unique identifier (None for new invoices).
        invoice_number: Human-readable invoice number (e.g., "INV-001").
        client_id: Foreign key to the Client.
        status: Current status of the invoice.
        issue_date: Date the invoice was issued (ISO format string).
        due_date: Date the invoice is due (ISO format string).
        currency: ISO 4217 currency code (e.g., "USD", "CNY").
        notes: Additional notes or terms.
        subtotal: Sum of item totals before tax.
        tax_total: Sum of all taxes.
        discount_total: Total discount amount.
        total: Final amount due.
        created_at: Timestamp when the invoice was created.
        updated_at: Timestamp when the invoice was last updated.
    """
    id: Optional[int] = None
    invoice_number: str = ""
    client_id: Optional[int] = None
    status: str = InvoiceStatus.DRAFT.value
    issue_date: str = ""
    due_date: str = ""
    currency: str = "USD"
    notes: str = ""
    subtotal: float = 0.0
    tax_total: float = 0.0
    discount_total: float = 0.0
    total: float = 0.0
    created_at: Optional[str] = None
    updated_at: Optional[str] = None

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Invoice":
        """Create an Invoice from a dictionary."""
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})

    def __str__(self) -> str:
        return f"Invoice({self.invoice_number}, {self.status}, {self.total})"


@dataclass
class Payment:
    """Represents a payment received for an invoice.

    Attributes:
        id: Unique identifier (None for new payments).
        invoice_id: Foreign key to the Invoice.
        amount: Payment amount.
        method: Payment method used.
        reference: Payment reference or transaction ID.
        paid_at: Timestamp when the payment was made.
    """
    id: Optional[int] = None
    invoice_id: Optional[int] = None
    amount: float = 0.0
    method: str = PaymentMethod.BANK_TRANSFER.value
    reference: str = ""
    paid_at: Optional[str] = None

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Payment":
        """Create a Payment from a dictionary."""
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})


@dataclass
class Organization:
    """Represents the user's own organization/company.

    Attributes:
        id: Unique identifier.
        name: Organization name.
        email: Contact email.
        phone: Contact phone.
        address: Street address.
        city: City name.
        country: Country name or code.
        tax_id: Tax identification number.
        logo_path: Path to logo image file.
        payment_info: Bank account or payment instructions (multiline text).
    """
    id: Optional[int] = None
    name: str = ""
    email: str = ""
    phone: str = ""
    address: str = ""
    city: str = ""
    country: str = ""
    tax_id: str = ""
    logo_path: str = ""
    payment_info: str = ""

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Organization":
        """Create an Organization from a dictionary."""
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})


@dataclass
class InvoiceTemplate:
    """Represents a customizable invoice template.

    Attributes:
        id: Unique identifier.
        name: Template name.
        primary_color: Primary color hex code (e.g., "#1a73e8").
        secondary_color: Secondary color hex code.
        font_size: Base font size in points.
        show_logo: Whether to show the organization logo.
        show_payment_info: Whether to show payment information.
        show_tax_id: Whether to show tax identification numbers.
        footer_text: Custom footer text.
    """
    id: Optional[int] = None
    name: str = "Default"
    primary_color: str = "#1a73e8"
    secondary_color: str = "#f8f9fa"
    font_size: int = 10
    show_logo: bool = True
    show_payment_info: bool = True
    show_tax_id: bool = True
    show_status: bool = False
    footer_text: str = "Thank you for your business!"

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "InvoiceTemplate":
        """Create an InvoiceTemplate from a dictionary."""
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})

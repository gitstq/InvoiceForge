"""
InvoiceForge - Tax Calculation Engine

Supports multiple tax rates, compound tax calculation,
tax-inclusive and tax-exclusive pricing, and predefined tax profiles.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple


@dataclass
class TaxRate:
    """Represents a single tax rate.

    Attributes:
        name: Name of the tax (e.g., "VAT", "Sales Tax").
        rate: Tax rate as a percentage (e.g., 19.0 for 19%).
        compound: Whether this tax is compounded on top of previous taxes.
    """
    name: str
    rate: float
    compound: bool = False

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {"name": self.name, "rate": self.rate, "compound": self.compound}


@dataclass
class TaxCalculation:
    """Result of a tax calculation.

    Attributes:
        subtotal: Original amount before tax.
        tax_amounts: List of (tax_name, rate, amount) tuples.
        total_tax: Sum of all tax amounts.
        total: Final total including tax.
    """
    subtotal: float
    tax_amounts: List[Tuple[str, float, float]] = field(default_factory=list)
    total_tax: float = 0.0
    total: float = 0.0

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "subtotal": self.subtotal,
            "tax_amounts": [
                {"name": name, "rate": rate, "amount": amount}
                for name, rate, amount in self.tax_amounts
            ],
            "total_tax": self.total_tax,
            "total": self.total,
        }


# Predefined tax profiles for different regions
TAX_PROFILES: Dict[str, List[TaxRate]] = {
    "US_CA": [
        TaxRate("State Sales Tax", 8.25),
    ],
    "US_NY": [
        TaxRate("State Sales Tax", 4.0),
        TaxRate("City Sales Tax", 4.5),
    ],
    "DE_STANDARD": [
        TaxRate("USt", 19.0),
    ],
    "DE_REDUCED": [
        TaxRate("USt", 7.0),
    ],
    "FR_STANDARD": [
        TaxRate("TVA", 20.0),
    ],
    "FR_REDUCED": [
        TaxRate("TVA", 10.0),
    ],
    "UK_STANDARD": [
        TaxRate("VAT", 20.0),
    ],
    "UK_REDUCED": [
        TaxRate("VAT", 5.0),
    ],
    "CN_GENERAL": [
        TaxRate("VAT", 13.0),
    ],
    "CN_SMALL": [
        TaxRate("VAT", 3.0),
    ],
    "CN_SERVICES": [
        TaxRate("VAT", 6.0),
    ],
    "JP_STANDARD": [
        TaxRate("Consumption Tax", 10.0),
    ],
    "JP_REDUCED": [
        TaxRate("Consumption Tax", 8.0),
    ],
    "KR_STANDARD": [
        TaxRate("VAT", 10.0),
    ],
    "AU_GST": [
        TaxRate("GST", 10.0),
    ],
    "CA_GST": [
        TaxRate("GST", 5.0),
    ],
    "CA_QST": [
        TaxRate("GST", 5.0),
        TaxRate("QST", 9.975, compound=True),
    ],
    "IN_GST": [
        TaxRate("GST", 18.0),
    ],
    "SG_GST": [
        TaxRate("GST", 9.0),
    ],
    "BR_ICMS": [
        TaxRate("ICMS", 18.0),
    ],
    "ZERO": [],
}


def calculate_tax(subtotal: float, tax_rates: List[TaxRate],
                  tax_inclusive: bool = False) -> TaxCalculation:
    """Calculate tax for a given subtotal.

    Args:
        subtotal: The amount before tax.
        tax_rates: List of TaxRate objects to apply.
        tax_inclusive: If True, the subtotal already includes tax.
            The function will back-calculate the tax amounts.

    Returns:
        A TaxCalculation object with detailed breakdown.
    """
    result = TaxCalculation(subtotal=subtotal)

    if not tax_rates:
        result.total = subtotal
        return result

    if tax_inclusive:
        # Back-calculate: find pre-tax amount from tax-inclusive total
        # For compound taxes, we need to reverse the calculation
        pre_tax = subtotal
        for tax_rate in reversed(tax_rates):
            if tax_rate.compound:
                pre_tax = pre_tax / (1 + tax_rate.rate / 100)
            else:
                pre_tax = pre_tax / (1 + tax_rate.rate / 100)

        # Now calculate forward from pre-tax amount
        base = pre_tax
        for tax_rate in tax_rates:
            if tax_rate.compound:
                # Compound: tax is calculated on (base + previous taxes)
                current_total = base + sum(a for _, _, a in result.tax_amounts)
                tax_amount = round(current_total * tax_rate.rate / 100, 2)
            else:
                # Non-compound: tax is calculated on original base only
                tax_amount = round(base * tax_rate.rate / 100, 2)

            result.tax_amounts.append((tax_rate.name, tax_rate.rate, tax_amount))

        result.total_tax = round(sum(a for _, _, a in result.tax_amounts), 2)
        result.subtotal = round(pre_tax, 2)
        result.total = round(result.subtotal + result.total_tax, 2)
    else:
        # Tax-exclusive: straightforward calculation
        base = subtotal
        for tax_rate in tax_rates:
            if tax_rate.compound:
                # Compound: tax is calculated on (base + previous taxes)
                current_total = base + sum(a for _, _, a in result.tax_amounts)
                tax_amount = round(current_total * tax_rate.rate / 100, 2)
            else:
                # Non-compound: tax is calculated on original base only
                tax_amount = round(base * tax_rate.rate / 100, 2)

            result.tax_amounts.append((tax_rate.name, tax_rate.rate, tax_amount))

        result.total_tax = round(sum(a for _, _, a in result.tax_amounts), 2)
        result.total = round(subtotal + result.total_tax, 2)

    return result


def calculate_item_tax(quantity: float, unit_price: float, discount: float,
                       tax_rates: List[TaxRate],
                       tax_inclusive: bool = False) -> TaxCalculation:
    """Calculate tax for a single invoice item.

    Args:
        quantity: Number of units.
        unit_price: Price per unit.
        discount: Discount amount for this item.
        tax_rates: List of TaxRate objects to apply.
        tax_inclusive: If True, prices include tax.

    Returns:
        A TaxCalculation object.
    """
    base_amount = round(quantity * unit_price - discount, 2)
    if base_amount < 0:
        base_amount = 0.0
    return calculate_tax(base_amount, tax_rates, tax_inclusive)


def calculate_invoice_totals(items: List[dict], global_discount: float = 0.0,
                             tax_inclusive: bool = False) -> dict:
    """Calculate totals for an entire invoice.

    Args:
        items: List of item dicts, each with keys:
            quantity, unit_price, discount, tax_rate (single rate as float).
        global_discount: Additional discount applied to the whole invoice.
        tax_inclusive: If True, prices include tax.

    Returns:
        Dictionary with keys: subtotal, tax_total, discount_total, total.
    """
    subtotal = 0.0
    tax_total = 0.0

    for item in items:
        qty = item.get("quantity", 1)
        price = item.get("unit_price", 0)
        disc = item.get("discount", 0)
        rate = item.get("tax_rate", 0)

        line_base = round(qty * price - disc, 2)
        if line_base < 0:
            line_base = 0.0

        if tax_inclusive:
            # Back-calculate tax from inclusive price
            if rate > 0:
                pre_tax = round(line_base / (1 + rate / 100), 2)
                tax_amount = round(line_base - pre_tax, 2)
                subtotal += pre_tax
                tax_total += tax_amount
            else:
                subtotal += line_base
        else:
            tax_amount = round(line_base * rate / 100, 2)
            subtotal += line_base
            tax_total += tax_amount

    subtotal = round(subtotal, 2)
    tax_total = round(tax_total, 2)
    discount_total = round(global_discount, 2)
    total = round(subtotal + tax_total - discount_total, 2)

    if total < 0:
        total = 0.0

    return {
        "subtotal": subtotal,
        "tax_total": tax_total,
        "discount_total": discount_total,
        "total": total,
    }


def get_tax_profile(name: str) -> Optional[List[TaxRate]]:
    """Get a predefined tax profile by name.

    Args:
        name: Profile name (e.g., "CN_GENERAL", "DE_STANDARD").

    Returns:
        List of TaxRate objects, or None if not found.
    """
    profile = TAX_PROFILES.get(name.upper())
    if profile is None:
        return None
    # Return copies to prevent mutation
    return [TaxRate(t.name, t.rate, t.compound) for t in profile]


def list_tax_profiles() -> Dict[str, List[dict]]:
    """List all available tax profiles.

    Returns:
        Dictionary mapping profile names to lists of tax rate dicts.
    """
    return {
        name: [t.to_dict() for t in rates]
        for name, rates in TAX_PROFILES.items()
    }

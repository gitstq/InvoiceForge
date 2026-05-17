"""
InvoiceForge - Currency Support

Provides multi-currency support with manual exchange rate management.
Supports 50+ currencies with symbols, decimal places, and formatting info.
No external API calls - exchange rates are set manually.
"""

from typing import Dict, Optional, Tuple


class CurrencyInfo:
    """Information about a currency.

    Attributes:
        code: ISO 4217 currency code.
        name: Full name of the currency.
        symbol: Currency symbol (e.g., "$", "EUR", "CNY").
        decimal_places: Number of decimal places for this currency.
        symbol_position: Where to place the symbol ('before' or 'after').
        space_between: Whether to put a space between symbol and number.
    """

    def __init__(self, code: str, name: str, symbol: str,
                 decimal_places: int = 2, symbol_position: str = "before",
                 space_between: bool = False):
        self.code = code
        self.name = name
        self.symbol = symbol
        self.decimal_places = decimal_places
        self.symbol_position = symbol_position
        self.space_between = space_between


# Currency database: 50+ currencies
CURRENCIES: Dict[str, CurrencyInfo] = {
    # Major currencies
    "USD": CurrencyInfo("USD", "US Dollar", "$", 2, "before", False),
    "EUR": CurrencyInfo("EUR", "Euro", "\u20ac", 2, "before", False),
    "GBP": CurrencyInfo("GBP", "British Pound", "\u00a3", 2, "before", False),
    "JPY": CurrencyInfo("JPY", "Japanese Yen", "\u00a5", 0, "before", True),
    "CNY": CurrencyInfo("CNY", "Chinese Yuan", "\u00a5", 2, "before", False),
    "KRW": CurrencyInfo("KRW", "South Korean Won", "\u20a9", 0, "before", True),
    "INR": CurrencyInfo("INR", "Indian Rupee", "\u20b9", 2, "before", True),
    "AUD": CurrencyInfo("AUD", "Australian Dollar", "A$", 2, "before", False),
    "CAD": CurrencyInfo("CAD", "Canadian Dollar", "C$", 2, "before", False),
    "CHF": CurrencyInfo("CHF", "Swiss Franc", "CHF", 2, "before", True),
    "HKD": CurrencyInfo("HKD", "Hong Kong Dollar", "HK$", 2, "before", False),
    "SGD": CurrencyInfo("SGD", "Singapore Dollar", "S$", 2, "before", False),
    "TWD": CurrencyInfo("TWD", "Taiwan Dollar", "NT$", 2, "before", False),
    "NZD": CurrencyInfo("NZD", "New Zealand Dollar", "NZ$", 2, "before", False),
    # Scandinavian currencies
    "SEK": CurrencyInfo("SEK", "Swedish Krona", "kr", 2, "after", True),
    "NOK": CurrencyInfo("NOK", "Norwegian Krone", "kr", 2, "after", True),
    "DKK": CurrencyInfo("DKK", "Danish Krone", "kr", 2, "before", True),
    # European currencies
    "PLN": CurrencyInfo("PLN", "Polish Zloty", "z\u0142", 2, "after", True),
    "CZK": CurrencyInfo("CZK", "Czech Koruna", "K\u010d", 2, "after", True),
    "HUF": CurrencyInfo("HUF", "Hungarian Forint", "Ft", 2, "after", True),
    "RON": CurrencyInfo("RON", "Romanian Leu", "lei", 2, "after", True),
    "BGN": CurrencyInfo("BGN", "Bulgarian Lev", "лв", 2, "after", True),
    "HRK": CurrencyInfo("HRK", "Croatian Kuna", "kn", 2, "after", True),
    "RUB": CurrencyInfo("RUB", "Russian Ruble", "\u20bd", 2, "before", False),
    "UAH": CurrencyInfo("UAH", "Ukrainian Hryvnia", "\u20b4", 2, "before", False),
    "TRY": CurrencyInfo("TRY", "Turkish Lira", "\u20ba", 2, "before", False),
    # Americas
    "MXN": CurrencyInfo("MXN", "Mexican Peso", "MX$", 2, "before", False),
    "BRL": CurrencyInfo("BRL", "Brazilian Real", "R$", 2, "before", False),
    "ARS": CurrencyInfo("ARS", "Argentine Peso", "AR$", 2, "before", False),
    "CLP": CurrencyInfo("CLP", "Chilean Peso", "CL$", 0, "before", False),
    "COP": CurrencyInfo("COP", "Colombian Peso", "COL$", 2, "before", False),
    "PEN": CurrencyInfo("PEN", "Peruvian Sol", "S/.", 2, "before", False),
    # Middle East
    "ILS": CurrencyInfo("ILS", "Israeli Shekel", "\u20aa", 2, "before", False),
    "SAR": CurrencyInfo("SAR", "Saudi Riyal", "SAR", 2, "before", True),
    "AED": CurrencyInfo("AED", "UAE Dirham", "AED", 2, "before", True),
    "QAR": CurrencyInfo("QAR", "Qatari Riyal", "QR", 2, "before", True),
    "KWD": CurrencyInfo("KWD", "Kuwaiti Dinar", "KD", 3, "before", True),
    "BHD": CurrencyInfo("BHD", "Bahraini Dinar", "BD", 3, "before", True),
    "OMR": CurrencyInfo("OMR", "Omani Rial", "OMR", 3, "before", True),
    "JOD": CurrencyInfo("JOD", "Jordanian Dinar", "JD", 3, "before", True),
    # Africa
    "ZAR": CurrencyInfo("ZAR", "South African Rand", "R", 2, "before", False),
    "EGP": CurrencyInfo("EGP", "Egyptian Pound", "E\u00a3", 2, "before", False),
    "NGN": CurrencyInfo("NGN", "Nigerian Naira", "\u20a6", 2, "before", False),
    "KES": CurrencyInfo("KES", "Kenyan Shilling", "KSh", 2, "before", False),
    # Asia
    "THB": CurrencyInfo("THB", "Thai Baht", "\u0e3f", 2, "before", False),
    "MYR": CurrencyInfo("MYR", "Malaysian Ringgit", "RM", 2, "before", False),
    "IDR": CurrencyInfo("IDR", "Indonesian Rupiah", "Rp", 0, "before", False),
    "PHP": CurrencyInfo("PHP", "Philippine Peso", "\u20b1", 2, "before", False),
    "VND": CurrencyInfo("VND", "Vietnamese Dong", "\u20ab", 0, "after", True),
    "PKR": CurrencyInfo("PKR", "Pakistani Rupee", "Rs", 2, "before", True),
    "BDT": CurrencyInfo("BDT", "Bangladeshi Taka", "\u09f3", 2, "before", False),
    # North Africa / Middle East
    "MAD": CurrencyInfo("MAD", "Moroccan Dirham", "MAD", 2, "before", True),
    "DZD": CurrencyInfo("DZD", "Algerian Dinar", "DA", 2, "after", True),
    "TND": CurrencyInfo("TND", "Tunisian Dinar", "DT", 3, "after", True),
    "LBP": CurrencyInfo("LBP", "Lebanese Pound", "LBP", 2, "before", True),
}


class CurrencyConverter:
    """Handles currency conversion with manually set exchange rates.

    Exchange rates are relative to a base currency (default: USD).
    All rates must be set manually by the user.
    """

    def __init__(self, base_currency: str = "USD"):
        """Initialize the converter.

        Args:
            base_currency: The base currency for exchange rates.
        """
        self.base_currency = base_currency.upper()
        self._rates: Dict[str, float] = {self.base_currency: 1.0}

    def set_rate(self, currency: str, rate: float) -> None:
        """Set the exchange rate for a currency.

        The rate represents how many units of the currency equal 1 unit of the base currency.

        Args:
            currency: ISO 4217 currency code.
            rate: Exchange rate relative to base currency.

        Raises:
            ValueError: If the currency code is invalid or rate is not positive.
        """
        currency = currency.upper()
        if currency not in CURRENCIES:
            raise ValueError(f"Unknown currency: {currency}")
        if rate <= 0:
            raise ValueError("Exchange rate must be positive")
        self._rates[currency] = rate

    def get_rate(self, currency: str) -> Optional[float]:
        """Get the exchange rate for a currency.

        Args:
            currency: ISO 4217 currency code.

        Returns:
            The exchange rate, or None if not set.
        """
        return self._rates.get(currency.upper())

    def convert(self, amount: float, from_currency: str, to_currency: str) -> float:
        """Convert an amount from one currency to another.

        Args:
            amount: The amount to convert.
            from_currency: Source currency code.
            to_currency: Target currency code.

        Returns:
            The converted amount.

        Raises:
            ValueError: If exchange rates are not available for either currency.
        """
        from_currency = from_currency.upper()
        to_currency = to_currency.upper()

        if from_currency == to_currency:
            return amount

        from_rate = self._rates.get(from_currency)
        to_rate = self._rates.get(to_currency)

        if from_rate is None:
            raise ValueError(f"No exchange rate set for {from_currency}")
        if to_rate is None:
            raise ValueError(f"No exchange rate set for {to_currency}")

        # Convert: amount in from_currency -> base_currency -> to_currency
        base_amount = amount / from_rate
        return round(base_amount * to_rate, 6)

    def get_all_rates(self) -> Dict[str, float]:
        """Get all configured exchange rates.

        Returns:
            Dictionary mapping currency codes to rates.
        """
        return dict(self._rates)

    def remove_rate(self, currency: str) -> None:
        """Remove an exchange rate.

        Args:
            currency: ISO 4217 currency code.

        Raises:
            ValueError: If trying to remove the base currency rate.
        """
        currency = currency.upper()
        if currency == self.base_currency:
            raise ValueError("Cannot remove base currency rate")
        self._rates.pop(currency, None)


def get_currency_info(code: str) -> Optional[CurrencyInfo]:
    """Get information about a currency.

    Args:
        code: ISO 4217 currency code.

    Returns:
        CurrencyInfo object, or None if the code is not found.
    """
    return CURRENCIES.get(code.upper())


def list_currencies() -> Dict[str, CurrencyInfo]:
    """List all supported currencies.

    Returns:
        Dictionary mapping currency codes to CurrencyInfo objects.
    """
    return dict(CURRENCIES)


def format_currency(amount: float, code: str) -> str:
    """Format a monetary amount with the appropriate currency symbol.

    Args:
        amount: The monetary amount.
        code: ISO 4217 currency code.

    Returns:
        Formatted currency string (e.g., "$1,234.56", "1.234,56 EUR").
    """
    info = CURRENCIES.get(code.upper())
    if info is None:
        return f"{code} {amount:.2f}"

    # Format the number with appropriate decimal places
    formatted = f"{amount:,.{info.decimal_places}f}"

    space = " " if info.space_between else ""
    if info.symbol_position == "before":
        return f"{info.symbol}{space}{formatted}"
    else:
        return f"{formatted}{space}{info.symbol}"

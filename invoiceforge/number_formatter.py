"""
InvoiceForge - Number Formatting

Provides number and currency formatting for multiple locales.
Supports different decimal separators, thousand separators, and currency placements.
"""

from typing import Optional


class LocaleFormat:
    """Defines formatting rules for a locale.

    Attributes:
        code: Locale code (e.g., "en_US", "zh_CN").
        decimal_separator: Character used for decimal point.
        thousand_separator: Character used for thousands grouping.
        grouping_size: Number of digits per group (from right).
        currency_symbol_position: 'before' or 'after'.
        space_before_symbol: Whether to add space before the currency symbol.
        space_after_symbol: Whether to add space after the currency symbol.
    """

    def __init__(self, code: str, decimal_separator: str = ".",
                 thousand_separator: str = ",", grouping_size: int = 3,
                 currency_symbol_position: str = "before",
                 space_before_symbol: bool = False,
                 space_after_symbol: bool = False):
        self.code = code
        self.decimal_separator = decimal_separator
        self.thousand_separator = thousand_separator
        self.grouping_size = grouping_size
        self.currency_symbol_position = currency_symbol_position
        self.space_before_symbol = space_before_symbol
        self.space_after_symbol = space_after_symbol


# Predefined locale formats
LOCALES = {
    "en_US": LocaleFormat("en_US", ".", ",", 3, "before", False, False),
    "en_GB": LocaleFormat("en_GB", ".", ",", 3, "before", False, True),
    "zh_CN": LocaleFormat("zh_CN", ".", ",", 3, "before", True, False),
    "zh_TW": LocaleFormat("zh_TW", ".", ",", 3, "before", True, False),
    "ja_JP": LocaleFormat("ja_JP", ".", ",", 3, "before", False, True),
    "ko_KR": LocaleFormat("ko_KR", ".", ",", 3, "before", False, True),
    "de_DE": LocaleFormat("de_DE", ",", ".", 3, "before", True, False),
    "de_AT": LocaleFormat("de_AT", ",", ".", 3, "before", True, False),
    "de_CH": LocaleFormat("de_CH", ".", "'", 3, "before", True, False),
    "fr_FR": LocaleFormat("fr_FR", ",", " ", 3, "before", True, False),
    "fr_CA": LocaleFormat("fr_CA", ",", " ", 3, "before", True, False),
    "es_ES": LocaleFormat("es_ES", ",", ".", 3, "before", True, False),
    "es_MX": LocaleFormat("es_MX", ".", ",", 3, "before", False, False),
    "it_IT": LocaleFormat("it_IT", ",", ".", 3, "before", True, False),
    "pt_BR": LocaleFormat("pt_BR", ",", ".", 3, "before", True, False),
    "pt_PT": LocaleFormat("pt_PT", ",", " ", 3, "before", True, False),
    "nl_NL": LocaleFormat("nl_NL", ",", ".", 3, "before", True, False),
    "ru_RU": LocaleFormat("ru_RU", ",", " ", 3, "before", True, False),
    "sv_SE": LocaleFormat("sv_SE", ",", " ", 3, "after", True, False),
    "no_NO": LocaleFormat("no_NO", ",", " ", 3, "before", True, False),
    "da_DK": LocaleFormat("da_DK", ",", ".", 3, "before", True, False),
    "pl_PL": LocaleFormat("pl_PL", ",", " ", 3, "after", True, False),
    "tr_TR": LocaleFormat("tr_TR", ",", ".", 3, "before", True, False),
    "ar_SA": LocaleFormat("ar_SA", ".", ",", 3, "before", True, False),
    "hi_IN": LocaleFormat("hi_IN", ".", ",", 3, "before", True, False),
    "th_TH": LocaleFormat("th_TH", ".", ",", 3, "before", True, False),
    "vi_VN": LocaleFormat("vi_VN", ",", ".", 3, "after", True, False),
    "id_ID": LocaleFormat("id_ID", ",", ".", 3, "before", True, False),
}


def format_number(value: float, decimal_places: int = 2,
                  locale: str = "en_US") -> str:
    """Format a number according to locale conventions.

    Args:
        value: The number to format.
        decimal_places: Number of decimal places.
        locale: Locale code (e.g., "en_US", "zh_CN").

    Returns:
        Formatted number string.
    """
    loc = LOCALES.get(locale, LOCALES["en_US"])

    # Split into integer and decimal parts
    if decimal_places == 0:
        int_part = str(int(round(value)))
        dec_part = ""
    else:
        formatted = f"{value:.{decimal_places}f}"
        if "." in formatted:
            int_part, dec_part = formatted.split(".", 1)
        else:
            int_part = formatted
            dec_part = "0" * decimal_places

    # Add thousand separators to integer part
    int_part = _add_grouping(int_part, loc.grouping_size, loc.thousand_separator)

    # Combine
    if dec_part:
        return f"{int_part}{loc.decimal_separator}{dec_part}"
    return int_part


def format_currency(amount: float, currency_code: str,
                    locale: str = "en_US", symbol: Optional[str] = None) -> str:
    """Format a monetary amount with currency symbol for a given locale.

    Args:
        amount: The monetary amount.
        currency_code: ISO 4217 currency code.
        locale: Locale code for formatting.
        symbol: Optional custom currency symbol. If None, uses currency.py defaults.

    Returns:
        Formatted currency string.
    """
    from .currency import CURRENCIES

    loc = LOCALES.get(locale, LOCALES["en_US"])

    # Get currency info for decimal places
    curr_info = CURRENCIES.get(currency_code.upper())
    if curr_info:
        decimal_places = curr_info.decimal_places
        if symbol is None:
            symbol = curr_info.symbol
            # Override locale settings with currency-specific ones
            if curr_info.symbol_position == "after":
                loc = LocaleFormat(
                    loc.code, loc.decimal_separator, loc.thousand_separator,
                    loc.grouping_size, "after", loc.space_before_symbol,
                    loc.space_after_symbol or curr_info.space_between
                )
            elif curr_info.space_between:
                loc = LocaleFormat(
                    loc.code, loc.decimal_separator, loc.thousand_separator,
                    loc.grouping_size, loc.currency_symbol_position,
                    loc.space_before_symbol, True
                )
    else:
        decimal_places = 2
        if symbol is None:
            symbol = currency_code

    formatted_num = format_number(amount, decimal_places, locale)

    space_b = " " if loc.space_before_symbol else ""
    space_a = " " if loc.space_after_symbol else ""

    if loc.currency_symbol_position == "before":
        return f"{space_b}{symbol}{space_a}{formatted_num}"
    else:
        return f"{formatted_num}{space_a}{symbol}"


def format_percentage(value: float, decimal_places: int = 1,
                      locale: str = "en_US") -> str:
    """Format a percentage value.

    Args:
        value: The percentage value (e.g., 10.5 for 10.5%).
        decimal_places: Number of decimal places.
        locale: Locale code for number formatting.

    Returns:
        Formatted percentage string.
    """
    formatted = format_number(value, decimal_places, locale)
    return f"{formatted}%"


def parse_number(value: str, locale: str = "en_US") -> float:
    """Parse a locale-formatted number string into a float.

    Args:
        value: The formatted number string.
        locale: Locale code that was used for formatting.

    Returns:
        The parsed float value.

    Raises:
        ValueError: If the string cannot be parsed.
    """
    loc = LOCALES.get(locale, LOCALES["en_US"])

    # Remove thousand separators
    cleaned = value.replace(loc.thousand_separator, "")

    # Replace decimal separator with '.'
    cleaned = cleaned.replace(loc.decimal_separator, ".")

    try:
        return float(cleaned)
    except ValueError:
        raise ValueError(f"Cannot parse number: {value}")


def _add_grouping(int_str: str, group_size: int, separator: str) -> str:
    """Add thousand grouping separators to an integer string.

    Args:
        int_str: Integer part as string (may be negative).
        group_size: Number of digits per group.
        separator: Separator character.

    Returns:
        String with grouping separators added.
    """
    negative = int_str.startswith("-")
    if negative:
        int_str = int_str[1:]

    if len(int_str) <= group_size:
        result = int_str
    else:
        groups = []
        while int_str:
            groups.append(int_str[-group_size:])
            int_str = int_str[:-group_size]
        result = separator.join(reversed(groups))

    if negative:
        result = "-" + result

    return result

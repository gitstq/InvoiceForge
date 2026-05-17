"""
InvoiceForge - Configuration Management

Manages application configuration stored in a JSON file.
Default config location: ~/.invoiceforge/config.json
"""

import json
import os
from typing import Dict, Any, Optional
from pathlib import Path


DEFAULT_CONFIG = {
    "database_path": "~/.invoiceforge/invoiceforge.db",
    "server_host": "0.0.0.0",
    "server_port": 8080,
    "default_currency": "USD",
    "default_tax_rate": 0.0,
    "locale": "en_US",
    "organization": {
        "name": "",
        "email": "",
        "phone": "",
        "address": "",
        "city": "",
        "country": "",
        "tax_id": "",
        "logo_path": "",
        "payment_info": "",
    },
    "exchange_rates": {
        "USD": 1.0,
    },
}


class Config:
    """Manages InvoiceForge configuration.

    Handles loading, saving, and accessing configuration values.
    Config is stored as JSON in ~/.invoiceforge/config.json by default.
    """

    def __init__(self, config_path: Optional[str] = None):
        """Initialize configuration.

        Args:
            config_path: Path to the config file. If None, uses default location.
        """
        if config_path is None:
            self.config_dir = Path.home() / ".invoiceforge"
        else:
            self.config_dir = Path(config_path).parent

        self.config_path = Path(config_path) if config_path else self.config_dir / "config.json"
        self._data: Dict[str, Any] = {}
        self.load()

    def load(self) -> None:
        """Load configuration from file.

        If the file doesn't exist, creates it with default values.
        """
        if self.config_path.exists():
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    self._data = json.load(f)
                # Merge with defaults for any missing keys
                self._merge_defaults()
            except (json.JSONDecodeError, IOError):
                self._data = dict(DEFAULT_CONFIG)
                self.save()
        else:
            self._data = dict(DEFAULT_CONFIG)
            self.save()

    def save(self) -> None:
        """Save current configuration to file.

        Creates the config directory if it doesn't exist.
        """
        self.config_dir.mkdir(parents=True, exist_ok=True)
        with open(self.config_path, "w", encoding="utf-8") as f:
            json.dump(self._data, f, indent=2, ensure_ascii=False)

    def get(self, key: str, default: Any = None) -> Any:
        """Get a configuration value.

        Args:
            key: Configuration key (supports dot notation for nested keys).
            default: Default value if key is not found.

        Returns:
            The configuration value, or default if not found.
        """
        keys = key.split(".")
        value = self._data
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        return value

    def set(self, key: str, value: Any) -> None:
        """Set a configuration value.

        Args:
            key: Configuration key (supports dot notation for nested keys).
            value: Value to set.
        """
        keys = key.split(".")
        data = self._data
        for k in keys[:-1]:
            if k not in data or not isinstance(data[k], dict):
                data[k] = {}
            data = data[k]
        data[keys[-1]] = value

    def get_database_path(self) -> str:
        """Get the resolved database file path.

        Returns:
            Absolute path to the SQLite database file.
        """
        db_path = self.get("database_path", DEFAULT_CONFIG["database_path"])
        return os.path.expanduser(db_path)

    def get_server_port(self) -> int:
        """Get the configured server port.

        Returns:
            Server port number.
        """
        return int(self.get("server_port", DEFAULT_CONFIG["server_port"]))

    def get_server_host(self) -> str:
        """Get the configured server host.

        Returns:
            Server host address.
        """
        return self.get("server_host", DEFAULT_CONFIG["server_host"])

    def get_default_currency(self) -> str:
        """Get the default currency code.

        Returns:
            ISO 4217 currency code.
        """
        return self.get("default_currency", DEFAULT_CONFIG["default_currency"])

    def get_default_tax_rate(self) -> float:
        """Get the default tax rate.

        Returns:
            Default tax rate as a percentage.
        """
        return float(self.get("default_tax_rate", DEFAULT_CONFIG["default_tax_rate"]))

    def get_locale(self) -> str:
        """Get the configured locale.

        Returns:
            Locale code string.
        """
        return self.get("locale", DEFAULT_CONFIG["locale"])

    def get_organization(self) -> Dict[str, Any]:
        """Get organization configuration.

        Returns:
            Dictionary with organization settings.
        """
        org = self.get("organization", {})
        # Ensure all keys exist
        for key, val in DEFAULT_CONFIG["organization"].items():
            if key not in org:
                org[key] = val
        return org

    def set_organization(self, org_data: Dict[str, Any]) -> None:
        """Set organization configuration.

        Args:
            org_data: Dictionary with organization settings.
        """
        self.set("organization", org_data)

    def get_exchange_rates(self) -> Dict[str, float]:
        """Get configured exchange rates.

        Returns:
            Dictionary mapping currency codes to rates.
        """
        return self.get("exchange_rates", {"USD": 1.0})

    def set_exchange_rate(self, currency: str, rate: float) -> None:
        """Set an exchange rate.

        Args:
            currency: ISO 4217 currency code.
            rate: Exchange rate relative to base currency.
        """
        rates = self.get_exchange_rates()
        rates[currency.upper()] = rate
        self.set("exchange_rates", rates)

    def _merge_defaults(self) -> None:
        """Merge current config with defaults to ensure all keys exist."""
        for key, value in DEFAULT_CONFIG.items():
            if key not in self._data:
                self._data[key] = value
            elif isinstance(value, dict) and isinstance(self._data[key], dict):
                for sub_key, sub_value in value.items():
                    if sub_key not in self._data[key]:
                        self._data[key][sub_key] = sub_value

    def to_dict(self) -> Dict[str, Any]:
        """Get the full configuration as a dictionary.

        Returns:
            Complete configuration dictionary.
        """
        return dict(self._data)

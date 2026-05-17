# InvoiceForge

A lightweight, open-source invoice and billing management engine.

## Features

- **CLI Tool**: Full command-line interface for managing invoices
- **Web Dashboard**: Modern single-page web application
- **PDF Generation**: Create professional PDF invoices (zero external deps)
- **Multi-currency**: Support for 50+ currencies
- **Tax Engine**: Multiple tax rates, compound tax, predefined profiles
- **REST API**: Built-in HTTP API server
- **Zero Dependencies**: Uses only Python standard library

## Quick Start

```bash
# Install
pip install -e .

# Setup wizard
invoiceforge setup

# Start web server
invoiceforge serve

# Create invoice
invoiceforge create-invoice --client "Acme Corp"

# List invoices
invoiceforge list invoices

# Generate PDF
invoiceforge pdf 1

# View stats
invoiceforge stats
```

## Commands

| Command | Description |
|---------|-------------|
| `invoiceforge serve` | Start web server (default port 8080) |
| `invoiceforge setup` | Initial organization setup wizard |
| `invoiceforge create-invoice` | Create a new invoice |
| `invoiceforge list invoices` | List all invoices |
| `invoiceforge list clients` | List all clients |
| `invoiceforge pdf <id>` | Generate PDF for invoice |
| `invoiceforge stats` | Show revenue statistics |
| `invoiceforge export` | Export data to JSON/CSV |
| `invoiceforge import` | Import data from JSON |

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/clients` | List clients |
| POST | `/api/clients` | Create client |
| GET | `/api/invoices` | List invoices |
| POST | `/api/invoices` | Create invoice |
| GET | `/api/invoices/{id}` | Get invoice details |
| PUT | `/api/invoices/{id}` | Update invoice |
| DELETE | `/api/invoices/{id}` | Delete invoice |
| POST | `/api/invoices/{id}/send` | Mark as sent |
| POST | `/api/invoices/{id}/pay` | Record payment |
| GET | `/api/invoices/{id}/pdf` | Download PDF |
| GET | `/api/stats/overview` | Dashboard statistics |
| GET | `/api/organization` | Get organization info |
| PUT | `/api/organization` | Update organization info |

## Requirements

- Python 3.8+
- No external dependencies

## License

MIT License

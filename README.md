# Vendor Contact Log CLI

A tiny, local-first Python CLI for logging vendor contacts: name, contact,
services offered, last invoice, and rating. Data lives in a local JSON file
and can be exported to CSV. No accounts, no API keys, no network.

Built by Dylan Asdale for Asdale Dynamics, LLC — beginner-friendly, tested,
local-first small-business tooling.

## Usage

Run with Python 3. No installation required:

```bash
python3 vendor_log.py --help
```

Add a vendor:

```bash
python3 vendor_log.py add --name "Acme Printing" --contact "orders@acme.example.com" --services "flyers, business cards" --last-invoice 2026-11-01 --rating 5
```

List all vendors:

```bash
python3 vendor_log.py list
```

View one vendor:

```bash
python3 vendor_log.py view --name "Acme Printing"
```

Remove a vendor:

```bash
python3 vendor_log.py remove --name "Acme Printing"
```

Export all vendors to CSV:

```bash
python3 vendor_log.py export --out vendors.csv
```

Use a different storage file (or set the `VENDOR_LOG_FILE` environment variable):

```bash
python3 vendor_log.py --file /path/to/my-vendors.json add --name "Acme Printing" --contact "orders@acme.example.com" --services "printing" --rating 4
```

## Fields

| Field | Required | Notes |
| --- | --- | --- |
| name | Yes | Vendor or business name |
| contact | Yes | Email, phone, or other contact |
| services | Yes | Services offered (comma-separated text) |
| last_invoice | No | Last invoice date (YYYY-MM-DD) |
| rating | Yes | Integer from 1 (worst) to 5 (best) |

Invalid entries are rejected with an error message and nothing is saved.

## Storage

Vendors are stored in `vendors.json` in the current directory by default, as a
JSON array of objects:

```json
[
  {
    "name": "Acme Printing",
    "contact": "orders@acme.example.com",
    "services": "flyers, business cards",
    "last_invoice": "2026-11-01",
    "rating": 5
  }
]
```

## Tests

Run the test suite offline with pytest:

```bash
python3 -m pytest
```

## Credit

Built and maintained by Dylan Asdale of Asdale Dynamics, LLC (Indiana),
registered nurse turned AI author and founder. Part of the LLC's small-business
and author tooling: beginner-friendly, practical, local-first tools you can
actually use.

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC. See LICENSE.

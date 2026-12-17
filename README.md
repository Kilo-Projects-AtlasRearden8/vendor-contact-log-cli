# Vendor Contact Log CLI

A friendly, local-first Python CLI for logging your vendor contacts: name,
contact info, services offered, last invoice date, and a rating from 1 to 5.
Your data stays on your computer in a plain JSON file, and you can export it
to CSV anytime. No accounts, no API keys, no network, nothing sold to you.

Built by Dylan Asdale for Asdale Dynamics, LLC — beginner-friendly,
small-business tooling you can actually use.

## Who this is for

If you currently keep vendor details on paper business cards, in scattered
email threads, or in your phone's notes app, this tool is for you. It gives
you one searchable place for every vendor you work with, without the clutter
or cost of a full CRM.

## Usage

You need Python 3. Nothing else to install.

See all commands:

```bash
python3 vendor_log.py --help
```

Add a vendor:

```bash
python3 vendor_log.py add --name "Acme Printing" --contact "orders@acme.example.com" --services "flyers, business cards" --last-invoice 2026-11-01 --rating 5
```

List every vendor:

```bash
python3 vendor_log.py list
```

View one vendor's full details:

```bash
python3 vendor_log.py view --name "Acme Printing"
```

Update a vendor (only the fields you provide are changed):

```bash
python3 vendor_log.py edit --name "Acme Printing" --rating 4 --contact "new@acme.example.com"
```

Remove a vendor:

```bash
python3 vendor_log.py remove --name "Acme Printing"
```

Export all vendors to CSV (great for opening in a spreadsheet):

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

Invalid entries are rejected with a plain-English error message, and nothing
is saved, so your log never gets corrupted by bad data. Duplicate vendor
names are blocked — use `edit` to fix an existing entry instead.

## Storage

Vendors are stored in `vendors.json` in the folder where you run the tool, as
a plain JSON array of objects:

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

You can back up, move, or open this file yourself — it's yours, always.

## Tests

The tool is tested offline with pytest:

```bash
python3 -m pytest
```

## Credit

Built and maintained by Dylan Asdale of Asdale Dynamics, LLC (Indiana),
registered nurse turned AI author and founder. Part of the LLC's
small-business and author tooling: beginner-friendly, practical, local-first
tools you can actually use.

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC. See LICENSE.

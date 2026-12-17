# STATUS

## What was built

A small, local-first Python CLI for logging vendor contacts for small
businesses: name, contact, services offered, last invoice date, and rating
(1-5). Data is stored in a local JSON file (`vendors.json` by default) and can
be exported to CSV. No accounts, no API keys, no network access.

Files:
- `vendor_log.py` — CLI and storage logic (argparse commands: add, list, view,
  remove, export; JSON persistence; entry validation)
- `tests/test_vendor_log.py` — 19 pytest tests covering entry validation and
  storage behavior
- `README.md` — usage instructions with copy-paste commands; credits Asdale
  Dynamics, LLC
- `LICENSE` — MIT License, Copyright (c) 2026 Asdale Dynamics, LLC
- `.gitignore` — excludes Python caches, pytest cache, and the default storage file
- `idea.md` — quality-gate step 0 record (VERDICT: BUILD)

## How to run it

Requires Python 3 (tested with Python 3.13.5). No installation:

```bash
python3 vendor_log.py --help
python3 vendor_log.py add --name "Acme Printing" --contact "orders@example.com" --services "printing" --last-invoice 2026-11-01 --rating 5
python3 vendor_log.py list
python3 vendor_log.py export --out vendors.csv
```

Override the storage file with `--file` or the `VENDOR_LOG_FILE` environment
variable.

## Verification results

- `python3 -m pytest`: 19 passed, 0 failed (offline)
- CLI smoke test: add, list, view, export all work; invalid rating (9) is
  rejected with exit code 1 and nothing is saved
- `vendor_log.py` imports and runs as a script (`python3 vendor_log.py`)

## Known gaps

- No deduplication of vendors by name
- No edit/update command (remove and re-add instead)
- Rating is an integer only (no half-stars)
- Single-process file writes; no file locking for concurrent access

# STATUS

## What was built

A small, local-first Python CLI for logging vendor contacts for small
businesses: name, contact, services offered, last invoice date, and rating
(1-5). Data is stored in a local JSON file (`vendors.json` by default) and can
be exported to CSV. No accounts, no API keys, no network access.

Commands: add, list, view, edit, remove, export. `add` blocks duplicate vendor
names (case-insensitive); `edit` updates only the fields you provide. All
entries are validated before being saved, so bad data never reaches the log.

Files:
- `vendor_log.py` — CLI and storage logic (argparse; JSON persistence; entry
  validation; dedup on add; partial-field edit)
- `tests/test_vendor_log.py` — 25 pytest tests covering entry validation,
  storage, edit, and dedup behavior
- `README.md` — beginner-friendly usage with copy-paste commands; credits
  Asdale Dynamics, LLC
- `LICENSE` — MIT License, Copyright (c) 2026 Asdale Dynamics, LLC
- `.gitignore` — excludes Python caches, pytest cache, default storage file
- `idea.md` — quality-gate step 0 record (VERDICT: BUILD)
- `STATUS.md` — this file

## How to run it

Requires Python 3 (tested with Python 3.13.5). No installation:

```bash
python3 vendor_log.py --help
python3 vendor_log.py add --name "Acme Printing" --contact "orders@example.com" --services "printing" --last-invoice 2026-11-01 --rating 5
python3 vendor_log.py list
python3 vendor_log.py edit --name "Acme Printing" --rating 4
python3 vendor_log.py export --out vendors.csv
```

Override the storage file with `--file` or the `VENDOR_LOG_FILE` environment
variable.

## Verification results

- `python3 -m pytest`: 25 passed, 0 failed (offline)
- CLI smoke test: add, list, view, edit, export all work; duplicate name is
  blocked (exit code 1); invalid rating (9) is rejected (exit code 1) and
  nothing is saved
- `vendor_log.py` imports and runs as a script (`python3 vendor_log.py`)

## Known gaps

- Rating is an integer only (no half-stars)
- Single-process file writes; no file locking for concurrent access
- No search/filter beyond exact-name match

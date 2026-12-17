"""Vendor Contact Log CLI.

A small, local-first command-line tool for logging vendor contacts:
name, contact, services, last invoice, and rating. Data is stored in a
local JSON file and can be exported to CSV. No accounts, no keys, no
network.

Copyright (c) 2026 Asdale Dynamics, LLC
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import sys
from datetime import date
from typing import Any


DEFAULT_STORAGE = "vendors.json"


class ValidationError(ValueError):
    """Raised when a vendor entry fails validation."""


class DuplicateVendorError(ValidationError):
    """Raised when adding a vendor whose name already exists."""


def validate_partial(fields: dict[str, Any]) -> None:
    """Validate only the fields present in an edit payload."""

    if "name" in fields:
        name = fields["name"]
        if not isinstance(name, str) or not name.strip():
            raise ValidationError("name must be non-empty")

    if "contact" in fields:
        contact = fields["contact"]
        if not isinstance(contact, str) or not contact.strip():
            raise ValidationError("contact must be non-empty")

    if "services" in fields:
        services = fields["services"]
        if not isinstance(services, str) or not services.strip():
            raise ValidationError("services must be non-empty")

    if "last_invoice" in fields:
        last_invoice = fields["last_invoice"]
        if last_invoice is not None and last_invoice != "":
            if not isinstance(last_invoice, str):
                raise ValidationError("last_invoice must be a date string (YYYY-MM-DD)")
            try:
                date.fromisoformat(last_invoice)
            except ValueError as exc:
                raise ValidationError("last_invoice must be a date string (YYYY-MM-DD)") from exc

    if "rating" in fields:
        rating = fields["rating"]
        if rating is None or rating == "":
            raise ValidationError("rating must be an integer from 1 to 5")
        if isinstance(rating, bool) or not isinstance(rating, int):
            raise ValidationError("rating must be an integer from 1 to 5")
        if rating < 1 or rating > 5:
            raise ValidationError("rating must be an integer from 1 to 5")


def validate_vendor(entry: dict[str, Any]) -> None:
    """Validate a vendor entry. Raises ValidationError on failure."""

    name = entry.get("name")
    if not isinstance(name, str) or not name.strip():
        raise ValidationError("name is required and must be non-empty")

    contact = entry.get("contact")
    if not isinstance(contact, str) or not contact.strip():
        raise ValidationError("contact is required and must be non-empty")

    services = entry.get("services")
    if not isinstance(services, str) or not services.strip():
        raise ValidationError("services is required and must be non-empty")

    last_invoice = entry.get("last_invoice")
    if last_invoice is not None and last_invoice != "":
        if not isinstance(last_invoice, str):
            raise ValidationError("last_invoice must be a date string (YYYY-MM-DD)")
        try:
            date.fromisoformat(last_invoice)
        except ValueError as exc:
            raise ValidationError("last_invoice must be a date string (YYYY-MM-DD)") from exc

    rating = entry.get("rating")
    if rating is None or rating == "":
        raise ValidationError("rating is required and must be an integer from 1 to 5")
    if isinstance(rating, bool) or not isinstance(rating, int):
        raise ValidationError("rating must be an integer from 1 to 5")
    if rating < 1 or rating > 5:
        raise ValidationError("rating must be an integer from 1 to 5")


def normalize(entry: dict[str, Any]) -> dict[str, Any]:
    """Return a cleaned, normalized copy of a validated vendor entry."""

    return {
        "name": entry["name"].strip(),
        "contact": entry["contact"].strip(),
        "services": entry["services"].strip(),
        "last_invoice": (entry.get("last_invoice") or "").strip(),
        "rating": int(entry["rating"]),
    }


class VendorLog:
    """In-memory vendor log backed by a local JSON file."""

    def __init__(self, path: str = DEFAULT_STORAGE) -> None:
        self.path = path
        self.vendors: list[dict[str, Any]] = self._load()

    def _load(self) -> list[dict[str, Any]]:
        if not os.path.exists(self.path):
            return []
        with open(self.path, "r", encoding="utf-8") as handle:
            data = json.load(handle)
        if not isinstance(data, list):
            return []
        return [vendor for vendor in data if isinstance(vendor, dict)]

    def save(self) -> None:
        with open(self.path, "w", encoding="utf-8") as handle:
            json.dump(self.vendors, handle, indent=2)

    def add(self, entry: dict[str, Any]) -> dict[str, Any]:
        """Validate, normalize, store, and persist a vendor entry.

        Blocks duplicate vendor names (case-insensitive) so the log stays
        clean and easy to search.
        """
        validate_vendor(entry)
        name = entry["name"].strip()
        for vendor in self.vendors:
            if vendor["name"].lower() == name.lower():
                raise DuplicateVendorError(
                    f"vendor already exists: {name}. Use edit to update it."
                )
        vendor = normalize(entry)
        self.vendors.append(vendor)
        self.save()
        return vendor

    def edit(self, name: str, fields: dict[str, Any]) -> dict[str, Any]:
        """Update fields on an existing vendor by name (case-insensitive).

        Only provided fields are changed. Validates each provided field.
        Returns the updated vendor.
        """
        validate_partial(fields)
        vendor = self.find(name)
        if vendor is None:
            raise ValidationError(f"vendor not found: {name}")

        vendor["name"] = fields.get("name", vendor["name"]).strip()
        vendor["contact"] = fields.get("contact", vendor["contact"]).strip()
        vendor["services"] = fields.get("services", vendor["services"]).strip()
        last_invoice = fields.get("last_invoice")
        if last_invoice is not None:
            vendor["last_invoice"] = last_invoice.strip()
        if "rating" in fields:
            vendor["rating"] = int(fields["rating"])

        self.save()
        return vendor

    def list(self) -> list[dict[str, Any]]:
        return list(self.vendors)

    def find(self, name: str) -> dict[str, Any] | None:
        for vendor in self.vendors:
            if vendor["name"].lower() == name.strip().lower():
                return vendor
        return None

    def remove(self, name: str) -> bool:
        for index, vendor in enumerate(self.vendors):
            if vendor["name"].lower() == name.strip().lower():
                del self.vendors[index]
                self.save()
                return True
        return False

    def export_csv(self, path: str) -> None:
        fields = ["name", "contact", "services", "last_invoice", "rating"]
        with open(path, "w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields)
            writer.writeheader()
            for vendor in self.vendors:
                writer.writerow({field: vendor.get(field, "") for field in fields})


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="vendor-log",
        description="Local-first vendor contact log CLI.",
    )
    parser.add_argument(
        "--file",
        default=os.environ.get("VENDOR_LOG_FILE", DEFAULT_STORAGE),
        help="Path to the JSON storage file (default: vendors.json)",
    )

    sub = parser.add_subparsers(dest="command", required=True)

    add_p = sub.add_parser("add", help="Add a vendor")
    add_p.add_argument("--name", required=True)
    add_p.add_argument("--contact", required=True)
    add_p.add_argument("--services", required=True)
    add_p.add_argument("--last-invoice", default="", dest="last_invoice")
    add_p.add_argument("--rating", type=int, required=True)

    sub.add_parser("list", help="List all vendors")

    view_p = sub.add_parser("view", help="View a vendor by name")
    view_p.add_argument("--name", required=True)

    rem_p = sub.add_parser("remove", help="Remove a vendor by name")
    rem_p.add_argument("--name", required=True)

    edit_p = sub.add_parser("edit", help="Update fields on an existing vendor")
    edit_p.add_argument("--name", required=True)
    edit_p.add_argument("--contact")
    edit_p.add_argument("--services")
    edit_p.add_argument("--last-invoice", default=None, dest="last_invoice")
    edit_p.add_argument("--rating", type=int, default=None)

    exp_p = sub.add_parser("export", help="Export vendors to CSV")
    exp_p.add_argument("--out", required=True)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    log = VendorLog(args.file)

    if args.command == "add":
        try:
            vendor = log.add({
                "name": args.name,
                "contact": args.contact,
                "services": args.services,
                "last_invoice": args.last_invoice,
                "rating": args.rating,
            })
        except ValidationError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 1
        print(f"added: {vendor['name']} (rating {vendor['rating']})")
        return 0

    if args.command == "list":
        vendors = log.list()
        if not vendors:
            print("no vendors")
            return 0
        for vendor in vendors:
            print(
                f"{vendor['name']} | {vendor['contact']} | {vendor['services']} | "
                f"{vendor['last_invoice']} | {vendor['rating']}"
            )
        return 0

    if args.command == "view":
        vendor = log.find(args.name)
        if vendor is None:
            print(f"vendor not found: {args.name}", file=sys.stderr)
            return 1
        print(json.dumps(vendor, indent=2))
        return 0

    if args.command == "remove":
        if log.remove(args.name):
            print(f"removed: {args.name}")
            return 0
        print(f"vendor not found: {args.name}", file=sys.stderr)
        return 1

    if args.command == "edit":
        fields: dict[str, Any] = {}
        if args.contact is not None:
            fields["contact"] = args.contact
        if args.services is not None:
            fields["services"] = args.services
        if args.last_invoice is not None:
            fields["last_invoice"] = args.last_invoice
        if args.rating is not None:
            fields["rating"] = args.rating
        if not fields:
            print("error: nothing to edit (provide at least one field)", file=sys.stderr)
            return 1
        try:
            vendor = log.edit(args.name, fields)
        except (ValidationError, DuplicateVendorError) as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 1
        print(f"updated: {vendor['name']}")
        return 0

    if args.command == "export":
        log.export_csv(args.out)
        print(f"exported {len(log.vendors)} vendors to {args.out}")
        return 0

    parser.print_help(sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())

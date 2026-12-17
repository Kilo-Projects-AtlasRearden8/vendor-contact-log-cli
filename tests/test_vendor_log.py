import csv
import json

import pytest

from vendor_log import DEFAULT_STORAGE, DuplicateVendorError, ValidationError, VendorLog, validate_vendor


@pytest.fixture
def log(tmp_path):
    return VendorLog(str(tmp_path / DEFAULT_STORAGE))


def test_valid_entry_passes_validation():
    validate_vendor({
        "name": "Acme Printing",
        "contact": "orders@acme.example.com",
        "services": "flyers, business cards",
        "last_invoice": "2026-11-01",
        "rating": 5,
    })


def test_minimum_valid_entry():
    validate_vendor({
        "name": "A",
        "contact": "b",
        "services": "c",
        "rating": 1,
    })


def test_name_required():
    with pytest.raises(ValidationError):
        validate_vendor({
            "name": "",
            "contact": "c",
            "services": "s",
            "rating": 3,
        })


def test_name_whitespace_only_rejected():
    with pytest.raises(ValidationError):
        validate_vendor({
            "name": "   ",
            "contact": "c",
            "services": "s",
            "rating": 3,
        })


def test_contact_required():
    with pytest.raises(ValidationError):
        validate_vendor({"name": "n", "contact": "", "services": "s", "rating": 3})


def test_services_required():
    with pytest.raises(ValidationError):
        validate_vendor({"name": "n", "contact": "c", "services": "", "rating": 3})


def test_last_invoice_invalid_date_rejected():
    with pytest.raises(ValidationError):
        validate_vendor({
            "name": "n",
            "contact": "c",
            "services": "s",
            "last_invoice": "not-a-date",
            "rating": 3,
        })


def test_last_invoice_optional():
    validate_vendor({"name": "n", "contact": "c", "services": "s", "rating": 3})


def test_rating_below_range_rejected():
    with pytest.raises(ValidationError):
        validate_vendor({"name": "n", "contact": "c", "services": "s", "rating": 0})


def test_rating_above_range_rejected():
    with pytest.raises(ValidationError):
        validate_vendor({"name": "n", "contact": "c", "services": "s", "rating": 6})


def test_rating_non_integer_rejected():
    with pytest.raises(ValidationError):
        validate_vendor({"name": "n", "contact": "c", "services": "s", "rating": "3"})


def test_rating_boundaries_pass():
    validate_vendor({"name": "n", "contact": "c", "services": "s", "rating": 1})
    validate_vendor({"name": "n", "contact": "c", "services": "s", "rating": 5})


def test_add_and_list_round_trip(log):
    vendor = log.add({
        "name": "Acme Printing",
        "contact": "orders@acme.example.com",
        "services": "flyers",
        "last_invoice": "2026-11-01",
        "rating": 5,
    })
    assert vendor["name"] == "Acme Printing"
    assert vendor["rating"] == 5
    assert log.list() == [vendor]


def test_add_validation_failure_does_not_persist(log):
    with pytest.raises(ValidationError):
        log.add({"name": "", "contact": "c", "services": "s", "rating": 3})
    assert log.list() == []


def test_add_normalizes_whitespace(log):
    vendor = log.add({
        "name": "  Acme  ",
        "contact": "  orders@acme.example.com  ",
        "services": "  flyers  ",
        "rating": 3,
    })
    assert vendor == {
        "name": "Acme",
        "contact": "orders@acme.example.com",
        "services": "flyers",
        "last_invoice": "",
        "rating": 3,
    }


def test_find_case_insensitive(log):
    log.add({"name": "Acme Printing", "contact": "c", "services": "s", "rating": 4})
    assert log.find("acme printing") is not None
    assert log.find("ACME PRINTING") is not None
    assert log.find("Nobody") is None


def test_remove(log):
    log.add({"name": "Acme Printing", "contact": "c", "services": "s", "rating": 4})
    assert log.remove("Acme Printing") is True
    assert log.list() == []
    assert log.remove("Acme Printing") is False


def test_export_csv(tmp_path, log):
    log.add({"name": "Acme Printing", "contact": "c@e.com", "services": "flyers", "last_invoice": "2026-11-01", "rating": 5})
    out = tmp_path / "out.csv"
    log.export_csv(str(out))
    with open(out, newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    assert rows[0]["name"] == "Acme Printing"
    assert rows[0]["rating"] == "5"


def test_storage_file_created_on_add(tmp_path):
    path = tmp_path / DEFAULT_STORAGE
    assert not path.exists()
    VendorLog(str(path)).add({"name": "n", "contact": "c", "services": "s", "rating": 2})
    with open(path, encoding="utf-8") as handle:
        data = json.load(handle)
    assert data[0]["name"] == "n"


def test_add_blocks_duplicate_name(log):
    log.add({"name": "Acme Printing", "contact": "c@e.com", "services": "flyers", "rating": 5})
    with pytest.raises(DuplicateVendorError):
        log.add({"name": "acme printing", "contact": "other@e.com", "services": "prints", "rating": 3})
    assert len(log.list()) == 1


def test_edit_updates_provided_fields_only(log):
    log.add({"name": "Acme Printing", "contact": "c@e.com", "services": "flyers", "last_invoice": "2026-11-01", "rating": 5})
    vendor = log.edit("Acme Printing", {"contact": "new@e.com", "rating": 4})
    assert vendor["contact"] == "new@e.com"
    assert vendor["rating"] == 4
    assert vendor["services"] == "flyers"
    assert vendor["last_invoice"] == "2026-11-01"


def test_edit_case_insensitive(log):
    log.add({"name": "Acme Printing", "contact": "c@e.com", "services": "flyers", "rating": 5})
    vendor = log.edit("acme printing", {"rating": 1})
    assert vendor["rating"] == 1


def test_edit_unknown_vendor_rejected(log):
    with pytest.raises(ValidationError):
        log.edit("Nobody", {"rating": 3})


def test_edit_invalid_rating_rejected(log):
    log.add({"name": "Acme Printing", "contact": "c@e.com", "services": "flyers", "rating": 5})
    with pytest.raises(ValidationError):
        log.edit("Acme Printing", {"rating": 9})


def test_edit_empty_contact_rejected(log):
    log.add({"name": "Acme Printing", "contact": "c@e.com", "services": "flyers", "rating": 5})
    with pytest.raises(ValidationError):
        log.edit("Acme Printing", {"contact": ""})

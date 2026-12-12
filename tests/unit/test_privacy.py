"""The staff privacy filter on its own."""

import pytest

from tanda_mcp.config import ConfigError
from tanda_mcp.fields import USER_FIELDS
from tanda_mcp.privacy import (
    check_scopes,
    qualification_view,
    scrub,
    user_fields,
    user_view,
)


def test_scrub_drops_sensitive_keys_at_any_depth() -> None:
    data = [
        {
            "id": 1,
            "shift": {
                "user": {"passcode": "1", "bank_details": {}, "visa_expiry": "x", "name": "A"}
            },
        }
    ]
    assert scrub(data) == [{"id": 1, "shift": {"user": {"name": "A"}}}]


def test_user_view_keeps_only_allowed_fields() -> None:
    record = {
        "id": 1,
        "name": "A",
        "email": "a@example.com",
        "hourly_rate": 30,
        "date_of_birth": "2000-01-01",
    }
    assert user_view(record) == {"id": 1, "name": "A"}
    assert user_view(record, wages=True) == {"id": 1, "name": "A", "hourly_rate": 30}
    assert user_view(None) is None


def test_user_view_keeps_what_costing_needs() -> None:
    record = {
        "id": 1,
        "contracted_weekly_hours": 20,
        "award_template_organisation_id": 7,
        "award_tag_ids": [3],
        "tax_declaration": {
            "employment_basis": "casual",
            "tax_file_number": "000",
            "employment_type": "employee",
        },
    }
    assert user_view(record) == {
        "id": 1,
        "contracted_weekly_hours": 20,
        "award_template_organisation_id": 7,
        "award_tag_ids": [3],
        "employment_basis": "casual",
    }
    assert user_view({"id": 1, "tax_declaration": {"employment_basis": {"x": 1}}}) == {"id": 1}


def test_operator_can_widen_the_allowlist(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TANDA_USER_FIELDS", " email, phone ,")
    assert user_view({"id": 1, "email": "a@example.com", "address": "x"}) == {
        "id": 1,
        "email": "a@example.com",
    }
    assert user_fields({}) == USER_FIELDS


@pytest.mark.parametrize("fields", ["passcode", "email,bank_details", "tax_declaration"])
def test_operator_cannot_allow_hr_fields(fields: str) -> None:
    with pytest.raises(ConfigError, match="may not include"):
        user_fields({"TANDA_USER_FIELDS": fields})


def test_qualification_view_drops_licence_numbers() -> None:
    rows = [
        {
            "id": 1,
            "qualification_id": 5,
            "license_number": "X",
            "image": "y",
            "expires": "2027-01-01",
        },
        "junk",
    ]
    assert qualification_view(rows) == [{"id": 1, "qualification_id": 5, "expires": "2027-01-01"}]
    assert qualification_view(None) == []


@pytest.mark.parametrize("scopes", ["me user financial", "personal"])
def test_refuses_financial_and_personal_scopes(scopes: str) -> None:
    with pytest.raises(ConfigError, match="TANDA_SCOPES may not include"):
        check_scopes(scopes)
    check_scopes("me user roster")

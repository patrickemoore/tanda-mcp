"""Invented records shaped like Tanda's responses. No real people or companies.

Users carry the HR, payroll and licence fields Tanda really returns, so tests can check that
the privacy filter removes them.
"""

import json
from pathlib import Path
from typing import Any

_RECORDS: dict[str, Any] = json.loads(
    (Path(__file__).parent / "records.json").read_text(encoding="utf-8")
)

ME: dict[str, Any] = _RECORDS["ME"]
USERS: list[dict[str, Any]] = _RECORDS["USERS"]
DEPARTMENTS: list[dict[str, Any]] = _RECORDS["DEPARTMENTS"]
LOCATIONS: list[dict[str, Any]] = _RECORDS["LOCATIONS"]
QUALIFICATIONS: list[dict[str, Any]] = _RECORDS["QUALIFICATIONS"]
SCHEDULES: list[dict[str, Any]] = _RECORDS["SCHEDULES"]
SHIFTS: list[dict[str, Any]] = _RECORDS["SHIFTS"]
LEAVE: list[dict[str, Any]] = _RECORDS["LEAVE"]
BALANCES: list[dict[str, Any]] = _RECORDS["BALANCES"]
AVAILABILITY: list[dict[str, Any]] = _RECORDS["AVAILABILITY"]
CLOCKINS: list[dict[str, Any]] = _RECORDS["CLOCKINS"]
ROSTER: dict[str, Any] = _RECORDS["ROSTER"]
TIMESHEETS: list[dict[str, Any]] = _RECORDS["TIMESHEETS"]
LEAVE_TYPES: list[str] = _RECORDS["LEAVE_TYPES"]
CUSTOM_EVENTS: list[dict[str, Any]] = _RECORDS["CUSTOM_EVENTS"]
SALES_TARGETS: dict[str, Any] = _RECORDS["SALES_TARGETS"]

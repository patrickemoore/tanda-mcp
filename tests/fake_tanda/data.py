"""Invented records shaped like Tanda's responses. No real people or companies."""

from typing import Any

ME: dict[str, Any] = {
    "id": 1,
    "name": "Alex Sample",
    "organisation": "Example Cafe Pty Ltd",
    "permissions": ["admin"],
    "passcode": "1",
}
HR = {"passcode": "1234", "date_of_birth": "1990-01-01", "address": {"street_line_one": "1 Example St"}}
PAY = {
    "bank_details": {"bsb": "000-000"},
    "tax_declaration": {"tax_file_number": "000", "employment_basis": "part_time"},
    "super_fund": {"id": 1},
}
QUALS = [{"id": 8, "qualification_id": 5, "license_number": "X1", "expires": "2027-01-01", "image": "scan.png"}]
USERS: list[dict[str, Any]] = [
    {"id": 1, "name": "Alex Sample", "department_ids": [10], "email": "alex@example.com", "hourly_rate": 31.5, **HR},
    {"id": 2, "name": "Jordan Test", "department_ids": [10, 11], "email": "j@example.com", "qualifications": QUALS},
    {"id": 3, "name": "Sam Placeholder", "department_ids": [12], "active": False, "hourly_rate": 26.25, **PAY},
]
DEPARTMENTS: list[dict[str, Any]] = [
    {"id": 10, "name": "Kitchen", "location_id": 100, "staff": [1, 2]},
    {"id": 11, "name": "Front of House", "location_id": 100, "staff": [2]},
    {"id": 12, "name": "Bar", "location_id": 101, "staff": [3]},
]
LOCATIONS: list[dict[str, Any]] = [
    {"id": 100, "name": "Example Street Store", "short_name": "EXS", "address": "1 Example Street"},
    {"id": 101, "name": "Sample Lane Bar", "short_name": "SLB"},
]
QUALIFICATIONS: list[dict[str, Any]] = [{"id": 5, "name": "Food Safety Supervisor", "maximum_hours": None}]
SCHEDULES: list[dict[str, Any]] = [
    {"id": 900, "user_id": 1, "date": "2026-03-02", "start": 1772402400, "finish": 1772431200, "department_id": 10},
    {"id": 901, "user_id": 2, "date": "2026-03-03", "start": 1772488800, "finish": 1772517600, "department_id": 11},
]
SHIFTS: list[dict[str, Any]] = [
    {"id": 700, "user_id": 1, "date": "2026-03-02", "start": 1772402700, "finish": 1772431500, "breaks": []},
]
LEAVE: list[dict[str, Any]] = [
    {
        "id": 300,
        "user_id": 3,
        "start": "2026-03-04",
        "finish": "2026-03-06",
        "leave_type": "Annual Leave",
        "status": "approved",
    },
]
BALANCES: list[dict[str, Any]] = [{"user_id": 3, "leave_type": "Annual Leave", "hours": 61.2}]
AVAILABILITY: list[dict[str, Any]] = [
    {"user_id": 2, "availability": [{"date": "2026-03-04", "time_blocks": [{"start": "09:00", "finish": "13:00"}]}]},
]
CLOCKINS: list[dict[str, Any]] = [{"id": 55, "user_id": 1, "device_id": 7, "time": 1772402700, "type": "start"}]
ROSTER: dict[str, Any] = {"id": 80, "start": "2026-03-02", "finish": "2026-03-08", "schedules": SCHEDULES}
TIMESHEETS: list[dict[str, Any]] = [
    {"id": 60, "user_id": 1, "start": "2026-03-02", "status": "pending", "shifts": SHIFTS}
]
LEAVE_TYPES: list[str] = ["Annual Leave", "Personal/Carer's Leave"]
CUSTOM_EVENTS: list[dict[str, Any]] = [{"id": 40, "name": "Public holiday", "date": "2026-03-09"}]
SALES_TARGETS: dict[str, Any] = {"type": "week", "date": "2026-03-02", "target": 12000}

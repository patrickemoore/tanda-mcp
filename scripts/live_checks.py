"""The calls ``verify_live.py`` makes: one per tool, with arguments any account should accept."""

from datetime import date, timedelta
from typing import Any

Check = tuple[str, dict[str, Any]]
STATIC: list[Check] = [
    ("list_users", {"page_size": 5}),
    ("list_departments", {}),
    ("list_locations", {}),
    ("list_qualifications", {}),
    ("list_staff_names", {}),
    ("search", {"query": "a"}),
    ("get_endpoint", {"path": "users/me"}),
]


def checks(today: date, me: int) -> list[Check]:
    """One call per tool, with arguments any account should accept."""
    return [*STATIC, *personal(today, me), *dated(today)]


def personal(today: date, me: int) -> list[Check]:
    """Build the calls about the token's own staff record."""
    back, day = (today - timedelta(14)).isoformat(), today.isoformat()
    return [
        ("get_user", {"user_id": me}),
        ("get_user_qualifications", {"user_id": me}),
        ("list_clockins", {"from_date": back, "to_date": day, "user_id": me}),
        ("list_leave_balances", {"user_ids": [me]}),
        ("fetch", {"id": f"user:{me}"}),
    ]


def dated(today: date) -> list[Check]:
    """Build the calls over a window around ``today``; schedules use 7 days, Tanda's limit."""
    day = today.isoformat()
    back, ahead = (today - timedelta(14)).isoformat(), (today + timedelta(14)).isoformat()
    week = {"from_date": day, "to_date": (today + timedelta(6)).isoformat()}
    return [
        ("list_custom_events", {"from_date": back, "to_date": ahead}),
        ("get_sales_targets", {"day": day}),
        ("get_roster", {"day": day}),
        ("list_schedules", week),
        ("list_availability", {"from_date": day, "to_date": ahead}),
        ("list_shifts", {"from_date": back, "to_date": day}),
        ("get_timesheets", {"day": day}),
        ("list_leave", {"from_date": back, "to_date": ahead}),
    ]


# Single-record tools: fetch the first id from the list tool's answer, if it found any.
FOLLOW_UPS = {
    "list_schedules": ("get_schedule", "schedule_id"),
    "list_shifts": ("get_shift", "shift_id"),
    "get_timesheets": ("get_timesheet", "timesheet_id"),
    "list_leave": ("get_leave_request", "leave_id"),
}

"""Which fake records answer which Tanda paths."""

from typing import Any

from tests.fake_tanda import data

COLLECTIONS: dict[str, Any] = {
    "users/me": data.ME,
    "users": data.USERS,
    "departments": data.DEPARTMENTS,
    "locations": data.LOCATIONS,
    "qualifications": data.QUALIFICATIONS,
    "schedules": data.SCHEDULES,
    "shifts": data.SHIFTS,
    "leave": data.LEAVE,
    "leave_balances": data.BALANCES,
    "availability/effective": data.AVAILABILITY,
    "clockins": data.CLOCKINS,
    "leave_types": data.LEAVE_TYPES,
    "custom_events": data.CUSTOM_EVENTS,
}
PREFIXES: dict[str, Any] = {
    "rosters/on/": data.ROSTER,
    "timesheets/on/": data.TIMESHEETS,
    "timesheets/for/1/on/": data.TIMESHEETS[0],
    "rosters/sales_targets/": data.SALES_TARGETS,
}
# Parameters Tanda's OpenAPI spec marks as required; "a|b" means at least one of them.
REQUIRED = {
    "clockins": ("from", "to", "user_id|device_id"),
    "leave_balances": ("user_ids",),
    "availability/effective": ("from", "to"),
    "schedules": ("from", "to"),
    "custom_events": ("from", "to"),
}
BY_ID = {
    "users": data.USERS,
    "departments": data.DEPARTMENTS,
    "locations": data.LOCATIONS,
    "schedules": data.SCHEDULES,
    "shifts": data.SHIFTS,
    "timesheets": data.TIMESHEETS,
    "leave": data.LEAVE,
}

"""Timesheet tools against the fake."""

import pytest
from mcp import Client

from tests.conftest import call

pytestmark = pytest.mark.anyio
RANGE = {"from_date": "2026-03-02", "to_date": "2026-03-08"}


async def test_list_shifts(mcp_client: Client) -> None:
    assert (await call(mcp_client, "list_shifts", {**RANGE, "user_ids": [1]}))[0]["id"] == 700


async def test_list_shifts_by_team_with_names(mcp_client: Client) -> None:
    rows = await call(mcp_client, "list_shifts", {**RANGE, "department_id": 99, "location_id": 100})
    assert rows == []


async def test_get_shift(mcp_client: Client) -> None:
    assert (await call(mcp_client, "get_shift", {"shift_id": 700, "show_costs": True}))[
        "date"
    ] == "2026-03-02"


async def test_get_timesheets(mcp_client: Client) -> None:
    rows = await call(
        mcp_client,
        "get_timesheets",
        {"day": "2026-03-02", "location_id": 100, "approved_only": True},
    )
    assert rows[0]["status"] == "pending"


async def test_get_timesheets_for_one_user(mcp_client: Client) -> None:
    assert (await call(mcp_client, "get_timesheets", {"day": "2026-03-02", "user_id": 1}))[
        "id"
    ] == 60


async def test_get_timesheet(mcp_client: Client) -> None:
    assert (await call(mcp_client, "get_timesheet", {"timesheet_id": 60}))["user_id"] == 1


async def test_list_clockins(mcp_client: Client) -> None:
    assert (await call(mcp_client, "list_clockins", {**RANGE, "user_id": 1}))[0]["type"] == "start"


async def test_list_clockins_by_device(mcp_client: Client) -> None:
    assert (await call(mcp_client, "list_clockins", {**RANGE, "device_id": 7}))[0]["id"] == 55


async def test_list_clockins_needs_user_or_device(mcp_client: Client) -> None:
    assert "user_id or device_id" in await call(mcp_client, "list_clockins", RANGE)

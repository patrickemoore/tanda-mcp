"""Roster tools against the fake."""

import pytest
from mcp import Client

from tests.conftest import call

pytestmark = pytest.mark.anyio
RANGE = {"from_date": "2026-03-02", "to_date": "2026-03-08"}


async def test_get_roster(mcp_client: Client) -> None:
    roster = await call(mcp_client, "get_roster", {"day": "2026-03-04"})
    assert roster["start"] == "2026-03-02"


async def test_list_schedules_filters_by_user(mcp_client: Client) -> None:
    rows = await call(mcp_client, "list_schedules", {**RANGE, "user_ids": [2]})
    assert [r["id"] for r in rows] == [901]


async def test_list_schedules_adds_names_and_filters_by_team(mcp_client: Client) -> None:
    rows = await call(mcp_client, "list_schedules", {**RANGE, "department_id": 11})
    assert [(r["id"], r["user_name"]) for r in rows] == [(901, "Jordan Test")]


async def test_list_schedules_without_names(mcp_client: Client) -> None:
    rows = await call(
        mcp_client, "list_schedules", {**RANGE, "include_names": False, "show_costs": True}
    )
    assert "user_name" not in rows[0]


async def test_get_schedule(mcp_client: Client) -> None:
    assert (await call(mcp_client, "get_schedule", {"schedule_id": 900}))["user_id"] == 1


async def test_get_roster_when_none_exists(mcp_client: Client) -> None:
    assert await call(mcp_client, "get_roster", {"day": "2030-01-01"}) is None


async def test_list_availability(mcp_client: Client) -> None:
    rows = await call(mcp_client, "list_availability", RANGE)
    assert rows[0]["availability"][0]["time_blocks"][0]["start"] == "09:00"


async def test_rejects_bad_dates(mcp_client: Client) -> None:
    result = await mcp_client.call_tool(
        "list_schedules", {"from_date": "March", "to_date": "2026-03-08"}
    )
    assert result.is_error

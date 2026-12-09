"""Timesheet tools against the fake."""

import pytest
from mcp import Client

from tests.conftest import call

pytestmark = pytest.mark.anyio
RANGE = {"from_date": "2026-03-02", "to_date": "2026-03-08"}


async def test_list_shifts(mcp_client: Client) -> None:
    assert (await call(mcp_client, "list_shifts", {**RANGE, "user_ids": [1]}))[0]["id"] == 700


async def test_get_timesheets(mcp_client: Client) -> None:
    assert (await call(mcp_client, "get_timesheets", {"day": "2026-03-02"}))[0]["status"] == "pending"


async def test_list_clockins(mcp_client: Client) -> None:
    assert (await call(mcp_client, "list_clockins", {**RANGE, "user_id": 1}))[0]["type"] == "start"


async def test_list_clockins_by_device(mcp_client: Client) -> None:
    assert (await call(mcp_client, "list_clockins", {**RANGE, "device_id": 7}))[0]["id"] == 55


async def test_list_clockins_needs_user_or_device(mcp_client: Client) -> None:
    assert "user_id or device_id" in await call(mcp_client, "list_clockins", RANGE)

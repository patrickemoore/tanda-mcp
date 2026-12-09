"""Leave tools against the fake."""

import pytest
from mcp import Client

from tests.conftest import call

pytestmark = pytest.mark.anyio


async def test_list_leave(mcp_client: Client) -> None:
    rows = await call(mcp_client, "list_leave", {"from_date": "2026-03-01", "to_date": "2026-03-31"})
    assert rows[0]["status"] == "approved"


async def test_list_leave_balances(mcp_client: Client) -> None:
    assert (await call(mcp_client, "list_leave_balances", {"user_ids": [3]}))[0]["hours"] == 61.2


async def test_list_leave_balances_needs_users(mcp_client: Client) -> None:
    assert (await mcp_client.call_tool("list_leave_balances", {"user_ids": []})).is_error

"""Leave tools against the fake."""

import pytest
from mcp import Client

from tests.conftest import call

pytestmark = pytest.mark.anyio


async def test_list_leave(mcp_client: Client) -> None:
    rows = await call(
        mcp_client, "list_leave", {"from_date": "2026-03-01", "to_date": "2026-03-31"}
    )
    assert rows[0]["status"] == "approved"


@pytest.mark.parametrize(("status", "count"), [("approved", 1), ("pending", 0)])
async def test_list_leave_by_status(mcp_client: Client, status: str, count: int) -> None:
    args = {"from_date": "2026-03-01", "to_date": "2026-03-31", "status": status}
    assert len(await call(mcp_client, "list_leave", args)) == count


async def test_get_leave_request(mcp_client: Client) -> None:
    assert (await call(mcp_client, "get_leave_request", {"leave_id": 300}))["user_id"] == 3


async def test_list_leave_balances(mcp_client: Client) -> None:
    assert (await call(mcp_client, "list_leave_balances", {"user_ids": [3]}))[0]["hours"] == 61.2


async def test_list_leave_balances_needs_users(mcp_client: Client) -> None:
    assert (await mcp_client.call_tool("list_leave_balances", {"user_ids": []})).is_error

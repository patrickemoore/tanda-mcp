"""People tools against the fake."""

import pytest
from mcp import Client

from tests.conftest import call

pytestmark = pytest.mark.anyio


async def test_who_am_i(mcp_client: Client) -> None:
    assert (await call(mcp_client, "who_am_i"))["organisation"] == "Example Cafe Pty Ltd"


async def test_list_users(mcp_client: Client) -> None:
    users = await call(mcp_client, "list_users", {"page_size": 10, "show_wages": True})
    assert [u["id"] for u in users] == [1, 2, 3]


async def test_get_user(mcp_client: Client) -> None:
    assert (await call(mcp_client, "get_user", {"user_id": 2}))["name"] == "Jordan Test"


async def test_missing_user_is_a_readable_error(mcp_client: Client) -> None:
    result = await mcp_client.call_tool("get_user", {"user_id": 99})
    assert result.is_error
    assert "404" in result.content[0].text  # type: ignore[union-attr]


@pytest.mark.parametrize(
    ("tool", "first"),
    [
        ("list_departments", "Kitchen"),
        ("list_locations", "Example Street Store"),
        ("list_qualifications", "Food Safety Supervisor"),
    ],
)
async def test_structure_lists(mcp_client: Client, tool: str, first: str) -> None:
    assert (await call(mcp_client, tool))[0]["name"] == first

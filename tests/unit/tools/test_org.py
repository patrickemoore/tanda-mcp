"""Organisation tools against the fake."""

import pytest
from mcp import Client

from tests.conftest import call

pytestmark = pytest.mark.anyio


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


async def test_locations_keep_their_address(mcp_client: Client) -> None:
    assert (await call(mcp_client, "list_locations"))[0]["address"] == "1 Example Street"


async def test_departments_by_location(mcp_client: Client) -> None:
    rows = await call(mcp_client, "list_departments", {"location_id": 101})
    assert rows[-1]["name"] == "Bar"


async def test_custom_events(mcp_client: Client) -> None:
    rows = await call(
        mcp_client, "list_custom_events", {"from_date": "2026-03-01", "to_date": "2026-03-31"}
    )
    assert rows[0]["name"] == "Public holiday"


async def test_sales_targets(mcp_client: Client) -> None:
    target = await call(mcp_client, "get_sales_targets", {"day": "2026-03-02", "location_id": 100})
    assert target["target"] == 12000

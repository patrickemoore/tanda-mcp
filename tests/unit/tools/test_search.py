"""search and fetch for ChatGPT-style connectors."""

import json

import pytest
from mcp import Client

from tests.conftest import BASE, call

pytestmark = pytest.mark.anyio


async def test_search_matches_names_case_insensitively(mcp_client: Client) -> None:
    found = await call(mcp_client, "search", {"query": "KITCHEN"})
    assert found["results"] == [
        {"id": "department:10", "title": "Kitchen", "url": f"{BASE}/departments/10"}
    ]


async def test_search_across_kinds(mcp_client: Client) -> None:
    ids = [r["id"] for r in (await call(mcp_client, "search", {"query": "e"}))["results"]]
    assert ids == [
        "user:1",
        "user:2",
        "user:3",
        "department:10",
        "department:11",
        "location:100",
        "location:101",
    ]


async def test_fetch_returns_record_text(mcp_client: Client) -> None:
    doc = await call(mcp_client, "fetch", {"id": "user:3"})
    assert doc["title"] == "Sam Placeholder"
    assert json.loads(doc["text"]) == {
        "id": 3,
        "name": "Sam Placeholder",
        "department_ids": [12],
        "active": False,
        "employment_basis": "part_time",
    }
    assert doc["metadata"] == {"kind": "user"}


async def test_fetch_department(mcp_client: Client) -> None:
    assert (
        json.loads((await call(mcp_client, "fetch", {"id": "department:12"}))["text"])["name"]
        == "Bar"
    )


@pytest.mark.parametrize("bad", ["user:abc", "shift:1", "nothing"])
async def test_fetch_rejects_unknown_ids(mcp_client: Client, bad: str) -> None:
    result = await mcp_client.call_tool("fetch", {"id": bad})
    assert result.is_error
    assert "Unknown id" in result.content[0].text  # type: ignore[union-attr]

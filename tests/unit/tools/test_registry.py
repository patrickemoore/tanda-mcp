"""The README's tool table matches what the server lists, read-only flags included."""

import re
from pathlib import Path

import pytest
from mcp import Client

pytestmark = pytest.mark.anyio
README = Path(__file__).resolve().parents[3] / "README.md"
ROW = re.compile(r"^\| `(?P<name>[a-z_]+)` \| (?P<desc>.+?) \| (?P<ro>yes|no) \|$", re.MULTILINE)


async def test_readme_lists_every_tool(mcp_client: Client) -> None:
    table = {m["name"]: m["ro"] == "yes" for m in ROW.finditer(README.read_text(encoding="utf-8"))}
    tools = {
        t.name: bool(t.annotations and t.annotations.read_only_hint)
        for t in (await mcp_client.list_tools()).tools
    }
    assert table, "no tool rows found in README"
    assert table == tools

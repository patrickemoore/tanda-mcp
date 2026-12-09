"""Server wiring: every tool is listed and annotated read-only."""

import pytest
from mcp import Client

pytestmark = pytest.mark.anyio


async def test_all_tools_are_read_only(mcp_client: Client) -> None:
    tools = (await mcp_client.list_tools()).tools
    assert len(tools) == 25
    for tool in tools:
        assert tool.annotations is not None
        assert tool.annotations.read_only_hint is True
        assert tool.annotations.destructive_hint is False
        assert tool.description


async def test_instructions_are_sent(mcp_client: Client) -> None:
    assert "who_am_i" in (mcp_client.instructions or "")

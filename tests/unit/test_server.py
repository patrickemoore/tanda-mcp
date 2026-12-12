"""Server wiring: every tool is listed and annotated read-only."""

import httpx2
import pytest
from mcp import Client

from tanda_mcp.config import Settings
from tanda_mcp.server import build_server
from tanda_mcp.tanda import TandaClient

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


async def test_health_answers_without_tanda() -> None:
    server = build_server(lambda: TandaClient(Settings(token="t")))
    transport = httpx2.ASGITransport(app=server.streamable_http_app())
    async with httpx2.AsyncClient(transport=transport, base_url="http://test") as http:
        response = await http.get("/health")
    assert (response.status_code, response.text) == (200, "ok")

"""Shared fixtures: an MCP client wired to the server, wired to the fake Tanda."""

from collections.abc import AsyncIterator
from typing import Any

import httpx2
import pytest
from mcp import Client

from tanda_mcp.config import Settings
from tanda_mcp.server import build_server
from tanda_mcp.tanda import TandaClient
from tests.fake_tanda import TOKEN, create_app

BASE = "https://tanda.test/api/v2"


@pytest.fixture
def anyio_backend() -> str:
    """Run async tests on asyncio only."""
    return "asyncio"


def make_tanda(token: str = TOKEN) -> TandaClient:
    """A real TandaClient whose HTTP goes to the in-process fake."""
    transport = httpx2.ASGITransport(app=create_app())
    return TandaClient(Settings(token=token, base_url=BASE), transport=transport)


@pytest.fixture
async def mcp_client() -> AsyncIterator[Client]:
    """An in-process MCP client connected to the server."""
    async with Client(build_server(make_tanda)) as client:
        yield client


async def call(client: Client, tool: str, args: dict[str, Any] | None = None) -> Any:
    """Call a tool and return its decoded JSON (or the error text)."""
    result = await client.call_tool(tool, args or {})
    if result.structured_content is not None:
        return result.structured_content
    text = result.content[0].text  # type: ignore[union-attr]
    return text if result.is_error else __import__("json").loads(text)

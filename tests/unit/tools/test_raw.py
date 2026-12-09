"""The get_endpoint escape hatch."""

import pytest
from mcp import Client

from tests.conftest import call

pytestmark = pytest.mark.anyio


async def test_reads_any_endpoint(mcp_client: Client) -> None:
    assert await call(mcp_client, "get_endpoint", {"path": "/leave_types/"}) == [
        "Annual Leave",
        "Personal/Carer's Leave",
    ]


@pytest.mark.parametrize("path", ["../oauth/token", "https://evil.test/x", "users/1?x=1", "", "users/../me"])
async def test_rejects_unsafe_paths(mcp_client: Client, path: str) -> None:
    result = await mcp_client.call_tool("get_endpoint", {"path": path})
    assert result.is_error
    assert "Not a plain API path" in result.content[0].text  # type: ignore[union-attr]

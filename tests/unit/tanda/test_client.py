"""HTTP behaviour of TandaClient."""

import httpx2
import pytest

from tanda_mcp.config import Settings
from tanda_mcp.tanda import TandaClient, TandaError
from tests.conftest import make_tanda

pytestmark = pytest.mark.anyio


async def test_sends_bearer_token_and_returns_json() -> None:
    async with make_tanda() as client:
        assert (await client.get("users/me"))["id"] == 1


async def test_encodes_params_and_drops_none() -> None:
    seen: list[str] = []

    def handler(request: httpx2.Request) -> httpx2.Response:
        seen.append(str(request.url))
        return httpx2.Response(200, json=[])

    client = TandaClient(
        Settings("t", "https://x.test/api/v2"), transport=httpx2.MockTransport(handler)
    )
    async with client:
        await client.get("/users", {"show_wages": True, "page": 2, "skip": None, "off": False})
    assert seen == ["https://x.test/api/v2/users?show_wages=true&page=2&off=false"]


async def test_error_status_raises_readable_error() -> None:
    async with make_tanda(token="wrong") as client:
        with pytest.raises(TandaError, match=r"401.*revoked.*Invalid access token") as info:
            await client.get("users")
    assert info.value.status == 401


async def test_network_failure_is_wrapped() -> None:
    def handler(request: httpx2.Request) -> httpx2.Response:
        raise httpx2.ConnectError("boom", request=request)

    client = TandaClient(
        Settings("t", "https://x.test/api/v2"), transport=httpx2.MockTransport(handler)
    )
    async with client:
        with pytest.raises(TandaError, match="Could not reach Tanda: ConnectError"):
            await client.get("users")

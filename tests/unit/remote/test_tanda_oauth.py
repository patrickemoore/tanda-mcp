"""Tanda token endpoint edge cases."""

import httpx2
import pytest

from tanda_mcp.remote.tanda_oauth import TandaOAuth
from tanda_mcp.tanda import TandaError
from tests.unit.remote.helpers import SETTINGS

pytestmark = pytest.mark.anyio


def oauth(response: httpx2.Response) -> TandaOAuth:
    return TandaOAuth(SETTINGS, httpx2.MockTransport(lambda _request: response))


async def test_token_without_expiry() -> None:
    grant = await oauth(httpx2.Response(200, json={"access_token": "t"})).exchange("c")
    assert (grant.access_token, grant.refresh_token, grant.expires_at) == ("t", None, None)


async def test_response_without_token_is_an_error() -> None:
    with pytest.raises(TandaError, match="no access_token"):
        await oauth(httpx2.Response(200, json={"error": "x"})).exchange("c")

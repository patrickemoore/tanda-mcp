"""Provider paths the full-flow tests don't reach."""

import time

import httpx2
import pytest
from mcp.server.auth.provider import TokenError

from tanda_mcp.remote.provider import TandaProvider
from tanda_mcp.remote.sealing import Sealer
from tanda_mcp.remote.tanda_oauth import TandaOAuth
from tests.fake_tanda import create_app
from tests.fake_tanda.oauth import REFRESH, TOKEN
from tests.unit.remote.helpers import SETTINGS

pytestmark = pytest.mark.anyio
PROVIDER = TandaProvider(
    Sealer(SETTINGS.seal_key), TandaOAuth(SETTINGS, httpx2.ASGITransport(app=create_app()))
)
EXPIRED = time.time() - 1


async def test_unknown_client() -> None:
    assert await PROVIDER.get_client("nope") is None


async def test_fresh_grant_is_reused() -> None:
    grant = {"access": "a", "refresh": None, "expires_at": None}
    assert await PROVIDER._fresh(grant) is grant


async def test_expired_grant_is_refreshed_upstream() -> None:
    grant = await PROVIDER._fresh({"access": "old", "refresh": REFRESH, "expires_at": EXPIRED})
    assert grant["access"] == TOKEN


async def test_expired_without_refresh_asks_for_sign_in() -> None:
    with pytest.raises(TokenError, match="sign in again"):
        await PROVIDER._fresh({"access": "old", "refresh": None, "expires_at": EXPIRED})


async def test_rejected_refresh_is_a_token_error() -> None:
    with pytest.raises(TokenError, match="400"):
        await PROVIDER._fresh({"access": "old", "refresh": "bad", "expires_at": EXPIRED})

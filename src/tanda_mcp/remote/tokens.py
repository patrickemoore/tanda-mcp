"""Mint and read this server's sealed authorization codes and tokens."""

import time
from typing import Any

from mcp.server.auth.provider import AccessToken, AuthorizationCode, RefreshToken
from mcp.shared.auth import OAuthToken

from tanda_mcp.remote.sealing import Sealer
from tanda_mcp.remote.tanda_oauth import TandaGrant

CODE_TTL, ACCESS_TTL, REFRESH_TTL = 120, 3600, 30 * 24 * 3600


class TandaAccessToken(AccessToken):
    """An access token that carries the user's Tanda token inside the seal."""

    tanda_token: str


class TandaCode(AuthorizationCode):
    """An authorization code holding the Tanda grant until it is exchanged."""

    grant: dict[str, Any]


class TandaRefresh(RefreshToken):
    """A refresh token holding the Tanda grant."""

    grant: dict[str, Any]


def grant_dict(grant: TandaGrant) -> dict[str, Any]:
    """Serialise a grant for sealing."""
    return {
        "access": grant.access_token,
        "refresh": grant.refresh_token,
        "expires_at": grant.expires_at,
    }


def read_code(sealer: Sealer, code: str) -> TandaCode | None:
    """Open an authorization code."""
    body = sealer.open("code", code)
    return TandaCode(code=code, **body) if body else None


def read_access(sealer: Sealer, token: str) -> TandaAccessToken | None:
    """Open an access token."""
    body = sealer.open("access", token)
    return TandaAccessToken(token=token, **body) if body else None


def read_refresh(sealer: Sealer, token: str) -> TandaRefresh | None:
    """Open a refresh token."""
    body = sealer.open("refresh", token)
    return TandaRefresh(token=token, **body) if body else None


def issue(
    sealer: Sealer, client_id: str, scopes: list[str], grant: dict[str, Any], resource: str | None
) -> OAuthToken:
    """Mint an access token (at most an hour, or until Tanda's expires) and a refresh token."""
    ttl = ACCESS_TTL
    if grant.get("expires_at"):
        ttl = max(1, min(ttl, int(grant["expires_at"] - time.time())))
    common = {"client_id": client_id, "scopes": scopes, "resource": resource}
    access = sealer.seal(
        "access",
        {**common, "tanda_token": grant["access"], "expires_at": int(time.time()) + ttl},
        ttl,
    )
    refresh = sealer.seal("refresh", {**common, "grant": grant}, REFRESH_TTL)
    return OAuthToken(
        access_token=access, expires_in=ttl, scope=" ".join(scopes), refresh_token=refresh
    )

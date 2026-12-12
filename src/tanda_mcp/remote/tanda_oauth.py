"""The server's own OAuth client for Tanda (authorization code flow)."""

import time
from dataclasses import dataclass
from urllib.parse import urlencode

import httpx2

from tanda_mcp.remote.settings import RemoteSettings
from tanda_mcp.tanda.errors import TandaError, from_response


@dataclass(frozen=True, slots=True)
class TandaGrant:
    """Tokens Tanda issued for one user."""

    access_token: str
    refresh_token: str | None
    expires_at: int | None


class TandaOAuth:
    """Builds Tanda sign-in URLs and swaps codes for tokens."""

    def __init__(
        self, settings: RemoteSettings, transport: httpx2.AsyncBaseTransport | None = None
    ) -> None:
        """``transport`` is for tests."""
        self._settings = settings
        self._transport = transport

    def authorize_url(self, state: str) -> str:
        """Where to send the user to approve access in Tanda."""
        s = self._settings
        query = {
            "client_id": s.client_id,
            "redirect_uri": s.callback_url,
            "response_type": "code",
            "scope": s.scopes,
            "state": state,
        }
        return f"{s.tanda_url}/api/oauth/authorize?{urlencode(query)}"

    async def exchange(self, code: str) -> TandaGrant:
        """Swap Tanda's authorization code for tokens."""
        return await self._token({"grant_type": "authorization_code", "code": code})

    async def refresh(self, refresh_token: str) -> TandaGrant:
        """Use a Tanda refresh token to get a fresh access token."""
        return await self._token({"grant_type": "refresh_token", "refresh_token": refresh_token})

    async def _token(self, form: dict[str, str]) -> TandaGrant:
        s = self._settings
        body = {
            **form,
            "client_id": s.client_id,
            "client_secret": s.client_secret,
            "redirect_uri": s.callback_url,
        }
        async with httpx2.AsyncClient(transport=self._transport, timeout=30.0) as http:
            response = await http.post(f"{s.tanda_url}/api/oauth/token", data=body)
        if response.is_error:
            raise from_response(response)
        data = response.json()
        if "access_token" not in data:
            raise TandaError(response.status_code, "Tanda's token response had no access_token")
        expires_in = data.get("expires_in")
        expires_at = int(time.time()) + int(expires_in) if expires_in else None
        return TandaGrant(data["access_token"], data.get("refresh_token"), expires_at)

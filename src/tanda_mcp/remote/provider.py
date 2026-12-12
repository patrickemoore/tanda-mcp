"""OAuth authorization server for MCP clients that hands sign-in to Tanda.

Clients register dynamically and use PKCE (the MCP SDK checks both). Nothing is stored:
client ids, codes and tokens are sealed blobs, see ``sealing.py``.
"""

import time
from typing import Any, Final

from mcp.server.auth.provider import AuthorizationParams, TokenError
from mcp.shared.auth import OAuthClientInformationFull, OAuthToken

from tanda_mcp.remote import tokens
from tanda_mcp.remote.sealing import Sealer
from tanda_mcp.remote.tanda_oauth import TandaOAuth
from tanda_mcp.tanda.errors import TandaError

STATE_TTL = 600
INVALID: Final = "invalid_grant"


class TandaProvider:
    """Implements the SDK's ``OAuthAuthorizationServerProvider`` protocol."""

    def __init__(self, sealer: Sealer, tanda: TandaOAuth) -> None:
        """Use ``sealer`` for every blob and ``tanda`` for upstream sign-in."""
        self.sealer, self.tanda = sealer, tanda

    async def register_client(self, client_info: OAuthClientInformationFull) -> None:
        """Replace the generated id with one that carries the registration itself."""
        body = client_info.model_dump(mode="json", exclude={"client_id"}, exclude_none=True)
        client_info.client_id = self.sealer.seal("client", body)

    async def get_client(self, client_id: str) -> OAuthClientInformationFull | None:
        """Rebuild a registered client from its id."""
        body = self.sealer.open("client", client_id)
        return OAuthClientInformationFull(client_id=client_id, **body) if body else None

    async def authorize(
        self, client: OAuthClientInformationFull, params: AuthorizationParams
    ) -> str:
        """Send the user to Tanda, carrying the client's request in the state."""
        pending = params.model_dump(mode="json") | {"client_id": client.client_id}
        return self.tanda.authorize_url(self.sealer.seal("state", pending, STATE_TTL))

    async def load_authorization_code(
        self, client: OAuthClientInformationFull, code: str
    ) -> tokens.TandaCode | None:
        """Open a code minted by the Tanda callback."""
        found = tokens.read_code(self.sealer, code)
        return found if found and found.client_id == client.client_id else None

    async def exchange_authorization_code(
        self, client: OAuthClientInformationFull, authorization_code: tokens.TandaCode
    ) -> OAuthToken:
        """Issue tokens wrapping the Tanda grant."""
        code = authorization_code
        return tokens.issue(
            self.sealer, str(client.client_id), code.scopes, code.grant, code.resource
        )

    async def load_refresh_token(
        self, client: OAuthClientInformationFull, token: str
    ) -> tokens.TandaRefresh | None:
        """Open a refresh token for this client."""
        found = tokens.read_refresh(self.sealer, token)
        return found if found and found.client_id == client.client_id else None

    async def exchange_refresh_token(
        self,
        client: OAuthClientInformationFull,
        refresh_token: tokens.TandaRefresh,
        scopes: list[str],
    ) -> OAuthToken:
        """Rotate tokens, refreshing upstream first if Tanda's token has expired."""
        grant = await self._fresh(refresh_token.grant)
        chosen = scopes or refresh_token.scopes
        return tokens.issue(
            self.sealer, str(client.client_id), chosen, grant, refresh_token.resource
        )

    async def load_access_token(self, token: str) -> tokens.TandaAccessToken | None:
        """Open an access token presented to /mcp."""
        return tokens.read_access(self.sealer, token)

    async def revoke_token(self, token: object) -> None:
        """Sealed tokens cannot be revoked early; they expire. Revocation is not advertised."""

    async def _fresh(self, grant: dict[str, Any]) -> dict[str, Any]:
        expires_at = grant.get("expires_at")
        if expires_at is None or expires_at > time.time() + 60:
            return grant
        if not grant.get("refresh"):
            raise TokenError(INVALID, "Tanda session expired; sign in again")
        try:
            return tokens.grant_dict(await self.tanda.refresh(grant["refresh"]))
        except TandaError as exc:
            raise TokenError(INVALID, str(exc)) from exc

"""Assemble the remote (OAuth-protected) server."""

import httpx2
from mcp.server.auth.settings import AuthSettings, ClientRegistrationOptions
from mcp.server.mcpserver import MCPServer
from pydantic import AnyHttpUrl

from tanda_mcp.config import Settings
from tanda_mcp.remote.callback import make_callback
from tanda_mcp.remote.provider import TandaProvider
from tanda_mcp.remote.sealing import Sealer
from tanda_mcp.remote.settings import RemoteSettings
from tanda_mcp.remote.tanda_oauth import TandaOAuth
from tanda_mcp.server import build_server
from tanda_mcp.tanda import TandaClient


def build_remote_server(
    settings: RemoteSettings, transport: httpx2.AsyncBaseTransport | None = None
) -> MCPServer[TandaClient]:
    """Server whose tools act as whichever Tanda user signed in; ``transport`` is for tests."""
    provider = TandaProvider(Sealer(settings.seal_key), TandaOAuth(settings, transport))
    auth = AuthSettings(
        issuer_url=AnyHttpUrl(settings.public_url),
        resource_server_url=AnyHttpUrl(f"{settings.public_url}/mcp"),
        client_registration_options=ClientRegistrationOptions(enabled=True),
        validate_token_resource=False,
    )
    api = Settings(token="", base_url=f"{settings.tanda_url}/api/v2")
    server = build_server(
        lambda: TandaClient(api, transport), auth_server_provider=provider, auth=auth
    )
    server.custom_route("/oauth/tanda/callback", methods=["GET"])(make_callback(provider))
    return server

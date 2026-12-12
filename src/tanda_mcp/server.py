"""Build the MCP server."""

from collections.abc import AsyncIterator, Callable
from contextlib import AbstractAsyncContextManager, asynccontextmanager
from importlib.metadata import version
from typing import Any

from mcp.server.mcpserver import MCPServer
from starlette.requests import Request
from starlette.responses import PlainTextResponse, Response

from tanda_mcp.tanda import TandaClient
from tanda_mcp.tools import register_all

INSTRUCTIONS = """\
Read-only access to one Tanda (workforce management) account.
Start with who_am_i to learn the organisation. Staff are identified by numeric user ids;
use list_users or search to find them. Dates are YYYY-MM-DD in the organisation's time zone.
Use list_staff_names to put names on user ids. Staff personal and HR details are not available.
Tools return Tanda's JSON; summarise it for the user rather than repeating it.
"""

ClientFactory = Callable[[], TandaClient]


def build_server(make_client: ClientFactory, **auth: Any) -> MCPServer[TandaClient]:  # noqa: ANN401
    """Create a server whose tools share one ``TandaClient`` per run.

    ``auth`` is for remote mode.
    """
    server: MCPServer[TandaClient] = MCPServer(
        name="tanda-mcp",
        title="Tanda",
        instructions=INSTRUCTIONS,
        version=version("tanda-mcp"),
        lifespan=_lifespan(make_client),
        **auth,
    )
    register_all(server)
    server.custom_route("/health", methods=["GET"])(health)
    return server


async def health(_: Request) -> Response:
    """Answer uptime checks and smoke tests without calling Tanda."""
    return PlainTextResponse("ok")


def _lifespan(
    make_client: ClientFactory,
) -> Callable[[MCPServer[Any]], AbstractAsyncContextManager[TandaClient]]:
    @asynccontextmanager
    async def lifespan(_: MCPServer[Any]) -> AsyncIterator[TandaClient]:
        async with make_client() as client:
            yield client

    return lifespan

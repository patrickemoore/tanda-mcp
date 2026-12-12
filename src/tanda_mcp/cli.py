"""Command line entry point: ``tanda-mcp``."""

import argparse
import os
import sys
from collections.abc import Sequence

from mcp.server.mcpserver import MCPServer

from tanda_mcp.config import ConfigError, load_settings
from tanda_mcp.privacy import user_fields
from tanda_mcp.remote.app import build_remote_server
from tanda_mcp.remote.settings import load_remote_settings
from tanda_mcp.server import build_server
from tanda_mcp.tanda import TandaClient

LOOPBACK = {"127.0.0.1", "localhost", "::1"}
EXPOSED_WARNING = (
    "tanda-mcp: warning: HTTP mode has no authentication of its own. Anyone who can reach this "
    "port can read your Tanda data. Keep it on localhost or behind an authenticating proxy."
)


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """Parse command line options."""
    parser = argparse.ArgumentParser(
        prog="tanda-mcp", description="Read-only MCP server for Tanda."
    )
    parser.add_argument(
        "--http", action="store_true", help="serve streamable HTTP instead of stdio"
    )
    parser.add_argument("--host", default="127.0.0.1", help="HTTP bind address (default 127.0.0.1)")
    port = int(os.environ.get("PORT", "8000"))
    parser.add_argument("--port", type=int, default=port, help="HTTP port (default $PORT or 8000)")
    parser.add_argument(
        "--remote",
        action="store_true",
        help="HTTP with OAuth sign-in via Tanda (see docs/remote.md)",
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> None:
    """Load settings from the environment and run the server."""
    args = parse_args(argv)
    try:
        server = _server(remote=args.remote)
    except ConfigError as exc:
        sys.exit(f"tanda-mcp: {exc}")
    if args.remote:
        server.run("streamable-http", host=args.host, port=args.port, stateless_http=True)
    elif args.http:
        if args.host not in LOOPBACK:
            print(EXPOSED_WARNING, file=sys.stderr)  # noqa: T201
        server.run("streamable-http", host=args.host, port=args.port)
    else:
        server.run()


def _server(*, remote: bool) -> MCPServer[TandaClient]:
    user_fields()  # refuse a TANDA_USER_FIELDS that names HR data before serving anything
    if remote:
        return build_remote_server(load_remote_settings())
    settings = load_settings()
    return build_server(lambda: TandaClient(settings))

"""Command line entry point: ``tanda-mcp``."""

import argparse
import sys
from collections.abc import Sequence

from tanda_mcp.config import ConfigError, load_settings
from tanda_mcp.server import build_server
from tanda_mcp.tanda import TandaClient

LOOPBACK = {"127.0.0.1", "localhost", "::1"}
EXPOSED_WARNING = (
    "tanda-mcp: warning: HTTP mode has no authentication of its own. Anyone who can reach this "
    "port can read your Tanda data. Keep it on localhost or behind an authenticating proxy."
)


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """Parse command line options."""
    parser = argparse.ArgumentParser(prog="tanda-mcp", description="Read-only MCP server for Tanda.")
    parser.add_argument("--http", action="store_true", help="serve streamable HTTP instead of stdio")
    parser.add_argument("--host", default="127.0.0.1", help="HTTP bind address (default 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8000, help="HTTP port (default 8000)")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> None:
    """Load settings from the environment and run the server."""
    args = parse_args(argv)
    try:
        settings = load_settings()
    except ConfigError as exc:
        sys.exit(f"tanda-mcp: {exc}")
    server = build_server(lambda: TandaClient(settings))
    if args.http:
        if args.host not in LOOPBACK:
            print(EXPOSED_WARNING, file=sys.stderr)  # noqa: T201
        server.run("streamable-http", host=args.host, port=args.port)
    else:
        server.run()

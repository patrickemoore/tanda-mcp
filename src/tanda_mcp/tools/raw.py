"""Escape hatch: any read-only Tanda v2 endpoint."""

import re
from typing import Annotated

from mcp.server.mcpserver.exceptions import ToolError
from mcp_types import TextContent
from pydantic import Field

from tanda_mcp.tools.common import Ctx, get

SAFE_PATH = re.compile(r"^[a-z0-9_]+(/[A-Za-z0-9_:-]+)*$")


async def get_endpoint(
    ctx: Ctx,
    path: Annotated[str, Field(description="Path after /api/v2/, e.g. 'leave_types' or 'awards/1'")],
    params: Annotated[dict[str, str] | None, Field(description="Query parameters")] = None,
) -> TextContent:
    """GET any Tanda API v2 endpoint not covered by another tool. Read-only.

    See https://my.tanda.co/api/v2/documentation for the endpoint list.
    """
    clean = path.strip().strip("/")
    if not SAFE_PATH.match(clean):
        msg = f"Not a plain API path: {path!r}"
        raise ToolError(msg)
    return await get(ctx, clean, params)

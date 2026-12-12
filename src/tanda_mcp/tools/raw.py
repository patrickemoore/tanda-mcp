"""Escape hatch: any read-only Tanda v2 endpoint."""

import re
from typing import Annotated

from mcp.server.mcpserver.exceptions import ToolError
from mcp_types import TextContent
from pydantic import Field

from tanda_mcp.privacy import user_view
from tanda_mcp.tools.common import Ctx, fetch_json, reply

SAFE_PATH = re.compile(r"^[a-z0-9_]+(/[A-Za-z0-9_:-]+)*$")
# Endpoints that exist to hold personal, onboarding or payroll details.
BLOCKED = frozenset(
    {
        "personal_details",
        "super_funds",
        "onboarding_forms",
        "organisation_questions",
        "user_contracts",
    }
)


ApiPath = Annotated[str, Field(description="Path after /api/v2/, e.g. 'leave_types' or 'awards/1'")]


async def get_endpoint(
    ctx: Ctx,
    path: ApiPath,
    params: Annotated[dict[str, str] | None, Field(description="Query parameters")] = None,
) -> TextContent:
    """GET any Tanda API v2 endpoint not covered by another tool. Read-only.

    Staff records come back with the same limited fields as ``list_users``.
    See https://my.tanda.co/api/v2/documentation for the endpoint list.
    """
    clean = path.strip().strip("/")
    if not SAFE_PATH.match(clean):
        msg = f"Not a plain API path: {path!r}"
        raise ToolError(msg)
    top = clean.split("/", 1)[0]
    if top in BLOCKED:
        msg = f"{top} holds personal or payroll details, which this server does not return"
        raise ToolError(msg)
    data = await fetch_json(ctx, clean, params)
    return reply(user_view(data) if top == "users" else data)

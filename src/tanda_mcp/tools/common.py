"""Shared pieces for tool modules."""

import json
from datetime import date
from typing import Annotated, Any

from mcp.server.auth.middleware.auth_context import get_access_token
from mcp.server.mcpserver import Context
from mcp.server.mcpserver.exceptions import ToolError
from mcp_types import TextContent
from pydantic import Field

from tanda_mcp.remote.tokens import TandaAccessToken
from tanda_mcp.tanda import TandaClient, TandaError
from tanda_mcp.tanda.client import Params

Ctx = Context[TandaClient, Any]
Day = Annotated[date, Field(description="Date as YYYY-MM-DD")]
From = Annotated[date, Field(description="Start date (inclusive), YYYY-MM-DD")]
To = Annotated[date, Field(description="End date (inclusive), YYYY-MM-DD")]
UserIds = Annotated[
    list[int] | None,
    Field(description="Only these Tanda user ids; omit for everyone the token can see"),
]


def tanda(ctx: Ctx) -> TandaClient:
    """Return the Tanda client created for this server run."""
    client = ctx.request_context.lifespan_context
    access = get_access_token()
    return client.for_token(access.tanda_token) if isinstance(access, TandaAccessToken) else client


def ids(values: list[int] | None) -> str | None:
    """Join ids the way Tanda's ``user_ids`` parameter expects."""
    return ",".join(str(v) for v in values) if values else None


async def fetch_json(ctx: Ctx, path: str, params: Params | None = None) -> Any:  # noqa: ANN401
    """GET from Tanda, turning failures into tool errors the model can read."""
    try:
        return await tanda(ctx).get(path, params)
    except TandaError as exc:
        raise ToolError(str(exc)) from exc


async def get(ctx: Ctx, path: str, params: Params | None = None) -> TextContent:
    """GET from Tanda and hand the JSON to the model unchanged, as one text block."""
    data = await fetch_json(ctx, path, params)
    return TextContent(type="text", text=json.dumps(data, separators=(",", ":")))

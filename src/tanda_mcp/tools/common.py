"""Shared pieces for tool modules."""

import json
from datetime import date
from typing import Annotated, Any

from mcp.server.auth.middleware.auth_context import get_access_token
from mcp.server.mcpserver import Context
from mcp.server.mcpserver.exceptions import ToolError
from mcp_types import TextContent
from pydantic import Field

from tanda_mcp.privacy import scrub
from tanda_mcp.remote.tokens import TandaAccessToken
from tanda_mcp.tanda import TandaClient, TandaError
from tanda_mcp.tanda.client import Params

Ctx = Context[TandaClient, Any]
Day = Annotated[date, Field(description="Date as YYYY-MM-DD")]
From = Annotated[date, Field(description="Start date (inclusive), YYYY-MM-DD")]
To = Annotated[date, Field(description="End date (inclusive), YYYY-MM-DD")]
CostFlag = Annotated[bool, Field(description="Include wage costs (needs the cost scope)")]
Names = Annotated[bool, Field(description="Add user, team and location names to each row")]
LocationId = Annotated[int | None, Field(ge=1, description="Only this location (site)")]
DepartmentId = Annotated[int | None, Field(ge=1, description="Only this department (team)")]
RecordId = Annotated[int, Field(ge=1, description="Tanda record id")]
UserIds = Annotated[
    list[int] | None,
    Field(description="Only these Tanda user ids; omit for everyone the token can see"),
]


def tanda(ctx: Ctx) -> TandaClient:
    """Return the Tanda client created for this server run."""
    client = ctx.request_context.lifespan_context
    access = get_access_token()
    return client.for_token(access.tanda_token) if isinstance(access, TandaAccessToken) else client


def span(
    from_date: date, to_date: date, user_ids: list[int] | None, **extra: int | bool | None
) -> Params:
    """Query for a date range, optional staff and extra options (``False`` options are left out)."""
    rest = {k: (None if v is False else v) for k, v in extra.items()}
    return {
        "from": from_date.isoformat(),
        "to": to_date.isoformat(),
        "user_ids": ids(user_ids),
        **rest,
    }


def ids(values: list[int] | None) -> str | None:
    """Join ids the way Tanda's ``user_ids`` parameter expects."""
    return ",".join(str(v) for v in values) if values else None


def in_department(rows: Any, department_id: int | None) -> Any:  # noqa: ANN401 - any JSON
    """Keep rows whose ``department_id`` matches, when a department is given."""
    if department_id is None or not isinstance(rows, list):
        return rows
    return [r for r in rows if r.get("department_id") == department_id]


async def fetch_json(ctx: Ctx, path: str, params: Params | None = None) -> Any:  # noqa: ANN401
    """GET from Tanda, turning failures into tool errors the model can read."""
    try:
        return await tanda(ctx).get(path, params)
    except TandaError as exc:
        raise ToolError(str(exc)) from exc


def reply(data: Any, *, clean: bool = True) -> TextContent:  # noqa: ANN401 - any JSON
    """Hand JSON to the model as one compact text block.

    Sensitive HR keys are removed unless ``clean`` is off.
    """
    return TextContent(
        type="text", text=json.dumps(scrub(data) if clean else data, separators=(",", ":"))
    )


async def get(ctx: Ctx, path: str, params: Params | None = None) -> TextContent:
    """GET from Tanda and hand the JSON to the model, minus sensitive HR keys."""
    return reply(await fetch_json(ctx, path, params))

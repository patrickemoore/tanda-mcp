"""Leave requests and balances."""

from typing import Annotated, Literal

from mcp_types import TextContent
from pydantic import Field

from tanda_mcp.tools.common import Ctx, From, RecordId, To, UserIds, fetch_json, get, ids, reply

Status = Literal["pending", "approved", "rejected"]


async def list_leave(
    ctx: Ctx,
    from_date: From,
    to_date: To,
    user_ids: UserIds = None,
    status: Annotated[Status | None, Field(description="Only requests with this status")] = None,
) -> TextContent:
    """List leave requests overlapping two dates."""
    params = {"from": from_date.isoformat(), "to": to_date.isoformat(), "user_ids": ids(user_ids)}
    rows = await fetch_json(ctx, "leave", params)
    if status and isinstance(rows, list):
        rows = [r for r in rows if r.get("status") == status]
    return reply(rows)


async def get_leave_request(ctx: Ctx, leave_id: RecordId) -> TextContent:
    """Return one leave request by id."""
    return await get(ctx, f"leave/{leave_id}")


async def list_leave_balances(
    ctx: Ctx,
    user_ids: Annotated[
        list[int], Field(min_length=1, description="Tanda user ids (Tanda requires at least one)")
    ],
) -> TextContent:
    """Return accrued leave balances per leave type for the given staff."""
    return await get(ctx, "leave_balances", {"user_ids": ids(user_ids)})

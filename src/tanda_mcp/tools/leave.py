"""Leave requests and balances."""

from typing import Annotated

from mcp_types import TextContent
from pydantic import Field

from tanda_mcp.tools.common import Ctx, From, To, UserIds, get, ids


async def list_leave(ctx: Ctx, from_date: From, to_date: To, user_ids: UserIds = None) -> TextContent:
    """List leave requests (any status) overlapping two dates."""
    params = {"from": from_date.isoformat(), "to": to_date.isoformat(), "user_ids": ids(user_ids)}
    return await get(ctx, "leave", params)


async def list_leave_balances(
    ctx: Ctx,
    user_ids: Annotated[list[int], Field(min_length=1, description="Tanda user ids (Tanda requires at least one)")],
) -> TextContent:
    """Return accrued leave balances per leave type for the given staff."""
    return await get(ctx, "leave_balances", {"user_ids": ids(user_ids)})

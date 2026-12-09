"""Leave requests and balances."""

from mcp_types import TextContent

from tanda_mcp.tools.common import Ctx, From, To, UserIds, get, ids


async def list_leave(ctx: Ctx, from_date: From, to_date: To, user_ids: UserIds = None) -> TextContent:
    """List leave requests (any status) overlapping two dates."""
    params = {"from": from_date.isoformat(), "to": to_date.isoformat(), "user_ids": ids(user_ids)}
    return await get(ctx, "leave", params)


async def list_leave_balances(ctx: Ctx, user_ids: UserIds = None) -> TextContent:
    """Return accrued leave balances per staff member and leave type."""
    return await get(ctx, "leave_balances", {"user_ids": ids(user_ids)})

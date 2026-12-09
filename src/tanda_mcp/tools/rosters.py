"""Rosters and scheduled shifts."""

from mcp_types import TextContent

from tanda_mcp.tools.common import Ctx, Day, From, To, UserIds, get, ids


async def get_roster(ctx: Ctx, day: Day) -> TextContent:
    """Return the roster (week of schedules) that contains ``day``."""
    return await get(ctx, f"rosters/on/{day.isoformat()}")


async def list_schedules(ctx: Ctx, from_date: From, to_date: To, user_ids: UserIds = None) -> TextContent:
    """List scheduled (rostered) shifts between two dates."""
    params = {"from": from_date.isoformat(), "to": to_date.isoformat(), "user_ids": ids(user_ids)}
    return await get(ctx, "schedules", params)


async def list_unavailability(ctx: Ctx, from_date: From, to_date: To, user_ids: UserIds = None) -> TextContent:
    """List times staff have said they are unavailable to work."""
    params = {"from": from_date.isoformat(), "to": to_date.isoformat(), "user_ids": ids(user_ids)}
    return await get(ctx, "unavailability", params)

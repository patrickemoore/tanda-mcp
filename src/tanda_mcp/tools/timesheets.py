"""Worked shifts, timesheets and clock-ins."""

from typing import Annotated

from mcp_types import TextContent
from pydantic import Field

from tanda_mcp.tools.common import Ctx, Day, From, To, UserIds, get, ids


async def list_shifts(ctx: Ctx, from_date: From, to_date: To, user_ids: UserIds = None) -> TextContent:
    """List worked shifts (actual start, finish and breaks) between two dates."""
    params = {"from": from_date.isoformat(), "to": to_date.isoformat(), "user_ids": ids(user_ids)}
    return await get(ctx, "shifts", params)


async def get_timesheets(ctx: Ctx, day: Day) -> TextContent:
    """Return every staff member's timesheet for the pay period containing ``day``."""
    return await get(ctx, f"timesheets/on/{day.isoformat()}")


async def list_clockins(
    ctx: Ctx,
    from_date: From,
    to_date: To,
    user_id: Annotated[int | None, Field(ge=1, description="Only this user")] = None,
) -> TextContent:
    """List raw clock in, clock out and break events from time clocks."""
    params = {"from": from_date.isoformat(), "to": to_date.isoformat(), "user_id": user_id}
    return await get(ctx, "clockins", params)

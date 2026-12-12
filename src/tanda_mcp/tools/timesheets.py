"""Timesheets (a pay period of worked shifts per person)."""

from typing import Annotated

from mcp_types import TextContent
from pydantic import Field

from tanda_mcp.tools.common import CostFlag, Ctx, Day, LocationId, RecordId, get

Approved = Annotated[bool, Field(description="Only approved timesheets")]


async def get_timesheets(  # noqa: PLR0913 - each argument is a Tanda filter
    ctx: Ctx,
    *,
    day: Day,
    user_id: Annotated[int | None, Field(ge=1, description="Only this user's timesheet")] = None,
    location_id: LocationId = None,
    approved_only: Approved = False,
    show_costs: CostFlag = False,
) -> TextContent:
    """Return timesheets for the pay period containing ``day``, with names.

    ``location_id`` keeps staff whose home location is that site.
    """
    path = f"timesheets/for/{user_id}/on/{day}" if user_id else f"timesheets/on/{day}"
    flags = {"approved_only": approved_only or None, "show_costs": show_costs or None}
    return await get(
        ctx,
        path,
        {"include_names": True, "report_location_id": None if user_id else location_id, **flags},
    )


async def get_timesheet(
    ctx: Ctx,
    timesheet_id: RecordId,
    show_costs: CostFlag = False,  # noqa: FBT002
) -> TextContent:
    """Return one timesheet by id, with its shifts."""
    return await get(
        ctx, f"timesheets/{timesheet_id}", {"include_names": True, "show_costs": show_costs or None}
    )

"""Worked shifts and clock-ins."""

from typing import Annotated

from mcp.server.mcpserver.exceptions import ToolError
from mcp_types import TextContent
from pydantic import Field

from tanda_mcp.tools.common import (
    CostFlag,
    Ctx,
    DepartmentId,
    From,
    LocationId,
    Names,
    RecordId,
    To,
    UserIds,
    fetch_json,
    get,
    in_department,
    reply,
    span,
)


async def list_shifts(  # noqa: PLR0913 - each argument is a Tanda filter
    ctx: Ctx,
    *,
    from_date: From,
    to_date: To,
    user_ids: UserIds = None,
    location_id: LocationId = None,
    department_id: DepartmentId = None,
    include_names: Names = True,
    show_costs: CostFlag = False,
) -> TextContent:
    """List worked shifts (actual start, finish and breaks) between two dates.

    ``location_id`` keeps staff whose home location is that site.
    """
    opts = {"include_names": include_names, "show_costs": show_costs}
    params = span(from_date, to_date, user_ids, report_location_id=location_id, **opts)
    return reply(in_department(await fetch_json(ctx, "shifts", params), department_id))


async def get_shift(ctx: Ctx, shift_id: RecordId, show_costs: CostFlag = False) -> TextContent:  # noqa: FBT002
    """Return one worked shift by id, with names."""
    return await get(
        ctx, f"shifts/{shift_id}", {"include_names": True, "show_costs": show_costs or None}
    )


async def list_clockins(
    ctx: Ctx,
    from_date: From,
    to_date: To,
    user_id: Annotated[int | None, Field(ge=1, description="This user's clock-ins")] = None,
    device_id: Annotated[int | None, Field(ge=1, description="This time clock's clock-ins")] = None,
) -> TextContent:
    """List raw clock in, clock out and break events for one user or one time clock."""
    if user_id is None and device_id is None:
        msg = "Tanda needs user_id or device_id for clock-ins"
        raise ToolError(msg)
    params = {
        "from": from_date.isoformat(),
        "to": to_date.isoformat(),
        "user_id": user_id,
        "device_id": device_id,
    }
    return await get(ctx, "clockins", params)

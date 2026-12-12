"""Rosters and scheduled (planned) shifts."""

from mcp_types import TextContent

from tanda_mcp.tools.common import (
    CostFlag,
    Ctx,
    Day,
    DepartmentId,
    From,
    LocationId,
    Names,
    RecordId,
    To,
    UserIds,
    fetch_json,
    get,
    ids,
    in_department,
    reply,
    span,
)


async def get_roster(ctx: Ctx, day: Day, show_costs: CostFlag = False) -> TextContent:  # noqa: FBT002
    """Return the roster (week of schedules) that contains ``day``."""
    return await get(ctx, f"rosters/on/{day.isoformat()}", {"show_costs": show_costs or None})


async def list_schedules(  # noqa: PLR0913 - each argument is a Tanda filter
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
    """List scheduled (rostered) shifts between two dates, at most 7 days apart (Tanda's limit)."""
    opts = {"include_names": include_names, "show_costs": show_costs}
    params = span(from_date, to_date, user_ids, location_id=location_id, **opts)
    return reply(in_department(await fetch_json(ctx, "schedules", params), department_id))


async def get_schedule(ctx: Ctx, schedule_id: RecordId, include_names: Names = True) -> TextContent:  # noqa: FBT002
    """Return one scheduled shift by id."""
    return await get(ctx, f"schedules/{schedule_id}", {"include_names": include_names})


async def list_availability(
    ctx: Ctx, from_date: From, to_date: To, user_ids: UserIds = None
) -> TextContent:
    """Return each staff member's day-by-day available hours (Tanda's effective availability).

    Without ``user_ids`` Tanda caps the range at 31 days.
    """
    params = {"from": from_date.isoformat(), "to": to_date.isoformat(), "user_ids": ids(user_ids)}
    return await get(ctx, "availability/effective", params)

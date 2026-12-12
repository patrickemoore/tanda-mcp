"""Organisation structure and calendar."""

from typing import Annotated, Literal

from mcp_types import TextContent
from pydantic import Field

from tanda_mcp.tools.common import (
    Ctx,
    Day,
    DepartmentId,
    From,
    LocationId,
    To,
    fetch_json,
    get,
    reply,
)


async def list_departments(ctx: Ctx, location_id: LocationId = None) -> TextContent:
    """List departments (teams) with their location and staff ids."""
    return await get(ctx, "departments", {"location_id": location_id})


async def list_locations(ctx: Ctx) -> TextContent:
    """List locations (sites) in the organisation, with their addresses."""
    return reply(await fetch_json(ctx, "locations"), clean=False)


async def list_qualifications(ctx: Ctx) -> TextContent:
    """List qualification types (licences, certificates) defined in Tanda."""
    return await get(ctx, "qualifications")


async def list_custom_events(ctx: Ctx, from_date: From, to_date: To) -> TextContent:
    """List custom calendar events (public holidays, promotions) between two dates."""
    return await get(
        ctx, "custom_events", {"from": from_date.isoformat(), "to": to_date.isoformat()}
    )


async def get_sales_targets(
    ctx: Ctx,
    day: Day,
    period: Annotated[
        Literal["day", "week"], Field(description="Target for that day or its week")
    ] = "week",
    location_id: LocationId = None,
    department_id: DepartmentId = None,
) -> TextContent:
    """Return roster sales targets (expected demand) for a day or week."""
    params = {"location_id": location_id, "department_id": department_id}
    return await get(ctx, f"rosters/sales_targets/{period}/{day.isoformat()}", params)

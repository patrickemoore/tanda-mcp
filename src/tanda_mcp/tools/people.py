"""People and organisation structure."""

from typing import Annotated

from mcp_types import TextContent
from pydantic import Field

from tanda_mcp.tools.common import Ctx, get


async def who_am_i(ctx: Ctx) -> TextContent:
    """Return the Tanda user and organisation the token belongs to."""
    return await get(ctx, "users/me")


async def list_users(
    ctx: Ctx,
    page: Annotated[int, Field(ge=1)] = 1,
    page_size: Annotated[int, Field(ge=1, le=100)] = 50,
    show_wages: Annotated[bool, Field(description="Include pay rates (needs the cost scope)")] = False,  # noqa: FBT002
) -> TextContent:
    """List active staff with their ids, departments and contact details."""
    params = {"page": page, "page_size": page_size, "show_wages": show_wages or None}
    return await get(ctx, "users", params)


async def get_user(ctx: Ctx, user_id: Annotated[int, Field(ge=1)]) -> TextContent:
    """Return one staff member by Tanda user id."""
    return await get(ctx, f"users/{user_id}")


async def list_departments(ctx: Ctx) -> TextContent:
    """List departments (teams) with their location and staff ids."""
    return await get(ctx, "departments")


async def list_locations(ctx: Ctx) -> TextContent:
    """List locations (sites) in the organisation."""
    return await get(ctx, "locations")


async def list_qualifications(ctx: Ctx) -> TextContent:
    """List qualification types (licences, certificates) defined in Tanda."""
    return await get(ctx, "qualifications")

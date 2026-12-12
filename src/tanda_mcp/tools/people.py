"""Staff. Every user record passes the privacy allowlist in ``tanda_mcp.privacy``."""

from typing import Annotated, Any

from mcp_types import TextContent
from pydantic import Field

from tanda_mcp.privacy import qualification_view, user_view
from tanda_mcp.tools.common import (
    Ctx,
    DepartmentId,
    LocationId,
    RecordId,
    UserIds,
    fetch_json,
    get,
    reply,
)

Inactive = Annotated[bool, Field(description="Include archived (inactive) staff")]


async def who_am_i(ctx: Ctx) -> TextContent:
    """Return the Tanda user and organisation the token belongs to."""
    return await get(ctx, "users/me")


async def list_users(  # noqa: PLR0913 - each argument is a Tanda filter
    ctx: Ctx,
    *,
    location_id: LocationId = None,
    department_id: DepartmentId = None,
    show_inactive: Inactive = False,
    page: Annotated[int, Field(ge=1)] = 1,
    page_size: Annotated[int, Field(ge=1, le=100)] = 50,
    show_wages: Annotated[
        bool, Field(description="Include pay rates (needs the cost scope)")
    ] = False,
) -> TextContent:
    """List staff: id, name, departments, employment dates and basis, contracted hours, award.

    Contact, personal, bank, tax and other HR details are never returned.
    """
    rows = await _users(
        ctx, location_id, department_id, page=page, page_size=page_size, show_inactive=show_inactive
    )
    return reply(user_view(rows, wages=show_wages))


async def get_user(ctx: Ctx, user_id: RecordId) -> TextContent:
    """Return one staff member by Tanda user id (same fields as ``list_users``)."""
    return reply(user_view(await fetch_json(ctx, f"users/{user_id}")))


async def list_staff_names(
    ctx: Ctx,
    user_ids: UserIds = None,
    location_id: LocationId = None,
    department_id: DepartmentId = None,
) -> dict[str, str]:
    """Map Tanda user ids to names, to label user_ids in shifts, leave or clock-ins.

    Includes archived staff, so names from past records still resolve.
    """
    rows = await _users(ctx, location_id, department_id, show_inactive=True)
    wanted = set(user_ids or ())
    return {str(u["id"]): str(u.get("name")) for u in rows if not wanted or u["id"] in wanted}


async def get_user_qualifications(ctx: Ctx, user_id: RecordId) -> TextContent:
    """List one staff member's qualifications (licences, certificates) with expiry dates."""
    record = await fetch_json(ctx, f"users/{user_id}")
    return reply(
        qualification_view(record.get("qualifications") if isinstance(record, dict) else None)
    )


async def _users(
    ctx: Ctx, location_id: int | None, department_id: int | None, **params: int | bool
) -> list[Any]:
    rows = await fetch_json(ctx, "users", {"location_id": location_id, **params})
    items = rows if isinstance(rows, list) else []
    if department_id is None:
        return items
    return [u for u in items if department_id in (u.get("department_ids") or ())]

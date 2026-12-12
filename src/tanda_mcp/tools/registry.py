"""Register every tool with read-only annotations."""

from collections.abc import Callable
from typing import Any

from mcp.server.mcpserver import MCPServer
from mcp_types import ToolAnnotations

from tanda_mcp.tools import leave, org, people, raw, rosters, search, shifts, timesheets

READ_ONLY = ToolAnnotations(
    read_only_hint=True, destructive_hint=False, idempotent_hint=True, open_world_hint=True
)

TOOLS: tuple[Callable[..., Any], ...] = (
    people.who_am_i,
    people.list_users,
    people.get_user,
    people.list_staff_names,
    people.get_user_qualifications,
    org.list_departments,
    org.list_locations,
    org.list_qualifications,
    org.list_custom_events,
    org.get_sales_targets,
    rosters.get_roster,
    rosters.list_schedules,
    rosters.get_schedule,
    rosters.list_availability,
    shifts.list_shifts,
    shifts.get_shift,
    shifts.list_clockins,
    timesheets.get_timesheets,
    timesheets.get_timesheet,
    leave.list_leave,
    leave.get_leave_request,
    leave.list_leave_balances,
    search.search,
    search.fetch,
    raw.get_endpoint,
)


def register_all(server: MCPServer[Any]) -> None:
    """Add every tool to ``server``."""
    for fn in TOOLS:
        server.add_tool(fn, annotations=READ_ONLY)

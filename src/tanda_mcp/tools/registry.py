"""Register every tool with read-only annotations."""

from collections.abc import Callable
from typing import Any

from mcp.server.mcpserver import MCPServer
from mcp_types import ToolAnnotations

from tanda_mcp.tools import leave, people, raw, rosters, search, timesheets

READ_ONLY = ToolAnnotations(read_only_hint=True, destructive_hint=False, idempotent_hint=True, open_world_hint=True)

TOOLS: tuple[Callable[..., Any], ...] = (
    people.who_am_i,
    people.list_users,
    people.get_user,
    people.list_departments,
    people.list_locations,
    people.list_qualifications,
    rosters.get_roster,
    rosters.list_schedules,
    rosters.list_unavailability,
    timesheets.list_shifts,
    timesheets.get_timesheets,
    timesheets.list_clockins,
    leave.list_leave,
    leave.list_leave_balances,
    search.search,
    search.fetch,
    raw.get_endpoint,
)


def register_all(server: MCPServer[Any]) -> None:
    """Add every tool to ``server``."""
    for fn in TOOLS:
        server.add_tool(fn, annotations=READ_ONLY)

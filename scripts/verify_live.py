"""Call every tool once against a real Tanda account and print a pass/fail table.

Usage: TANDA_TOKEN=... uv run python scripts/verify_live.py

Read-only, like the server. The table shows only status and the shape of each answer
(list length, top-level keys), never the records, so it is safe to paste into docs/verification.md.
"""

import asyncio
import json
import logging
import sys
from datetime import date, timedelta
from typing import Any

from mcp import Client

from tanda_mcp.config import load_settings
from tanda_mcp.server import build_server
from tanda_mcp.tanda import TandaClient

Check = tuple[str, dict[str, Any]]
STATIC: list[Check] = [
    ("list_users", {"page_size": 5}),
    ("list_departments", {}),
    ("list_locations", {}),
    ("list_qualifications", {}),
    ("search", {"query": "a"}),
    ("get_endpoint", {"path": "users/me"}),
]


def checks(today: date, me: int) -> list[Check]:
    """One call per tool, with arguments any account should accept."""
    day, back, ahead = today.isoformat(), (today - timedelta(14)).isoformat(), (today + timedelta(14)).isoformat()
    return [
        *STATIC,
        ("get_user", {"user_id": me}),
        ("get_roster", {"day": day}),
        ("list_schedules", {"from_date": back, "to_date": ahead}),
        ("list_availability", {"from_date": day, "to_date": ahead}),
        ("list_shifts", {"from_date": back, "to_date": day}),
        ("get_timesheets", {"day": day}),
        ("list_clockins", {"from_date": back, "to_date": day, "user_id": me}),
        ("list_leave", {"from_date": back, "to_date": ahead}),
        ("list_leave_balances", {"user_ids": [me]}),
        ("fetch", {"id": f"user:{me}"}),
    ]


def shape(value: Any) -> str:  # noqa: ANN401 - any JSON
    """Describe an answer without showing its contents."""
    if value is None:
        return "empty (no content)"
    if isinstance(value, list):
        return f"list of {len(value)}"
    if isinstance(value, dict):
        keys = sorted(value)
        more = ", ..." if len(keys) > 6 else ""  # noqa: PLR2004
        return "object: " + ", ".join(keys[:6]) + more
    return type(value).__name__


async def run(client: Client, tool: str, args: dict[str, Any]) -> tuple[bool, Any]:
    """Call one tool; return (ok, decoded answer or error text)."""
    result = await client.call_tool(tool, args)
    text = getattr(result.content[0], "text", "") if result.content else ""
    if result.is_error:
        return False, text[:160]
    if result.structured_content is not None:
        return True, result.structured_content
    return True, json.loads(text)


async def verify() -> int:
    """Run every check and print a markdown table; return the number of failures."""
    logging.disable(logging.INFO)  # keep request URLs out of the output
    settings = load_settings()
    async with Client(build_server(lambda: TandaClient(settings))) as client:
        ok, me = await run(client, "who_am_i", {})
        if not ok:
            print(f"who_am_i failed, stopping: {me}")
            return 1
        rows: list[tuple[str, bool, str]] = [("who_am_i", ok, shape(me))]
        for tool, args in checks(date.today(), int(me["id"])):  # noqa: DTZ011 - the account's local day
            passed, answer = await run(client, tool, args)
            rows.append((tool, passed, shape(answer) if passed else str(answer)))
    print("| Tool | Result | Answer |\n| --- | --- | --- |")
    for tool, passed, detail in rows:
        print(f"| `{tool}` | {'pass' if passed else 'FAIL'} | {detail.replace('|', '/')} |")
    return sum(not passed for _, passed, _ in rows)


if __name__ == "__main__":
    sys.exit(1 if asyncio.run(verify()) else 0)

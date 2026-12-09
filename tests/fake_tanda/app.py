"""Starlette app that answers like Tanda for the endpoints this project uses."""

from typing import Any

from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import JSONResponse, Response
from starlette.routing import Route

from tests.fake_tanda import data, oauth
from tests.fake_tanda.oauth import TOKEN

COLLECTIONS: dict[str, Any] = {
    "users/me": data.ME,
    "users": data.USERS,
    "departments": data.DEPARTMENTS,
    "locations": data.LOCATIONS,
    "qualifications": data.QUALIFICATIONS,
    "schedules": data.SCHEDULES,
    "shifts": data.SHIFTS,
    "leave": data.LEAVE,
    "leave_balances": data.BALANCES,
    "availability/effective": data.AVAILABILITY,
    "clockins": data.CLOCKINS,
    "leave_types": data.LEAVE_TYPES,
}
# Parameters Tanda's OpenAPI spec marks as required; "a|b" means at least one of them.
REQUIRED = {
    "clockins": ("from", "to", "user_id|device_id"),
    "leave_balances": ("user_ids",),
    "availability/effective": ("from", "to"),
    "schedules": ("from", "to"),
}
BY_ID = {"users": data.USERS, "departments": data.DEPARTMENTS, "locations": data.LOCATIONS}


def _authorised(request: Request) -> bool:
    return request.headers.get("authorization") == f"bearer {TOKEN}"


def _filter(rows: Any, request: Request) -> Any:
    wanted = request.query_params.get("user_ids")
    if not wanted or not isinstance(rows, list):
        return rows
    keep = {int(v) for v in wanted.split(",")}
    return [r for r in rows if r.get("user_id", r.get("id")) in keep]


async def endpoint(request: Request) -> Response:
    """Serve a collection, a single record, a roster or a timesheet."""
    if not _authorised(request):
        return JSONResponse({"error": "Invalid access token"}, status_code=401)
    path = request.path_params["path"].strip("/")
    if _missing(path, request):
        return JSONResponse({"error": "Missing required parameters"}, status_code=400)
    if path.startswith("rosters/on/") and not path.startswith("rosters/on/2026-03-0"):
        return Response(status_code=204)
    found = _lookup(path)
    if found is None:
        return JSONResponse({"error": "Not found"}, status_code=404)
    return JSONResponse(_filter(found, request))


def _missing(path: str, request: Request) -> bool:
    given = set(request.query_params)
    return any(given.isdisjoint(rule.split("|")) for rule in REQUIRED.get(path, ()))


def _lookup(path: str) -> Any:
    if path in COLLECTIONS:
        return COLLECTIONS[path]
    if path.startswith("rosters/on/"):
        return data.ROSTER
    if path.startswith("timesheets/on/"):
        return data.TIMESHEETS
    kind, _, raw = path.partition("/")
    rows = BY_ID.get(kind, [])
    return next((r for r in rows if raw.isdigit() and r["id"] == int(raw)), None)


def create_app() -> Starlette:
    """Build the fake, mounted under /api/v2 like the real API."""
    return Starlette(
        routes=[Route("/api/oauth/token", oauth.token, methods=["POST"]), Route("/api/v2/{path:path}", endpoint)]
    )

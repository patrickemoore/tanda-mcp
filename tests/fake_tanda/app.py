"""Starlette app that answers like Tanda for the endpoints this project uses."""

from typing import Any

from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import JSONResponse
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
    "unavailability": data.UNAVAILABILITY,
    "clockins": data.CLOCKINS,
    "leave_types": data.LEAVE_TYPES,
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


async def endpoint(request: Request) -> JSONResponse:
    """Serve a collection, a single record, a roster or a timesheet."""
    if not _authorised(request):
        return JSONResponse({"error": "Invalid access token"}, status_code=401)
    path = request.path_params["path"].strip("/")
    found = _lookup(path)
    if found is None:
        return JSONResponse({"error": "Not found"}, status_code=404)
    return JSONResponse(_filter(found, request))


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

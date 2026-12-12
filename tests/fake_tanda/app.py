"""Starlette app that answers like Tanda for the endpoints this project uses."""

from typing import Any

from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import JSONResponse, Response
from starlette.routing import Route

from tests.fake_tanda import data, oauth
from tests.fake_tanda.oauth import TOKEN
from tests.fake_tanda.routes import BY_ID, COLLECTIONS, PREFIXES, REQUIRED


def _authorised(request: Request) -> bool:
    return request.headers.get("authorization") == f"bearer {TOKEN}"


def _filter(rows: Any, request: Request) -> Any:
    if not isinstance(rows, list):
        return rows
    query = request.query_params
    if wanted := query.get("user_ids"):
        keep = {int(v) for v in wanted.split(",")}
        rows = [r for r in rows if r.get("user_id", r.get("id")) in keep]
    if site := query.get("location_id"):
        teams = {d["id"] for d in data.DEPARTMENTS if d["location_id"] == int(site)}
        rows = [
            r
            for r in rows
            if r.get("location_id") == int(site) or teams & set(r.get("department_ids", []))
        ]
    if query.get("include_names") == "true":
        rows = [r | {"user_name": _name(r["user_id"])} if "user_id" in r else r for r in rows]
    return rows


def _name(user_id: int) -> str:
    return next(str(u["name"]) for u in data.USERS if u["id"] == user_id)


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
    if prefix := next((p for p in PREFIXES if path.startswith(p)), None):
        return PREFIXES[prefix]
    kind, _, raw = path.partition("/")
    rows = BY_ID.get(kind, [])
    return next((r for r in rows if raw.isdigit() and r["id"] == int(raw)), None)


def create_app() -> Starlette:
    """Build the fake, mounted under /api/v2 like the real API."""
    return Starlette(
        routes=[
            Route("/api/oauth/token", oauth.token, methods=["POST"]),
            Route("/api/v2/{path:path}", endpoint),
        ]
    )

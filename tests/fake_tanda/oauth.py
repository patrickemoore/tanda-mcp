"""Fake of Tanda's OAuth token endpoint."""

from starlette.requests import Request
from starlette.responses import JSONResponse

from tests.fake_tanda.data import ME

TOKEN = "fake-token-for-tests"
CODE, REFRESH = "fake-code", "fake-refresh"
CLIENT = ("fake-client", "fake-secret")


async def token(request: Request) -> JSONResponse:
    """Swap the fake code or refresh token for the fake access token."""
    form = await request.form()
    if (form.get("client_id"), form.get("client_secret")) != CLIENT:
        return JSONResponse({"error": "invalid_client"}, status_code=401)
    grant = form.get("grant_type")
    valid = (grant == "authorization_code" and form.get("code") == CODE) or (
        grant == "refresh_token" and form.get("refresh_token") == REFRESH
    )
    if not valid:
        return JSONResponse({"error": "invalid_grant"}, status_code=400)
    body = {
        "access_token": TOKEN,
        "token_type": "bearer",
        "expires_in": 7200,
        "refresh_token": REFRESH,
    }
    return JSONResponse(body | {"scope": "me", "created_at": 0, "user": ME["id"]})

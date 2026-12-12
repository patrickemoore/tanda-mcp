"""The route Tanda redirects back to after the user approves access."""

import time
from collections.abc import Awaitable, Callable

from mcp.server.auth.provider import construct_redirect_uri
from starlette.requests import Request
from starlette.responses import PlainTextResponse, RedirectResponse, Response

from tanda_mcp.remote import tokens
from tanda_mcp.remote.provider import TandaProvider
from tanda_mcp.tanda.errors import TandaError

Handler = Callable[[Request], Awaitable[Response]]
EXPIRED = "This sign-in link has expired or is invalid. Start again from your AI app."


def make_callback(provider: TandaProvider) -> Handler:
    """Build the handler bound to ``provider``."""

    async def callback(request: Request) -> Response:
        query = request.query_params
        pending = provider.sealer.open("state", query.get("state", ""))
        if pending is None:
            return PlainTextResponse(EXPIRED, status_code=400)
        back = str(pending["redirect_uri"])
        if "code" not in query:
            return _redirect(back, error="access_denied", state=pending["state"])
        try:
            grant = await provider.tanda.exchange(query["code"])
        except TandaError:
            return _redirect(back, error="server_error", state=pending["state"])
        code = _seal_code(provider, pending, tokens.grant_dict(grant))
        return _redirect(back, code=code, state=pending["state"])

    return callback


def _seal_code(
    provider: TandaProvider, pending: dict[str, object], grant: dict[str, object]
) -> str:
    keep = (
        "client_id",
        "code_challenge",
        "redirect_uri",
        "redirect_uri_provided_explicitly",
        "resource",
    )
    body = {k: pending[k] for k in keep} | {"scopes": pending.get("scopes") or [], "grant": grant}
    body["expires_at"] = time.time() + tokens.CODE_TTL
    return provider.sealer.seal("code", body, tokens.CODE_TTL)


def _redirect(base: str, **params: str | None) -> RedirectResponse:
    return RedirectResponse(construct_redirect_uri(base, **params), status_code=302)

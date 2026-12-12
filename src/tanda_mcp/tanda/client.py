"""HTTP access to Tanda. Only GET is exposed, so the server cannot change data."""

import copy
from collections.abc import Mapping
from typing import Any, Self

import httpx2

from tanda_mcp.config import Settings
from tanda_mcp.tanda.errors import TandaError, from_response

Params = Mapping[str, str | int | bool | None]
USER_AGENT = "tanda-mcp (+https://github.com/patrickemoore/tanda-mcp)"


class TandaClient:
    """Read-only Tanda API client bound to one token."""

    def __init__(
        self, settings: Settings, transport: httpx2.AsyncBaseTransport | None = None
    ) -> None:
        """Create the underlying HTTP client; ``transport`` is for tests."""
        self.base_url = settings.base_url
        self._token = settings.token
        self._http = httpx2.AsyncClient(
            base_url=settings.base_url + "/",
            headers={"User-Agent": USER_AGENT},
            timeout=30.0,
            transport=transport,
        )

    async def get(self, path: str, params: Params | None = None) -> Any:  # noqa: ANN401 - raw JSON
        """GET ``path`` (relative to the API base) and return decoded JSON."""
        clean = {k: _encode(v) for k, v in (params or {}).items() if v is not None}
        try:
            auth = {"Authorization": f"bearer {self._token}"}
            response = await self._http.get(path.lstrip("/"), params=clean, headers=auth)
        except httpx2.HTTPError as exc:
            raise TandaError(0, f"Could not reach Tanda: {type(exc).__name__}") from exc
        if response.is_error:
            raise from_response(response)
        return response.json() if response.content else None  # 204: e.g. no roster on that date

    def for_token(self, token: str) -> "TandaClient":
        """Return a view that shares connections but calls Tanda as another user."""
        view = copy.copy(self)
        view._token = token  # noqa: SLF001 - same class
        return view

    async def aclose(self) -> None:
        """Close pooled connections."""
        await self._http.aclose()

    async def __aenter__(self) -> Self:
        """Use as an async context manager."""
        return self

    async def __aexit__(self, *_: object) -> None:
        """Close on exit."""
        await self.aclose()


def _encode(value: str | int | bool) -> str:  # noqa: FBT001 - a value, not a flag
    """Encode query values the way Tanda expects (lowercase booleans)."""
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)

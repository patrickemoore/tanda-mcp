"""Errors raised by the Tanda client."""

import httpx2

HINTS = {
    400: "Tanda rejected the parameters",
    401: "the token is invalid or was revoked",
    402: "the Tanda account is locked for billing",
    403: "the token is missing a scope this call needs",
    404: "nothing exists at that path or id",
    429: "rate limited by Tanda (about 200 requests a minute); wait and retry",
}


class TandaError(Exception):
    """A failed call to the Tanda API, with a message safe to show a model."""

    def __init__(self, status: int, message: str) -> None:
        """Store the HTTP status alongside the readable message."""
        super().__init__(message)
        self.status = status


def from_response(response: httpx2.Response) -> TandaError:
    """Turn a non-2xx response into a readable error."""
    status = response.status_code
    hint = HINTS.get(status, "unexpected response from Tanda")
    detail = _detail(response)
    suffix = f": {detail}" if detail else ""
    return TandaError(status, f"Tanda returned {status} ({hint}){suffix}")


def _detail(response: httpx2.Response) -> str:
    """Pull Tanda's own error text out of the body, if there is any."""
    try:
        body = response.json()
    except ValueError:
        return response.text[:200]
    if isinstance(body, dict):
        return str(body.get("error") or body.get("message") or "")[:200]
    return ""

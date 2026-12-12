"""Error message building."""

import httpx2
import pytest

from tanda_mcp.tanda.errors import from_response


@pytest.mark.parametrize(
    ("response", "expected"),
    [
        (
            httpx2.Response(403, json={"message": "needs roster"}),
            "403 (the token is missing a scope this call needs): needs roster",
        ),
        (httpx2.Response(500, text="oops"), "500 (unexpected response from Tanda): oops"),
        (
            httpx2.Response(429, json=["x"]),
            "429 (rate limited by Tanda (about 200 requests a minute); wait and retry)",
        ),
        (httpx2.Response(404, json={}), "404 (nothing exists at that path or id)"),
        (httpx2.Response(402, text=""), "402 (the Tanda account is locked for billing)"),
    ],
)
def test_messages(response: httpx2.Response, expected: str) -> None:
    error = from_response(response)
    assert str(error) == f"Tanda returned {expected}"
    assert error.status == response.status_code

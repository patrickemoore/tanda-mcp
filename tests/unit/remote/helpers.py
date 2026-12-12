"""Drive the remote server's OAuth flow the way an MCP client would."""

import base64
import hashlib
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any
from urllib.parse import parse_qs, urlsplit

import httpx2
from starlette.testclient import TestClient

from tanda_mcp.remote.app import build_remote_server
from tanda_mcp.remote.settings import RemoteSettings
from tests.fake_tanda import create_app
from tests.fake_tanda.oauth import CLIENT, CODE

PUBLIC = "https://mcp.test"
SETTINGS = RemoteSettings(PUBLIC, *CLIENT, seal_key=b"k" * 32, tanda_url="https://tanda.test")
VERIFIER = "v" * 64
CHALLENGE = (
    base64.urlsafe_b64encode(hashlib.sha256(VERIFIER.encode()).digest()).rstrip(b"=").decode()
)
REDIRECT = "https://client.test/callback"


@contextmanager
def remote_client() -> Iterator[TestClient]:
    """A test client for the remote server, with Tanda faked in-process."""
    server = build_remote_server(SETTINGS, httpx2.ASGITransport(app=create_app()))
    app = server.streamable_http_app(stateless_http=True, json_response=True, host="0.0.0.0")  # noqa: S104
    with TestClient(app, base_url=PUBLIC, follow_redirects=False) as client:
        yield client


def register(client: TestClient) -> str:
    """Dynamic client registration; returns the client id."""
    body = {
        "redirect_uris": [REDIRECT],
        "token_endpoint_auth_method": "none",
        "client_name": "test",
    }
    response = client.post("/register", json=body)
    assert response.status_code == 201, response.text
    return str(response.json()["client_id"])


def authorize(client: TestClient, client_id: str) -> str:
    """Start sign-in; returns the URL the user is sent to at Tanda."""
    query = {
        "response_type": "code",
        "client_id": client_id,
        "redirect_uri": REDIRECT,
        "state": "s1",
    }
    query |= {"code_challenge": CHALLENGE, "code_challenge_method": "S256"}
    response = client.get("/authorize", params=query)
    assert response.status_code == 302, response.text
    return str(response.headers["location"])


def query_of(url: str) -> dict[str, str]:
    """Flatten a URL's query string."""
    return {k: v[0] for k, v in parse_qs(urlsplit(url).query).items()}


def sign_in(client: TestClient) -> tuple[str, dict[str, Any]]:
    """Run the whole flow; returns the client id and the token response."""
    client_id = register(client)
    state = query_of(authorize(client, client_id))["state"]
    back = client.get("/oauth/tanda/callback", params={"code": CODE, "state": state})
    code = query_of(back.headers["location"])["code"]
    form = {"grant_type": "authorization_code", "code": code, "redirect_uri": REDIRECT}
    form |= {"client_id": client_id, "code_verifier": VERIFIER}
    response = client.post("/token", data=form)
    assert response.status_code == 200, response.text
    return client_id, response.json()


def call_tool(client: TestClient, token: str, name: str) -> httpx2.Response:
    """Call one tool over streamable HTTP with a bearer token."""
    body = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {"name": name, "arguments": {}},
    }
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/json, text/event-stream"}
    return client.post("/mcp", json=body, headers=headers | {"MCP-Protocol-Version": "2025-06-18"})

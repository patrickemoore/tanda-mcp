"""The full OAuth flow: register, sign in at (fake) Tanda, get tokens, call tools."""

from tests.unit.remote.helpers import (
    REDIRECT,
    authorize,
    call_tool,
    query_of,
    register,
    remote_client,
    sign_in,
)


def test_tools_run_as_the_signed_in_user() -> None:
    with remote_client() as client:
        _, tokens = sign_in(client)
        response = call_tool(client, tokens["access_token"], "who_am_i")
    assert response.status_code == 200, response.text
    assert "Example Cafe" in response.text


def test_mcp_endpoint_requires_a_token() -> None:
    with remote_client() as client:
        assert call_tool(client, "not-a-token", "who_am_i").status_code == 401


def test_authorize_sends_user_to_tanda() -> None:
    with remote_client() as client:
        url = authorize(client, register(client))
    assert url.startswith("https://tanda.test/api/oauth/authorize?")
    assert query_of(url)["redirect_uri"] == "https://mcp.test/oauth/tanda/callback"


def test_denied_sign_in_goes_back_with_error() -> None:
    with remote_client() as client:
        state = query_of(authorize(client, register(client)))["state"]
        back = client.get(
            "/oauth/tanda/callback", params={"error": "access_denied", "state": state}
        )
    assert back.headers["location"].startswith(REDIRECT)
    assert query_of(back.headers["location"]) == {"error": "access_denied", "state": "s1"}


def test_bad_tanda_code_goes_back_with_error() -> None:
    with remote_client() as client:
        state = query_of(authorize(client, register(client)))["state"]
        back = client.get("/oauth/tanda/callback", params={"code": "wrong", "state": state})
    assert query_of(back.headers["location"])["error"] == "server_error"


def test_forged_state_is_refused() -> None:
    with remote_client() as client:
        assert (
            client.get("/oauth/tanda/callback", params={"code": "x", "state": "forged"}).status_code
            == 400
        )


def test_refresh_rotates_tokens() -> None:
    with remote_client() as client:
        client_id, tokens = sign_in(client)
        form = {
            "grant_type": "refresh_token",
            "refresh_token": tokens["refresh_token"],
            "client_id": client_id,
        }
        response = client.post("/token", data=form)
        assert response.status_code == 200, response.text
        assert call_tool(client, response.json()["access_token"], "who_am_i").status_code == 200

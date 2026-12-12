"""Remote settings loading."""

import base64

import pytest

from tanda_mcp.config import ConfigError
from tanda_mcp.remote.settings import load_remote_settings

KEY = base64.b64encode(b"k" * 32).decode()
ENV = {
    "PUBLIC_URL": "https://mcp.example.com/",
    "TANDA_CLIENT_ID": "id",
    "TANDA_CLIENT_SECRET": "sekrit",
    "SEAL_KEY": KEY,
}


def test_loads_and_derives_callback() -> None:
    settings = load_remote_settings(ENV)
    assert settings.callback_url == "https://mcp.example.com/oauth/tanda/callback"
    assert settings.tanda_url == "https://my.tanda.co"
    assert "sekrit" not in repr(settings)


def test_optional_overrides() -> None:
    settings = load_remote_settings(
        ENV | {"TANDA_URL": "https://eu.tanda.co", "TANDA_SCOPES": "me"}
    )
    assert (settings.tanda_url, settings.scopes) == ("https://eu.tanda.co", "me")


def test_names_missing_values() -> None:
    with pytest.raises(ConfigError, match="TANDA_CLIENT_SECRET, SEAL_KEY"):
        load_remote_settings({"PUBLIC_URL": "https://x", "TANDA_CLIENT_ID": "id"})


@pytest.mark.parametrize("key", ["not base64!", base64.b64encode(b"short").decode()])
def test_rejects_bad_keys(key: str) -> None:
    with pytest.raises(ConfigError, match="SEAL_KEY"):
        load_remote_settings(ENV | {"SEAL_KEY": key})


def test_reads_process_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    for name, value in ENV.items():
        monkeypatch.setenv(name, value)
    assert load_remote_settings().client_id == "id"


def test_refuses_financial_scope() -> None:
    with pytest.raises(ConfigError, match="financial"):
        load_remote_settings(ENV | {"TANDA_SCOPES": "me user financial"})

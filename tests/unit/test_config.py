"""Settings loading."""

import pytest

from tanda_mcp.config import DEFAULT_BASE_URL, ConfigError, Settings, load_settings


def test_defaults_to_global_tanda() -> None:
    assert load_settings({"TANDA_TOKEN": " abc "}) == Settings("abc", DEFAULT_BASE_URL)


def test_custom_base_url_is_trimmed() -> None:
    settings = load_settings({"TANDA_TOKEN": "t", "TANDA_BASE_URL": "https://eu.tanda.co/api/v2/"})
    assert settings.base_url == "https://eu.tanda.co/api/v2"


def test_localhost_may_use_http() -> None:
    settings = load_settings({"TANDA_TOKEN": "t", "TANDA_BASE_URL": "http://127.0.0.1:9/api/v2"})
    assert settings.base_url.startswith("http://")


@pytest.mark.parametrize("env", [{}, {"TANDA_TOKEN": "  "}])
def test_missing_token(env: dict[str, str]) -> None:
    with pytest.raises(ConfigError, match="TANDA_TOKEN"):
        load_settings(env)


def test_rejects_plain_http() -> None:
    with pytest.raises(ConfigError, match="https"):
        load_settings({"TANDA_TOKEN": "t", "TANDA_BASE_URL": "http://my.tanda.co/api/v2"})


def test_repr_hides_token() -> None:
    assert "secret" not in repr(Settings("secret"))


def test_reads_process_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TANDA_TOKEN", "from-env")
    assert load_settings().token == "from-env"

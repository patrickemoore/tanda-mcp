"""Command line behaviour (the server run itself is covered by e2e)."""

from unittest.mock import MagicMock

import pytest

from tanda_mcp import cli


def test_defaults_to_stdio_on_localhost(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("PORT", raising=False)
    args = cli.parse_args([])
    assert (args.http, args.host, args.port) == (False, "127.0.0.1", 8000)


def test_port_defaults_to_the_port_variable(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PORT", "8080")
    assert cli.parse_args(["--http"]).port == 8080


def test_exits_when_user_fields_name_hr_data(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TANDA_TOKEN", "t")
    monkeypatch.setenv("TANDA_USER_FIELDS", "passcode")
    with pytest.raises(SystemExit, match="TANDA_USER_FIELDS may not include passcode"):
        cli.main([])


def test_exits_with_message_without_token(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("TANDA_TOKEN", raising=False)
    with pytest.raises(SystemExit, match="TANDA_TOKEN is not set"):
        cli.main([])


@pytest.mark.parametrize(
    ("argv", "expected"), [([], ()), (["--http", "--port", "9"], ("streamable-http",))]
)
def test_runs_chosen_transport(
    monkeypatch: pytest.MonkeyPatch, argv: list[str], expected: tuple[str]
) -> None:
    monkeypatch.setenv("TANDA_TOKEN", "t")
    server = MagicMock()
    monkeypatch.setattr(cli, "build_server", lambda factory: (factory(), server)[1])
    cli.main(argv)
    assert server.run.call_args.args == expected


def test_warns_when_exposed(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("TANDA_TOKEN", "t")
    monkeypatch.setattr(cli, "build_server", lambda _factory: MagicMock())
    cli.main(["--http", "--host", "0.0.0.0"])  # noqa: S104
    assert "no authentication" in capsys.readouterr().err


def test_remote_mode_runs_stateless_http(monkeypatch: pytest.MonkeyPatch) -> None:
    server = MagicMock()
    monkeypatch.setattr(cli, "load_remote_settings", lambda: "settings")
    monkeypatch.setattr(
        cli, "build_remote_server", lambda settings: server if settings == "settings" else None
    )
    cli.main(["--remote", "--host", "0.0.0.0"])  # noqa: S104
    assert server.run.call_args.kwargs["stateless_http"] is True

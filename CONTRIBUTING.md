# Contributing

Bug reports and small fixes are welcome. For anything bigger, such as a new tool or a change to
what data the server returns, please open an issue first so we can agree on the approach.

## Set up

You need [uv](https://docs.astral.sh/uv/). Then, the same commands CI runs:

```sh
uv sync --locked
uv run pytest -m "not e2e" --cov   # unit tests, 90% branch coverage floor
uv run pytest -m e2e               # the installed command against the fake Tanda API
```

No Tanda account is needed: tests run against a fake Tanda API in `tests/fake_tanda/`.

## Checks a change must pass

```sh
uv run ruff check .
uv run ruff format --check .
uv run mypy
uv run python scripts/check_size.py   # at most 100 lines per file, 20 per function
uv run vulture
uv run deptry .
uv run actionlint
uv run shellcheck scripts/*.sh && uv run shfmt -i 2 -ci -d scripts/
```

CI also validates the OpenTofu in `infra/`, builds the container and the Claude Desktop extension,
and runs the tests on Linux, macOS and Windows with Python 3.12 and 3.14.

## Ground rules

- The server stays read-only, and staff HR data stays filtered ([docs/security.md](docs/security.md)).
- Test fixtures are invented; never commit real Tanda data or tokens.
- Add a line to `CHANGELOG.md` under "Unreleased" for anything users would notice.

Why things are built the way they are: [docs/decisions.md](docs/decisions.md).

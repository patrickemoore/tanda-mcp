"""End to end: the installed ``tanda-mcp`` command over stdio, talking HTTP to the fake Tanda."""

import os
import socket
import subprocess
import sys
import time
from collections.abc import Iterator
from pathlib import Path

import pytest
from mcp import Client, StdioServerParameters

from tests.conftest import call
from tests.fake_tanda import TOKEN

pytestmark = pytest.mark.e2e
ROOT = Path(__file__).resolve().parents[2]


def _free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


@pytest.fixture(scope="module")
def fake_url() -> Iterator[str]:
    """Run the fake Tanda as a real HTTP server in a child process."""
    port = _free_port()
    proc = subprocess.Popen([sys.executable, "-m", "tests.fake_tanda", str(port)], cwd=ROOT)  # noqa: S603
    deadline = time.monotonic() + 15
    while time.monotonic() < deadline:
        with socket.socket() as sock:
            if sock.connect_ex(("127.0.0.1", port)) == 0:
                break
        time.sleep(0.1)
    yield f"http://127.0.0.1:{port}/api/v2"
    proc.terminate()
    proc.wait(timeout=10)


@pytest.mark.anyio
async def test_stdio_server_answers_real_tool_calls(fake_url: str) -> None:
    env = {"TANDA_TOKEN": TOKEN, "TANDA_BASE_URL": fake_url}
    params = StdioServerParameters(command=sys.executable, args=["-m", "tanda_mcp"], env=env)
    async with Client(params) as client:
        assert len((await client.list_tools()).tools) == 25
        assert (await call(client, "who_am_i"))["name"] == "Alex Sample"
        rows = await call(
            client, "list_schedules", {"from_date": "2026-03-02", "to_date": "2026-03-08"}
        )
        assert len(rows) == 2


@pytest.mark.anyio
async def test_stdio_server_reports_bad_token(fake_url: str) -> None:
    env = {"TANDA_TOKEN": "wrong", "TANDA_BASE_URL": fake_url}
    params = StdioServerParameters(command=sys.executable, args=["-m", "tanda_mcp"], env=env)
    async with Client(params) as client:
        assert "401" in await call(client, "who_am_i")


def test_verify_live_script_passes_against_fake(fake_url: str) -> None:
    env = {**os.environ, "TANDA_TOKEN": TOKEN, "TANDA_BASE_URL": fake_url}
    script = ROOT / "scripts" / "verify_live.py"
    done = subprocess.run(  # noqa: S603
        [sys.executable, str(script)], env=env, capture_output=True, text=True, check=False
    )
    assert done.returncode == 0, done.stdout + done.stderr
    assert done.stdout.count("| pass |") == 25

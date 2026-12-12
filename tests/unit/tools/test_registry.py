"""The README's tool table lists exactly the registered tools, all read-only."""

import re
from pathlib import Path

from tanda_mcp.tools.registry import READ_ONLY, TOOLS

README = Path(__file__).resolve().parents[3] / "README.md"
ROW = re.compile(r"^\| `(\w+)` \| .+ \| (\w+) \|$", re.MULTILINE)


def test_readme_table_matches_registered_tools() -> None:
    rows = ROW.findall(README.read_text(encoding="utf-8"))
    assert [name for name, _ in rows] == [fn.__name__ for fn in TOOLS]
    assert {read_only for _, read_only in rows} == {"yes"}


def test_every_tool_is_annotated_read_only() -> None:
    assert READ_ONLY.read_only_hint is True
    assert READ_ONLY.destructive_hint is False

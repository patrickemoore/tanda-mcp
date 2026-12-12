"""Draw docs/architecture.svg by hand: fixed grid, inlined icons, white card.

Run with ``uv run python docs/architecture.py``.
"""

import base64
from pathlib import Path

HERE = Path(__file__).parent
ICON, W, H = 64, 760, 280
ROW, SUB = 84, 222  # icon centre lines for the main row and the support row
COLS = (150, 400, 650)  # icon centre x for client, server, Tanda
INK, MUTED, LINE = "#1f2937", "#6b7280", "#9ca3af"
CLOUD = "M18 50a14 14 0 0 1 2-27.8A20 20 0 0 1 58 18a16 16 0 0 1 -2 32z"  # 64x64 generic cloud
KEY = (
    "M6 32a12 12 0 1 0 24 0a12 12 0 1 0-24 0zM14 32a4 4 0 1 0 8 0a4 4 0 1 0-8 0z"
    "M30 29h28v13h-5v-7h-4v5h-5v-5h-14z"
)


def png(name: str, cx: int, cy: int) -> str:
    """Inline a PNG icon centred on (cx, cy)."""
    data = base64.b64encode((HERE / "icons" / f"{name}.png").read_bytes()).decode()
    x, y = cx - ICON // 2, cy - ICON // 2
    size = f'width="{ICON}" height="{ICON}"'
    return f'<image x="{x}" y="{y}" {size} href="data:image/png;base64,{data}"/>'


def path(d: str, cx: int, cy: int, *, fill: str) -> str:
    """Place a 64x64 vector icon centred on (cx, cy)."""
    x, y = cx - ICON // 2, cy - ICON // 2
    style = (
        f'fill="{fill}" stroke="{INK}" stroke-width="3" stroke-linejoin="round" fill-rule="evenodd"'
    )
    return f'<path transform="translate({x} {y})" d="{d}" {style}/>'


def label(text: str, cx: int, cy: int, *, size: int = 15, colour: str = INK) -> str:
    """Centred text."""
    style = f'font-size="{size}" fill="{colour}" text-anchor="middle"'
    return f'<text x="{cx}" y="{cy}" {style}>{text}</text>'


def arrow(x1: int, x2: int, caption: str) -> str:
    """Horizontal arrow between two icons on the main row, captioned above."""
    stroke = f'stroke="{LINE}" stroke-width="2" marker-end="url(#a)"'
    line = f'<line x1="{x1}" y1="{ROW}" x2="{x2}" y2="{ROW}" {stroke}/>'
    return line + label(caption, (x1 + x2) // 2, ROW - 12, size=13, colour=MUTED)


def nodes() -> list[str]:
    """Icons and their labels."""
    client, server, tanda = COLS
    gap = ICON // 2 + 22
    return [
        png("client", client, ROW),
        label("MCP client", client, ROW + gap),
        label("Claude Desktop, Claude Code, …", client, ROW + gap + 18, size=12, colour=MUTED),
        png("python", server, ROW),
        label("tanda-mcp", server, ROW + gap),
        label("your computer", server, ROW + gap + 18, size=12, colour=MUTED),
        path(CLOUD, tanda, ROW, fill="#e0f2fe"),
        label("Tanda API v2", tanda, ROW + gap),
        label("my.tanda.co", tanda, ROW + gap + 18, size=12, colour=MUTED),
        path(KEY, server + 14, SUB, fill="#fef3c7"),
        label("TANDA_TOKEN", server + ICON // 2 + 80, SUB + 5, size=13),
    ]


def connectors() -> list[str]:
    """Arrows on the main row and the tree line down to the token."""
    client, server, tanda = COLS
    pad = ICON // 2 + 14
    top = ROW + ICON // 2 + 52
    tree = f"M{server} {top} V{SUB - 10}"
    return [
        arrow(client + pad, server - pad, "stdio or HTTP"),
        arrow(server + pad, tanda - pad, "HTTPS GET only"),
        f'<path d="{tree}" fill="none" stroke="{LINE}" stroke-width="2"/>',
    ]


def svg() -> str:
    """Return the whole drawing on a white rounded card."""
    head = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
        'font-family="Inter, Segoe UI, Helvetica, Arial, sans-serif">'
        '<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" '
        'markerWidth="8" markerHeight="8" '
        f'orient="auto"><path d="M0 0L10 5L0 10z" fill="{LINE}"/></marker></defs>'
        f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="16" fill="#fff" stroke="#e5e7eb"/>'
    )
    return head + "".join(connectors() + nodes()) + "</svg>\n"


if __name__ == "__main__":
    (HERE / "architecture.svg").write_text(svg(), encoding="utf-8")

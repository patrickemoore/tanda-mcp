"""``search`` and ``fetch``, the pair ChatGPT connectors and deep research expect."""

import json
from typing import Annotated, Any

from mcp.server.mcpserver.exceptions import ToolError
from pydantic import Field

from tanda_mcp.privacy import scrub, user_view
from tanda_mcp.tools.common import Ctx, fetch_json, tanda

KINDS = {"user": "users", "department": "departments", "location": "locations"}


async def search(ctx: Ctx, query: Annotated[str, Field(min_length=1)]) -> dict[str, Any]:
    """Find staff, departments and locations whose name contains ``query``.

    Returns ids such as ``user:123`` that ``fetch`` accepts.
    """
    base, needle = tanda(ctx).base_url, query.casefold()
    results: list[dict[str, str]] = []
    for kind, path in KINDS.items():
        for item in await fetch_json(ctx, path):
            name = str(item.get("name") or "")
            if needle in name.casefold():
                url = f"{base}/{path}/{item['id']}"
                results.append({"id": f"{kind}:{item['id']}", "title": name, "url": url})
    return {"results": results}


async def fetch(
    ctx: Ctx,
    id: Annotated[str, Field(description="An id from search")],  # noqa: A002
) -> dict[str, Any]:
    """Return the full record for an id returned by ``search``."""
    kind, _, raw = id.partition(":")
    if kind not in KINDS or not raw.isdigit():
        msg = f"Unknown id {id!r}; expected user:N, department:N or location:N"
        raise ToolError(msg)
    record = await fetch_json(ctx, f"{KINDS[kind]}/{raw}")
    record = user_view(record) if kind == "user" else scrub(record)
    url = f"{tanda(ctx).base_url}/{KINDS[kind]}/{raw}"
    title = str(record.get("name") or id)
    return {
        "id": id,
        "title": title,
        "text": json.dumps(record),
        "url": url,
        "metadata": {"kind": kind},
    }

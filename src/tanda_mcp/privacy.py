"""Keep staff HR data out of tool results.

Tanda's ``user`` scope alone returns passcodes, dates of birth, addresses and emergency contacts,
so scopes can't do this on their own. Every user record passes an allowlist, and every response
loses the sensitive keys below wherever they appear. Operators may widen the allowlist with
``TANDA_USER_FIELDS``; no tool argument can.
"""

import os
from collections.abc import Mapping
from typing import Any

from tanda_mcp.config import ConfigError
from tanda_mcp.fields import (
    QUALIFICATION_FIELDS,
    SENSITIVE,
    SENSITIVE_PREFIXES,
    USER_FIELDS,
    WAGE_FIELDS,
)

FORBIDDEN_SCOPES = frozenset({"financial", "personal"})


def is_sensitive(key: str) -> bool:
    """Whether ``key`` names HR data that never leaves the server."""
    return key in SENSITIVE or key.startswith(SENSITIVE_PREFIXES)


def scrub(data: Any) -> Any:  # noqa: ANN401 - any JSON
    """Drop sensitive keys at every depth."""
    if isinstance(data, Mapping):
        return {k: scrub(v) for k, v in data.items() if not is_sensitive(str(k))}
    if isinstance(data, list):
        return [scrub(v) for v in data]
    return data


def user_fields(env: Mapping[str, str] | None = None) -> frozenset[str]:
    """Return the allowlist plus any operator-chosen ``TANDA_USER_FIELDS`` (comma separated)."""
    raw = (os.environ if env is None else env).get("TANDA_USER_FIELDS", "")
    extra = {f.strip() for f in raw.split(",") if f.strip()}
    if refused := sorted(f for f in extra if is_sensitive(f)):
        msg = f"TANDA_USER_FIELDS may not include {', '.join(refused)}"
        raise ConfigError(msg)
    return USER_FIELDS | extra


def user_view(record: Any, *, wages: bool = False) -> Any:  # noqa: ANN401 - any JSON
    """Keep allowed fields of a user record (or list).

    Only ``employment_basis`` is lifted out of ``tax_declaration``.
    """
    if not isinstance(record, Mapping):
        return [user_view(r, wages=wages) for r in record] if isinstance(record, list) else record
    allowed = user_fields() | (WAGE_FIELDS if wages else frozenset())
    view = {k: v for k, v in record.items() if k in allowed}
    tax = record.get("tax_declaration")
    if isinstance(tax, Mapping) and isinstance(tax.get("employment_basis"), str):
        view.setdefault("employment_basis", tax["employment_basis"])
    return view


def qualification_view(rows: Any) -> list[dict[str, Any]]:  # noqa: ANN401 - any JSON
    """Keep what a qualification is and when it expires; drop licence numbers and scans."""
    items = rows if isinstance(rows, list) else []
    return [
        {k: v for k, v in r.items() if k in QUALIFICATION_FIELDS}
        for r in items
        if isinstance(r, Mapping)
    ]


def check_scopes(scopes: str) -> None:
    """Refuse scope sets that would let Tanda send bank, tax or personal details."""
    if bad := sorted(FORBIDDEN_SCOPES & set(scopes.split())):
        names = ", ".join(bad)
        msg = f"TANDA_SCOPES may not include {names}: these return bank, tax and personal details"
        raise ConfigError(msg)

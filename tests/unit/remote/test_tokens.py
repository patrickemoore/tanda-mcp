"""Token minting."""

from tanda_mcp.remote import tokens
from tanda_mcp.remote.sealing import Sealer

SEALER = Sealer(b"k" * 32)


def test_non_expiring_tanda_token_gets_an_hour() -> None:
    issued = tokens.issue(
        SEALER, "c", ["tanda"], {"access": "t", "refresh": None, "expires_at": None}, None
    )
    assert issued.expires_in == tokens.ACCESS_TTL
    access = tokens.read_access(SEALER, issued.access_token)
    assert access is not None
    assert (access.tanda_token, access.client_id, issued.scope) == ("t", "c", "tanda")


def test_unreadable_tokens() -> None:
    assert tokens.read_access(SEALER, "x") is None
    assert tokens.read_refresh(SEALER, "x") is None
    assert tokens.read_code(SEALER, "x") is None

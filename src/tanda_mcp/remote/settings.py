"""Settings for remote mode, from the environment."""

import base64
import binascii
import os
from dataclasses import dataclass

from tanda_mcp.config import ConfigError
from tanda_mcp.privacy import check_scopes

DEFAULT_SCOPES = "me user department roster timesheet leave unavailability qualifications device"
REQUIRED = ("PUBLIC_URL", "TANDA_CLIENT_ID", "TANDA_CLIENT_SECRET", "SEAL_KEY")


@dataclass(frozen=True, slots=True)
class RemoteSettings:
    """Where this server lives and how it signs users in to Tanda."""

    public_url: str
    client_id: str
    client_secret: str
    seal_key: bytes
    tanda_url: str = "https://my.tanda.co"
    scopes: str = DEFAULT_SCOPES

    def __repr__(self) -> str:
        """Never print secrets."""
        return f"RemoteSettings(public_url={self.public_url!r}, tanda_url={self.tanda_url!r})"

    @property
    def callback_url(self) -> str:
        """Redirect URI to register on the Tanda OAuth application."""
        return f"{self.public_url}/oauth/tanda/callback"


def load_remote_settings(env: dict[str, str] | None = None) -> RemoteSettings:
    """Read remote settings; ``SEAL_KEY`` is 32 random bytes, base64 encoded."""
    values = dict(os.environ) if env is None else env
    missing = [name for name in REQUIRED if not values.get(name)]
    if missing:
        msg = f"remote mode needs {', '.join(missing)}"
        raise ConfigError(msg)
    extra = {
        k: values[v]
        for k, v in (("tanda_url", "TANDA_URL"), ("scopes", "TANDA_SCOPES"))
        if values.get(v)
    }
    check_scopes(extra.get("scopes", DEFAULT_SCOPES))
    return RemoteSettings(
        public_url=values["PUBLIC_URL"].rstrip("/"),
        client_id=values["TANDA_CLIENT_ID"],
        client_secret=values["TANDA_CLIENT_SECRET"],
        seal_key=_key(values["SEAL_KEY"]),
        **extra,
    )


def _key(encoded: str) -> bytes:
    msg = "SEAL_KEY must be 32 random bytes, base64 encoded"
    try:
        key = base64.b64decode(encoded, validate=True)
    except binascii.Error as exc:
        raise ConfigError(msg) from exc
    if len(key) != 32:  # noqa: PLR2004 - AES-256
        raise ConfigError(msg)
    return key

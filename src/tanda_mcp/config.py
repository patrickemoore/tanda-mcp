"""Settings read from the environment."""

import os
from dataclasses import dataclass
from urllib.parse import urlsplit

DEFAULT_BASE_URL = "https://my.tanda.co/api/v2"


class ConfigError(Exception):
    """Raised when required settings are missing or invalid."""


@dataclass(frozen=True, slots=True)
class Settings:
    """Connection settings for one Tanda account."""

    token: str
    base_url: str = DEFAULT_BASE_URL

    def __repr__(self) -> str:
        """Hide the token so it never lands in logs."""
        return f"Settings(token='***', base_url={self.base_url!r})"


def load_settings(env: dict[str, str] | None = None) -> Settings:
    """Build settings from ``TANDA_TOKEN`` and ``TANDA_BASE_URL``."""
    values = dict(os.environ) if env is None else env
    token = values.get("TANDA_TOKEN", "").strip()
    if not token:
        msg = "TANDA_TOKEN is not set. Create one at https://my.tanda.co/api/oauth/access_tokens"
        raise ConfigError(msg)
    base_url = values.get("TANDA_BASE_URL", DEFAULT_BASE_URL).strip().rstrip("/")
    parts = urlsplit(base_url)
    local = parts.hostname in {"localhost", "127.0.0.1"}
    if parts.scheme != "https" and not local:
        msg = "TANDA_BASE_URL must use https"
        raise ConfigError(msg)
    return Settings(token=token, base_url=base_url)

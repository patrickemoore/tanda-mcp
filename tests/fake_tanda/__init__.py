"""An in-memory stand-in for the Tanda API v2, built from invented data."""

from tests.fake_tanda.app import create_app
from tests.fake_tanda.oauth import TOKEN

__all__ = ["TOKEN", "create_app"]

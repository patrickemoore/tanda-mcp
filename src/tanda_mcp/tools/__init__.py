"""MCP tools. Every tool is read-only; staff HR details are filtered out (see tanda_mcp.privacy)."""

from tanda_mcp.tools.registry import register_all

__all__ = ["register_all"]

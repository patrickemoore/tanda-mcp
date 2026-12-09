"""MCP tools. Every tool is read-only and returns Tanda's JSON unchanged."""

from tanda_mcp.tools.registry import register_all

__all__ = ["register_all"]

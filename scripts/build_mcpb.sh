#!/usr/bin/env bash
# Assemble the Claude Desktop extension (dist/tanda-mcp.mcpb) from the repo.
set -euo pipefail
version=$(uv version --short)
test "$(jq -r .version packaging/mcpb/manifest.json)" = "$version" || {
  echo "packaging/mcpb/manifest.json version does not match pyproject ($version)" >&2; exit 1; }
stage=$(mktemp -d)
cp packaging/mcpb/manifest.json pyproject.toml uv.lock README.md LICENSE "$stage/"
mkdir -p "$stage/src" && cp -r src/tanda_mcp "$stage/src/"
find "$stage" -name __pycache__ -prune -exec rm -rf {} +
mkdir -p dist
(cd "$stage" && zip -qr - .) > dist/tanda-mcp.mcpb
echo "built dist/tanda-mcp.mcpb ($(wc -c < dist/tanda-mcp.mcpb) bytes)"

#!/usr/bin/env bash
# Start the image in HTTP mode, wait for /health, then check it answers an MCP initialize request.
set -euo pipefail
image="$1"
docker run -d --name smoke -p 8080:8080 -e TANDA_TOKEN=smoke "$image" --http --host 0.0.0.0 >/dev/null
trap 'docker logs smoke; docker rm -f smoke >/dev/null' EXIT
tries=0
until curl --fail --silent --show-error http://127.0.0.1:8080/health >/dev/null 2>&1; do
  tries=$((tries + 1))
  if ((tries > 30)); then
    echo "container did not answer /health" >&2
    exit 1
  fi
  sleep 1
done
body='{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"smoke","version":"0"}}}'
curl --fail --silent --show-error -X POST http://127.0.0.1:8080/mcp -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' -d "$body" | grep -q '"tanda-mcp"'
docker image inspect "$image" --format 'image size: {{.Size}} bytes'
echo "container OK"

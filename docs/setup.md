# Setup options and how long they take

## Claude Desktop extension (recommended)

Download `tanda-mcp.mcpb` from the [latest release](https://github.com/patrickemoore/tanda-mcp/releases/latest),
open it, click **Install**, paste your Tanda token. Claude Desktop runs it with its built-in `uv`, so
there is nothing else to install. The token is stored by Claude Desktop as a sensitive setting.

## Any MCP client with a JSON config

```json
{
  "mcpServers": {
    "tanda": {
      "command": "uvx",
      "args": ["tanda-mcp"],
      "env": { "TANDA_TOKEN": "paste-token-here" }
    }
  }
}
```

Set `TANDA_BASE_URL` too if your account is not on `my.tanda.co`. Claude Desktop's config file is
in Settings → Developer → Edit Config; restart Claude Desktop after saving.

## Unreleased code from `main`

```sh
uvx --from https://github.com/patrickemoore/tanda-mcp/archive/refs/heads/main.zip tanda-mcp
```

`uvx --from git+https://...` doesn't work: the repository uses Git's SHA-256 object format, which
uv's Git fetch can't read yet.

## Steps compared

Counted from "I have a Tanda admin login" to "Claude answers a Tanda question". Times are estimates
for a first-time user, not stopwatch measurements; they will be replaced with timed runs.

| Path | Steps | Installs | Estimated time |
| --- | --- | --- | --- |
| Hand-edited JSON config (0.1.0 draft) | 6: install uv, make token, open config, edit JSON, save, restart | uv | 5 min |
| Desktop extension | 4: make token, download, install, paste token | none | 2 min |
| Claude Code one-liner | 3: make token, run `claude mcp add`, ask | uv (often already present) | 2 min |
| Remote connector (after an admin deploys it) | 2: add URL in Claude or ChatGPT, sign in to Tanda | none | 1 min |

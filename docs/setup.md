# Setup options and how long they take

## Before 0.1.0 is released

Nothing is on PyPI yet and there is no release to download. Wherever these docs say
`uvx tanda-mcp`, use this instead:

```sh
uvx --from https://github.com/patrickemoore/tanda-mcp/archive/refs/heads/main.zip tanda-mcp
```

`uvx --from git+https://github.com/...` does not work: the repository uses Git's SHA-256 object
format, which uv's Git fetch can't read yet. The zip archive avoids Git entirely.

## Claude Desktop extension (after release)

Download `tanda-mcp.mcpb` from the [latest release](https://github.com/patrickemoore/tanda-mcp/releases/latest),
open it, click **Install**, paste your Tanda token. Claude Desktop runs it with its built-in `uv`, so
there is nothing else to install. The token is stored by Claude Desktop as a sensitive setting.

## Any MCP client with a JSON config

```json
{
  "mcpServers": {
    "tanda": {
      "command": "uvx",
      "args": [
        "--from",
        "https://github.com/patrickemoore/tanda-mcp/archive/refs/heads/main.zip",
        "tanda-mcp"
      ],
      "env": { "TANDA_TOKEN": "paste-token-here" }
    }
  }
}
```

After release, `args` becomes `["tanda-mcp"]`. Set `TANDA_BASE_URL` too if your account is not
on `my.tanda.co`. Claude Desktop's config file is in Settings → Developer → Edit Config; restart
Claude Desktop after saving.

## Steps compared

Counted from "I have a Tanda admin login" to "Claude answers a Tanda question". Times are estimates
for a first-time user, not stopwatch measurements; they will be replaced with timed runs.

| Path | Steps | Installs | Estimated time |
| --- | --- | --- | --- |
| Hand-edited JSON config (0.1.0 draft) | 6: install uv, make token, open config, edit JSON, save, restart | uv | 5 min |
| Desktop extension | 4: make token, download, install, paste token | none | 2 min |
| Claude Code one-liner | 3: make token, run `claude mcp add`, ask | uv (often already present) | 2 min |
| Remote connector (after an admin deploys it) | 2: add URL in Claude or ChatGPT, sign in to Tanda | none | 1 min |

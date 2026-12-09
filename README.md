# tanda-mcp

<!-- mcp-name: io.github.patrickemoore/tanda-mcp -->

An [MCP](https://modelcontextprotocol.io) server that lets Claude (or any MCP client) read your
[Tanda](https://www.tanda.co) workforce data: staff, rosters, timesheets, leave and clock-ins.

It runs on your own machine with your own Tanda API token. It only ever sends `GET` requests, so it
cannot change anything in Tanda. There is no hosted service in the middle.

> **Status: 0.1.0, early.** Everything is tested against a fake Tanda API in CI, but it has not
> yet been run against a real Tanda account. Fixes from checking the tools against Tanda's API spec
> (such as `list_availability`) are on `main` and not yet released. What has and hasn't been checked
> is in [docs/verification.md](docs/verification.md).

<p align="center"><img src="docs/architecture.svg" alt="MCP client talks to tanda-mcp on your computer over stdio; tanda-mcp sends HTTPS GET requests to the Tanda API using your TANDA_TOKEN" width="760"></p>

## What you can ask

- "Who's rostered in the kitchen next week?"
- "Compare scheduled and worked hours for Jordan in March."
- "Who has more than 80 hours of annual leave banked?"
- "Who is available to work on Saturday?"

There are 17 read-only tools: `who_am_i`, `list_users`, `get_user`, `list_departments`,
`list_locations`, `list_qualifications`, `get_roster`, `list_schedules`, `list_availability`,
`list_shifts`, `get_timesheets`, `list_clockins`, `list_leave`, `list_leave_balances`, `search`,
`fetch` and `get_endpoint` (any other v2 `GET` endpoint). Details in [docs/tools.md](docs/tools.md).

## Setup

**1. Make a Tanda token.** Open
[my.tanda.co/api/oauth/access_tokens](https://my.tanda.co/api/oauth/access_tokens), click
**New Token**, tick the read scopes you want (see [docs/tools.md](docs/tools.md#scopes)), save,
and copy the token. Tanda only shows it once.

**2. Add it to Claude.**

Claude Desktop: download
[tanda-mcp.mcpb](https://github.com/patrickemoore/tanda-mcp/releases/latest/download/tanda-mcp.mcpb),
open it (or drag it onto Settings → Extensions), click **Install** and paste your token. Nothing
else to install.

Claude Code (needs [uv](https://docs.astral.sh/uv/getting-started/installation/)):

```sh
claude mcp add tanda --env TANDA_TOKEN=paste-token-here -- uvx tanda-mcp
```

Other MCP clients: run `uvx tanda-mcp` with `TANDA_TOKEN` set; see [docs/setup.md](docs/setup.md).

Want it in claude.ai or ChatGPT instead? Run it as a remote connector with Tanda sign-in:
see [docs/remote.md](docs/remote.md).

If you sign in to Tanda somewhere other than `my.tanda.co`, also set `TANDA_BASE_URL` to that
host followed by `/api/v2`.

## Check it works

Ask Claude: **"Use Tanda to tell me who I am."** It should call `who_am_i` and reply with your name
and organisation. If the token is wrong you'll see a clear `401` message instead.

Without an AI client, the MCP Inspector shows the tools and lets you call them by hand:

```sh
npx @modelcontextprotocol/inspector -e TANDA_TOKEN=paste-token-here uvx tanda-mcp
```

The server is listed in the [MCP Registry](https://registry.modelcontextprotocol.io) as
`io.github.patrickemoore/tanda-mcp`.

## Security

- Your token stays on your machine, in your MCP client's config. It is never logged.
- The server only issues `GET` requests and every tool is marked read-only.
- Give the token only the scopes you need. Leave out `cost` unless you want pay rates visible.
- `--http` mode has no authentication of its own: keep it on localhost.

More in [docs/security.md](docs/security.md).

## Development

```sh
uv sync
uv run pytest            # unit + end-to-end tests against a fake Tanda API
```

CI runs strict lint, types, size limits, dead-code and dependency checks, and tests on Linux,
macOS and Windows. See [docs/decisions.md](docs/decisions.md) for why things are the way they are.

## Licence

Apache-2.0. Not affiliated with or endorsed by Tanda.

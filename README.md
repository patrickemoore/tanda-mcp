# Tanda MCP

<!-- mcp-name: io.github.patrickemoore/tanda-mcp -->

[![CI](https://github.com/patrickemoore/tanda-mcp/actions/workflows/ci.yml/badge.svg)](https://github.com/patrickemoore/tanda-mcp/actions/workflows/ci.yml)
[![Coverage](https://codecov.io/gh/patrickemoore/tanda-mcp/graph/badge.svg)](https://codecov.io/gh/patrickemoore/tanda-mcp)
[![Licence](https://img.shields.io/github/license/patrickemoore/tanda-mcp)](LICENSE)
[![Release](https://img.shields.io/github/v/release/patrickemoore/tanda-mcp)](https://github.com/patrickemoore/tanda-mcp/releases)

An [MCP](https://modelcontextprotocol.io) server that lets Claude (or any MCP client) read your
[Tanda](https://www.tanda.co) workforce data: staff, rosters, timesheets, leave and clock-ins. It
runs on your own machine with your own Tanda API token and only ever sends `GET` requests.

<p align="center"><img src="docs/architecture.svg" alt="MCP client talks to tanda-mcp on your computer over stdio; tanda-mcp sends HTTPS GET requests to the Tanda API using your TANDA_TOKEN" width="760"></p>

## What it does

Ask things like "Who's rostered in the kitchen next week?", "Compare scheduled and worked hours
for Jordan in March" or "Who has more than 80 hours of annual leave banked?". Every tool is
read-only; parameters and Tanda scopes are in [docs/tools.md](docs/tools.md).

| Tool | Returns | Read-only |
| --- | --- | --- |
| `who_am_i` | Return the Tanda user and organisation the token belongs to. | yes |
| `list_users` | List staff: id, name, departments, employment dates and basis, contracted hours, award. | yes |
| `get_user` | Return one staff member by Tanda user id (same fields as `list_users`). | yes |
| `list_staff_names` | Map Tanda user ids to names, to label user_ids in shifts, leave or clock-ins. | yes |
| `get_user_qualifications` | List one staff member's qualifications (licences, certificates) with expiry dates. | yes |
| `list_departments` | List departments (teams) with their location and staff ids. | yes |
| `list_locations` | List locations (sites) in the organisation, with their addresses. | yes |
| `list_qualifications` | List qualification types (licences, certificates) defined in Tanda. | yes |
| `list_custom_events` | List custom calendar events (public holidays, promotions) between two dates. | yes |
| `get_sales_targets` | Return roster sales targets (expected demand) for a day or week. | yes |
| `get_roster` | Return the roster (week of schedules) that contains `day`. | yes |
| `list_schedules` | List scheduled (rostered) shifts between two dates, at most 7 days apart (Tanda's limit). | yes |
| `get_schedule` | Return one scheduled shift by id. | yes |
| `list_availability` | Return each staff member's day-by-day available hours (Tanda's effective availability). | yes |
| `list_shifts` | List worked shifts (actual start, finish and breaks) between two dates. | yes |
| `get_shift` | Return one worked shift by id, with names. | yes |
| `list_clockins` | List raw clock in, clock out and break events for one user or one time clock. | yes |
| `get_timesheets` | Return timesheets for the pay period containing `day`, with names. | yes |
| `get_timesheet` | Return one timesheet by id, with its shifts. | yes |
| `list_leave` | List leave requests overlapping two dates. | yes |
| `get_leave_request` | Return one leave request by id. | yes |
| `list_leave_balances` | Return accrued leave balances per leave type for the given staff. | yes |
| `search` | Find staff, departments and locations whose name contains `query`. | yes |
| `fetch` | Return the full record for an id returned by `search`. | yes |
| `get_endpoint` | GET any Tanda API v2 endpoint not covered by another tool. | yes |

Status: 0.2.0. Tested against a fake Tanda API and Tanda's published spec, not yet against a real
account ([docs/verification.md](docs/verification.md)).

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
- Staff records come back as name, departments and employment dates only. Passcodes, dates of
  birth, addresses, contact details, emergency contacts, bank, tax, super and visa details are
  filtered out on the server, whatever the token can see.
- Give the token only the scopes you need. Never `financial` or `personal`; leave out `cost`
  unless you want pay rates visible.
- `--http` mode has no authentication of its own: keep it on localhost.

## Documentation

[Setup for other clients](docs/setup.md), [remote mode](docs/remote.md),
[deploying to Cloud Run](docs/deploy.md), [cost](docs/cost.md), [security](docs/security.md),
[design decisions](docs/decisions.md), [roadmap](docs/roadmap.md) and
[contributing](CONTRIBUTING.md).

## Disclaimer

Tanda MCP is an unofficial, personal project, not affiliated with or endorsed by Tanda. It comes
with no warranty, and you are responsible for using it within Tanda's terms and the law. It passes
your staff's personal data to the AI client you connect, so you may be the data controller for it.
Details in [docs/disclaimer.md](docs/disclaimer.md).

## Licence

Apache-2.0, see [LICENSE](LICENSE).

# Verification log

What has and has not been checked against real systems.

| Check | Against | Result |
| --- | --- | --- |
| All tools, error mapping, path validation | Fake Tanda (in-process) | pass (CI) |
| `tanda-mcp` over stdio, bad token handling | Fake Tanda over real HTTP | pass (CI) |
| Streamable HTTP answers `initialize` | Local run and Docker image | pass (CI) |
| Remote OAuth flow (register, PKCE, Tanda callback, refresh, tool call) | Fake Tanda OAuth, in-process | pass (CI) |
| Remote OAuth against Tanda's real OAuth | my.tanda.co | not yet run |
| Endpoints, parameters, required params and scopes of every tool | Tanda's published OpenAPI spec (2026-12-09) | pass after fixes below |
| `scripts/verify_live.py` runs all 25 tools | Fake Tanda over real HTTP | pass (CI) |
| Staff HR fields never reach tool output (fake staff carry passcode, DOB, address, bank, tax, super, licence numbers) | Fake Tanda (in-process) | pass (CI) |
| Tools against a real Tanda account (`scripts/verify_live.py`) | my.tanda.co | not yet run |
| Install from PyPI with `uvx tanda-mcp@0.2.0`, lists 25 tools over stdio | PyPI | pass (manual, 2026-12-09) |
| `.mcpb` attached to the v0.2.0 release; 0.2.0 listed in the MCP Registry | GitHub, registry API | pass (manual, 2026-12-09) |
| Image `ghcr.io/patrickemoore/tanda-mcp:v0.2.0` published by the release workflow | GHCR | pass (CI, 2026-12-09) |
| `uvx --from` GitHub `main.zip`, `--help` | GitHub archive | pass (manual, 2026-12-09) |
| `uvx --from git+https://...` | GitHub | fails: uv can't read SHA-256 repos |
| OpenTofu config: fmt, validate, tflint | Local and CI | pass |
| `tofu apply` to a real GCP project, kill switch fired | Google Cloud | not yet run |
| `.mcpb` bundle unpacks and answers `initialize` via `uv run` | Local and CI | pass |
| `.mcpb` installed in Claude Desktop | Claude Desktop | not yet run |

## Cross-check against Tanda's OpenAPI spec (2026-12-09)

Each tool's path, query parameters, required parameters and `security` scope were compared with
`/api/v2/openapi`, the spec behind Tanda's API docs. OAuth URLs, the token response and the
`Authorization: bearer` header also match. Fixed:

- `list_unavailability` called `GET /unavailability`, which is no longer in the spec. Replaced by
  `list_availability` on `GET /availability/effective` (same `unavailability` scope).
- `list_leave_balances`: Tanda requires `user_ids`; it is now required here too.
- `list_clockins`: Tanda requires `user_id` or `device_id`; `device_id` added and one of them enforced.
- `get_roster`: Tanda answers `204 No Content` when no roster covers the day; the client now returns
  `null` instead of failing to parse an empty body.
- Error hints for `400` (bad parameters) and `402` (account locked for billing).

The fake Tanda now rejects calls missing the parameters the spec marks as required.

### 0.2.0 additions (checked 2026-12-09)

New tools and filters were checked against the same spec before writing them: `GET /users`
(`location_id`, `show_inactive`), `/schedules` (`location_id`, `include_names`, `show_costs`),
`/shifts` and `/timesheets/on/{date}` (`report_location_id`, `include_names`, `show_costs`),
`/timesheets/for/{user_id}/on/{date}`, `/schedules/{id}`, `/shifts/{id}`, `/timesheets/{id}`,
`/leave/{id}`, `/departments` (`location_id`), `/custom_events` (`from`, `to` required) and
`/rosters/sales_targets/{day|week}/{date}`. The staff field names in the privacy filter come from
the spec's user schema. Tanda has no leave status parameter, so `list_leave` filters by status
itself, and no department filter on users, schedules or shifts, so those filter on
`department_ids` / `department_id`. The spec has no endpoint to list timesheets or rosters over a
range, so those stay "on a day".

## Running the live check

```sh
TANDA_TOKEN=... uv run python scripts/verify_live.py
```

It calls every tool once (read-only) and prints a table with each result and the shape of the
answer (list length or top-level keys), never the records themselves. Paste the table here.

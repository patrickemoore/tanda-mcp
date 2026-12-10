# Security

## Threat model

tanda-mcp runs as a local process started by your MCP client. It holds one Tanda token and talks
only to the Tanda API root you configure (`https://my.tanda.co/api/v2` by default).

What it protects against:

- **Accidental writes.** The HTTP client exposes only `GET`. No tool can create, edit, approve or
  delete anything, and every tool carries `readOnlyHint: true`.
- **Path tricks via `get_endpoint`.** Paths are matched against a strict pattern before use, so a
  model cannot point the token at another host or at Tanda's OAuth endpoints.
- **Token leaks in logs.** The token is never printed; `Settings.__repr__` masks it. HTTP logs show
  the URL and query, never headers.
- **Plain-text transport.** A non-HTTPS `TANDA_BASE_URL` is refused (localhost is allowed for tests).

- **Staff HR data reaching the model.** Tanda's `user` scope on its own returns passcodes, dates of
  birth, addresses and emergency contacts, and no narrower scope exists, so the server filters
  instead (`src/tanda_mcp/privacy.py`):
  - Every staff record (`list_users`, `get_user`, `fetch`, `get_endpoint` under `users`) keeps only
    `id, name, active, department_ids, report_department_id, managed_department_ids, employee_id,
    employment_start_date, employment_end_date, time_zone, platform_role_ids,
    contracted_weekly_hours, award_template_organisation_id, award_tag_ids`, plus `hourly_rate`
    and `salary` when `show_wages` is set (Tanda only sends them with the `cost` scope).
    `employment_basis` (full time, part time, casual) is copied out of Tanda's `tax_declaration`;
    the rest of that object, tax file number included, is dropped.
  - Every response, from every tool, loses these keys at any depth: `passcode`, `date_of_birth`,
    `address`, `emergency_contacts`, `ssn`, `kiwi_saver`, `answered_questions`, `custom_fields`,
    `license_number`, `platform`, `platform_records`, and anything starting `bank_`, `tax_`,
    `super_fund`, `visa` or `onboarding`. (`list_locations` keeps site addresses.)
  - `get_endpoint` refuses `personal_details`, `super_funds`, `onboarding_forms`,
    `organisation_questions` and `user_contracts`.
  - Only the operator can widen the staff fields, with `TANDA_USER_FIELDS` (comma separated, e.g.
    `email,phone`). No tool argument can, and the server refuses to start if it names a filtered key.
  - Remote mode refuses to start if `TANDA_SCOPES` includes `financial` or `personal`.

What it does not protect against:

- **Whatever else the token can read, the model can read.** Data returned to your MCP client is sent
  to that client's model provider under their terms. Scope the token to what you're comfortable
  sharing: never `financial` or `personal`, and `cost` only if pay rates and costs should be visible.
  In local mode the server can't see a personal token's scopes, so this part is up to you.
- **Prompt injection from Tanda data.** Free-text fields (notes, names) reach the model verbatim.
  Since the server is read-only, the worst outcome is a misleading answer, not a changed record.
- **Remote mode token lifetime.** In `--remote` mode access tokens last an hour and refresh tokens
  30 days, and they can't be revoked individually (see [remote.md](remote.md)).
- **Network exposure in `--http` mode.** HTTP mode has no authentication. It binds to `127.0.0.1` by
  default and prints a warning if you bind anywhere else.

## Reporting

Please report security issues privately through GitHub's
[security advisories](https://github.com/patrickemoore/tanda-mcp/security/advisories/new).

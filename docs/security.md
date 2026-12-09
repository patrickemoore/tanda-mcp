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

What it does not protect against:

- **Whatever the token can read, the model can read.** Data returned to your MCP client is sent to
  that client's model provider under their terms. Scope the token to what you're comfortable sharing.
- **Prompt injection from Tanda data.** Free-text fields (notes, names) reach the model verbatim.
  Since the server is read-only, the worst outcome is a misleading answer, not a changed record.
- **Remote mode token lifetime.** In `--remote` mode access tokens last an hour and refresh tokens
  30 days, and they can't be revoked individually (see [remote.md](remote.md)).
- **Network exposure in `--http` mode.** HTTP mode has no authentication. It binds to `127.0.0.1` by
  default and prints a warning if you bind anywhere else.

## Reporting

Please report security issues privately through GitHub's
[security advisories](https://github.com/patrickemoore/tanda-mcp/security/advisories/new).

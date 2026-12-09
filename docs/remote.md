# Remote mode (Claude and ChatGPT connectors)

`tanda-mcp --remote` serves streamable HTTP at `/mcp` and protects it with OAuth 2.1. MCP clients
register themselves (dynamic client registration), use PKCE, and send each user to Tanda to sign
in. Every tool call then runs as that Tanda user, with that user's permissions.

Run one instance per organisation. There is no shared hosted service.

## How sign-in works

1. Claude or ChatGPT registers with `POST /register` and opens `/authorize`.
2. tanda-mcp redirects the user to Tanda's own sign-in and consent page.
3. Tanda redirects back to `/oauth/tanda/callback`; tanda-mcp swaps Tanda's code for the user's
   Tanda token and hands the client a short-lived authorization code.
4. The client swaps that code (with its PKCE verifier) at `POST /token` for an access token
   (1 hour) and a refresh token (30 days).

Nothing is written to disk or a database. Client ids, codes and tokens are AES-256-GCM sealed
blobs, each bound to its purpose, so the server can scale to zero and run as many instances as needed.

## Setup

1. In Tanda, create an OAuth application at
   [my.tanda.co/api/oauth/applications](https://my.tanda.co/api/oauth/applications) with redirect
   URI `https://YOUR-HOST/oauth/tanda/callback`. Note the client id and secret.
2. Make a sealing key: `python -c "import base64,os; print(base64.b64encode(os.urandom(32)).decode())"`
3. Run the server with these environment variables:

   | Variable | Value |
   | --- | --- |
   | `PUBLIC_URL` | `https://YOUR-HOST` (HTTPS, no trailing slash) |
   | `TANDA_CLIENT_ID`, `TANDA_CLIENT_SECRET` | from step 1 |
   | `SEAL_KEY` | from step 2 |
   | `TANDA_URL` | optional, default `https://my.tanda.co` |
   | `TANDA_SCOPES` | optional, default read scopes (see [tools.md](tools.md#scopes)); `financial` and `personal` are refused |
   | `TANDA_USER_FIELDS` | optional, extra staff fields to return, e.g. `email,phone` (see [security.md](security.md)) |

   ```sh
   uvx tanda-mcp --remote --host 0.0.0.0 --port 8080
   ```

4. Add `https://YOUR-HOST/mcp` as a custom connector in Claude (Settings → Connectors) or in
   ChatGPT (Settings → Connectors, developer mode).

To host it on Google Cloud Run for free with a hard spending cap, see [deploy.md](deploy.md).

## Limits and trade-offs

- **No early revocation.** Sealed tokens can't be revoked one by one; they expire. To cut everyone
  off at once, change `SEAL_KEY`. Removing the app's access in Tanda also stops calls immediately.
- **Codes are not single-use.** An authorization code is valid for 2 minutes and is useless without
  the client's PKCE verifier, which never leaves the client.
- **Not yet checked against live Tanda OAuth.** The flow is tested end to end against a fake of
  Tanda's `/api/oauth/token`. See [verification.md](verification.md).

# Roadmap

| Milestone | Scope | Status |
| --- | --- | --- |
| 70% | Tanda client and 17 read-only tools, stdio, `uvx` install | done |
| 80% | Unit + end-to-end tests against a fake Tanda, CI on three OSes, README setup | done |
| 90% | Releases on PyPI, GHCR and the MCP Registry (0.1.1, done); live verification against a real Tanda account (not yet) | in progress |
| 100% | Remote mode for ChatGPT and claude.ai connectors (streamable HTTP, OAuth 2.1 with PKCE and dynamic client registration, proxied to Tanda's OAuth): code done, see [remote.md](remote.md). Cloud Run deploy with OpenTofu and a hard spending cap: written and validated, see [deploy.md](deploy.md); not yet applied to a real project | in progress |

## Remote mode plan

- The server acts as an OAuth authorization server for MCP clients and delegates sign-in to Tanda's
  own OAuth (`/api/oauth/authorize`, `/api/oauth/token`), so each user's Tanda permissions apply.
- Deployed per organisation on Google Cloud Run (scale to zero, max one instance), defined in
  OpenTofu, with a budget wired to a function that detaches billing at the limit.
- Target cost USD 0/month on the always-free tier.

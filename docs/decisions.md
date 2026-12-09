# Design decisions

Short records of choices made, and why. Newest at the bottom.

1. **Python + the official MCP SDK (`mcp` 2.x, `MCPServer`).** First-party, typed, supports stdio
   and streamable HTTP. Installs with one `uvx` command, no global installs.
2. **Self-hosted per user, not a shared service.** Each person runs the server with their own Tanda
   token. No one else ever holds a customer's workforce data or credentials, and it costs nothing
   to operate. Remote mode for ChatGPT and claude.ai connectors (decision 14 onwards) keeps
   this: each organisation deploys its own instance.
3. **Read-only by construction.** The HTTP client only has `get()`. Write tools (approve leave,
   publish rosters) would need a different safety story and are out of scope for 0.x.
4. **Raw JSON out, as a single text block.** MCP tools should return data and let the model
   summarise. Lists are serialised as one compact JSON array rather than one content block per item,
   which some clients render badly.
5. **Personal access token, not OAuth, for local use.** Tanda lets an admin mint a token in a minute
   with chosen scopes. An OAuth app would add a client registration step for every user.
6. **`httpx2` over `httpx`.** The MCP SDK already depends on `httpx2`; reusing it keeps the install to
   one HTTP stack.
7. **Generic `get_endpoint` escape hatch.** Tanda has well over 100 endpoints. A dozen focused tools
   cover the common questions; the escape hatch covers the rest without bloating the tool list. It is
   path-validated and still `GET` only.
8. **`search` / `fetch`.** Included so ChatGPT connectors and deep-research clients work without a
   special mode.
9. **Fake Tanda for tests.** A small Starlette app with invented data stands in for Tanda. Unit tests
   run it in-process; end-to-end tests run it as a real HTTP server and drive the installed
   `tanda-mcp` command over stdio. Live checks against a real account are listed separately in
   [verification.md](verification.md).
10. **Size limits** (100 lines per file, 20 per function) and strict ruff/mypy are enforced in CI to
    keep the code easy to read.
11. **No copyright header per file (ruff CPY001 off).** The Apache-2.0 `LICENSE` at the root covers
    the project; per-file headers add noise.
12. **Hand-laid diagram, no Tanda logo.** `docs/architecture.py` writes `docs/architecture.svg` on a
    fixed grid (auto-layout looked messy). It uses the Python logo (allowed by the PSF trademark
    policy for referring to Python) and generic icons; Tanda's brand terms for third parties aren't
    published, so Tanda is a generic cloud.
13. **Releases are gated.** The release workflow re-runs the whole CI (lint, matrix tests, e2e,
    container smoke test) and only then publishes to PyPI, GHCR and the MCP Registry.
14. **Remote mode is stateless.** Client registrations, authorization codes and tokens are
    AES-GCM sealed JSON, bound to their purpose. No database means Cloud Run can scale to zero at
    no cost. The trade-offs (no per-token revocation, codes reusable for 2 minutes behind PKCE) are
    written up in [remote.md](remote.md).
15. **Tanda's OAuth, not tokens pasted into a form.** In remote mode each user signs in to Tanda
    directly, so the server never sees a password and Tanda's own permissions apply per user.
16. **Google Cloud Run, OpenTofu, hard cap.** Cloud Run's always-free tier and scale to zero fit a
    per-organisation server costing nothing. The budget kill switch detaches billing rather than just
    alerting. GHCR images are pulled through an Artifact Registry remote repository because Cloud Run
    only pulls from Artifact Registry or Docker Hub.
17. **Kill-switch logic separate from Google libraries.** `infra/killswitch/logic.py` is pure Python
    and unit-tested; `main.py` is a thin wrapper deployed with its own pinned requirements.
18. **Desktop extension (`.mcpb`) as the main install path.** Claude has no public "Add to Claude"
    deep link for custom servers, so the one-click option is an MCPB bundle attached to each release.
    It uses the `uv` server type, so Claude Desktop supplies Python and dependencies from `uv.lock`.
    The release also lists the bundle in the MCP Registry next to the PyPI package.
19. **SHA-256 Git objects, so pre-release installs use the zip archive.** uv can't fetch from a
    SHA-256 repository (`mismatched algorithms`), so `uvx --from git+...` fails. GitHub's
    `archive/refs/heads/main.zip` works with plain `uvx --from` until 0.1.0 is on PyPI.

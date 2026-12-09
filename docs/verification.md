# Verification log

What has and has not been checked against real systems.

| Check | Against | Result |
| --- | --- | --- |
| All tools, error mapping, path validation | Fake Tanda (in-process) | pass (CI) |
| `tanda-mcp` over stdio, bad token handling | Fake Tanda over real HTTP | pass (CI) |
| Streamable HTTP answers `initialize` | Local run and Docker image | pass (CI) |
| Remote OAuth flow (register, PKCE, Tanda callback, refresh, tool call) | Fake Tanda OAuth, in-process | pass (CI) |
| Remote OAuth against Tanda's real OAuth | my.tanda.co | not yet run |
| Tools against a real Tanda account | my.tanda.co | not yet run |
| Install from PyPI with `uvx tanda-mcp@0.1.0`, `--help` | PyPI | pass (manual, 2026-12-09) |
| `.mcpb` attached to the v0.1.0 release; listed in the MCP Registry | GitHub, registry API | pass (manual, 2026-12-09) |
| Image `ghcr.io/patrickemoore/tanda-mcp:v0.1.0` published | GHCR | pass (manual, 2026-12-09) |
| `uvx --from` GitHub `main.zip`, `--help` | GitHub archive | pass (manual, 2026-12-09) |
| `uvx --from git+https://...` | GitHub | fails: uv can't read SHA-256 repos |
| OpenTofu config: fmt, validate, tflint | Local and CI | pass |
| `tofu apply` to a real GCP project, kill switch fired | Google Cloud | not yet run |
| `.mcpb` bundle unpacks and answers `initialize` via `uv run` | Local and CI | pass |
| `.mcpb` installed in Claude Desktop | Claude Desktop | not yet run |

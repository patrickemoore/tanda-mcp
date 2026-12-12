# Security policy

## Reporting a vulnerability

Please report vulnerabilities privately through
[GitHub's private vulnerability reporting](https://github.com/patrickemoore/tanda-mcp/security/advisories/new),
not in a public issue. This is a personal project: expect a first reply within 14 days.

## Supported versions

Only the latest release, and `main`, get fixes.

## Scope

In scope: this server, its container image, the Claude Desktop extension and the OpenTofu in
`infra/`. Out of scope: Tanda itself, the AI clients that connect to the server, and Google Cloud.
Report problems with those to their owners.

The threat model is in [docs/security.md](docs/security.md).

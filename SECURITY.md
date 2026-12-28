# Security Policy

## Supported versions

This repository has no released versions; `main` is the supported branch.

## Reporting a vulnerability

Please **do not** open a public issue for a security problem. Use GitHub's
private reporting flow:

1. Go to the repository's **Security** tab.
2. Click **Report a vulnerability** (GitHub Security Advisories).

If that is not available, contact the maintainer via their GitHub profile and
avoid sharing secrets or exploit details publicly.

## Scope

This project is mostly research documents and a local Python model, but the
following are still in scope:

- Leaked credentials or tokens in the repository or its history.
- Untrusted CSV/JSON input causing crashes, path traversal, or code execution
  in `models/copra_unit_economics.py`.
- Dependency or GitHub Actions supply-chain issues.

## Secret hygiene

- Never commit API keys, GitHub tokens, or `.env` files.
- If a secret is committed by mistake, revoke it at the provider first, then
  clean up. Rotating the credential is what actually stops the leak.

We aim to acknowledge reports within 7 days.

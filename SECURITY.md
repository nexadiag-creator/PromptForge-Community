# Security Policy

## Reporting a vulnerability

If you discover a security vulnerability in PromptForge, please report it privately to the maintainers rather than opening a public issue.

Include:
- a description of the vulnerability,
- steps to reproduce,
- the affected version(s),
- any suggested mitigation.

## Scope

Security-relevant areas include:
- path traversal and file handling in the library engine,
- prompt import/export,
- packaging and distribution (preventing leakage of private content),
- dependency vulnerabilities (checked via `pip-audit`).

## Supported versions

Only the latest `V0.02.00` line is currently supported.

## Notes

PromptForge is a local-first tool. It does not run a network service. Prompt content is stored locally in the user data directory.
# Security Policy

## Reporting a vulnerability

If you discover a security vulnerability in PromptForge, please report it privately via [GitHub Security Advisories](https://github.com/nexadiag-creator/PromptForge-Community/security/advisories/new) rather than opening a public issue.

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
- dependency vulnerabilities in third-party dependencies (checked with `pip-audit`). This audits dependencies only; the local PromptForge package is not published on PyPI and is not audited by that tool.

## Supported versions

Only the latest 0.2.x release line is supported. The published v0.2.0 assets remain historical and are not replaced.

## Notes

PromptForge is a local-first tool. It does not run a network service. Prompt content is stored locally in the user data directory.
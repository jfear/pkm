---
status: evergreen
tags: [meta]
updated: 2026-12-28
---

# Privacy rules (public repo)

> TL;DR: genericize identities and infrastructure, never commit secrets, review
> generated content before committing.

The vault is public. Once pushed, deletion is not retraction.

## Hard rules

1. **No secrets.** API keys, tokens, passwords, hostnames with credentials,
   private keys — even in examples. A gitleaks pre-commit hook blocks; never
   bypass it. Use obviously-fake placeholders (`<TOKEN>`, `example.com`).
2. **No local absolute paths.** No `/home/<user>/...` or `/var/home/<user>/...`;
   write `~/...`, a project-relative path, or name the repo instead.
3. **No homelab identities.** Machine/toolbox names, usernames, IPs, internal
   service URLs, ports, network topology → genericize to roles ("the database
   host", "host A"). Same for the AI stack beyond public software names.
4. **No employer-internal or confidential material**, including NDA'd project
   names, internal doc quotes, or client identities. Frame work problems
   abstractly.
5. **No third-party personal data** — names, emails, quotes of private
   conversations. Paraphrase public statements with citations instead.

## Review gate

Agents: run the privacy pass *before* staging, not after. Checklist:
`rg -in 'jfear|/home/|/var/home/|192\.168|10\.0|\.local|token|secret|password|api[_-]?key'`
across changed files, then read hits in context (words like "password" in a
security note are fine; values are not).

## If something leaks

Rotate the credential first, scrub git history (`git filter-repo`) second,
assume the secret is compromised until rotated.

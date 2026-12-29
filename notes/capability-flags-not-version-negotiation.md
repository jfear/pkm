---
status: seed
tags: [research]
updated: 2026-12-29
---

# Capability flags are not version negotiation — mature systems gate per feature anyway

> TL;DR: even when client and core ship from one workspace and wire-version
> negotiation is pointless, mature session protocols still declare *capability
> flags* at initialize — because the question they answer is "may this
> connection receive/answer feature F", which is a routing and safety question,
> not a compatibility one.

## The distinction

Version negotiation asks: *which wire formats do both peers speak?* When client
and core compile from one repository, that question is empty — and cutting it
from a design is reasonable. Capability flags ask something orthogonal and
permanently live: *can this particular connection handle this message class?* No
client is privileged, but clients are not identical: a headless agent may have
no human to answer an approval prompt; a minimal CLI may not render terminals.

## What mature systems do

- Codex app-server does capability negotiation at `initialize`
  (`experimentalApi`, `requiredHumanApproval`) and **gates fan-out on it** —
  only capable clients receive or answer those requests — with a defined failure
  when no capable client exists[^1].
- ACP declares client capabilities in the initialization handshake and routes
  `session/request_permission` accordingly[^2].
- LSP has long done the same in both directions (client and server capabilities
  objects at `initialize`)[^3].

## Why it is load-bearing, not decoration

Without capability flags, fan-out has to prompt whoever happens to be attached:
non-capable clients get garbage they must ignore, capable clients may miss the
request entirely, and the task hangs invisibly. With them, the core can state
the failure precisely — *no eligible approver* — which is the precondition for
any sane policy on that failure (see the open question in [[session-core]]).
Flags also keep per-client views out of the core's reducer: filtering is
routing, done per connection ([[session-core-authority-hybrid]]).

The cheap-insurance argument: an `initialize`-time flags object costs almost
nothing and every named system pays it even in lockstep deployments.

## Related

- [[session-core-rust-architecture]] — where this rule was settled (both models
  agreed)
- [[agent-client-protocol]] — and its one-client-per-session limitation
- [[openai-codex-app-server-architecture]] — approval replay to *eligible*
  reconnects is capability-gated fan-out
- [[snapshot-attach-not-event-replay]] — pending approvals must be in the
  snapshot so a capable late joiner learns them

## References

[^1]: OpenAI, `codex-rs` app-server — `InitializeCapabilities`, approval gating
    and replay. Verified against a local checkout 2026-12-29.
    <https://github.com/openai/codex>

[^2]: Agent Client Protocol Rust SDK — client capabilities,
    `session/request_permission`.
    <https://github.com/agentclientprotocol/rust-sdk>

[^3]: LSP 3.17 specification — `initialize`, client/server capabilities.
    <https://microsoft.github.io/language-server-protocol/specifications/lsp/3.17/specification/>

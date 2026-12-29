---
status: growing
tags: [tooling, research]
updated: 2026-12-29
---

# Agent Client Protocol (ACP)

> TL;DR: ACP standardizes the editor↔coding-agent session over stdio NDJSON with
> request/response/notification plus permission requests — but it assumes one
> client per session, which is exactly the assumption a multi-client session
> core must replace with capability flags and approval withdrawal.

- Author: Agent Client Protocol project
- Kind: repo (official Rust SDK)
- Canonical URL: <https://github.com/agentclientprotocol/rust-sdk>
- Accessed: 2026-12-29 (local shallow checkout; constants spot-checked)

## Summary (their claims, their framing)

- Three message classes plus initialization handshake: `session/prompt`
  (request), `session/update` (notification), and `session/request_permission`
  (server-initiated request)[^1].
- Transport: stdio with newline-delimited JSON; default maximum line size **64
  MiB**[^1].
- Client capability flags are declared at initialize; the agent gates feature
  delivery on them[^1].
- The permission flow has no withdrawal or resolution broadcast — it presumes
  the single attached client answers[^1].

## My take (my claims, linked to my notes)

ACP is the strongest evidence for the message-shape half of
[[session-core-rust-architecture]] (three classes + server requests, NDJSON with
a hard line cap — see also rmcp's 16 MiB cap[^2]). Its one-client-per-session
assumption is the load-bearing limitation: with N interchangeable clients, a
permission request can be answered twice or never, which is why the design needs
pending-decision state in the projection and an `approval.resolved` broadcast
([[capability-flags-not-version-negotiation]],
[[snapshot-attach-not-event-replay]]). The unresolved
approval-with-no-capable-approver question in [[session-core]] is ACP's failure
mode made explicit.

## References

[^1]: Agent Client Protocol, official Rust SDK — `session/update`,
    `session/request_permission`, capability flags,
    `DEFAULT_MAX_LINE_SIZE = 64 MiB`. Verified against a local checkout
    2026-12-29. <https://github.com/agentclientprotocol/rust-sdk>

[^2]: Model Context Protocol Rust SDK `rmcp` — `DEFAULT_MAX_LINE_LENGTH` 16 MiB.
    Verified locally 2026-12-29.
    <https://github.com/modelcontextprotocol/rust-sdk>

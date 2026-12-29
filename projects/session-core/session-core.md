---
status: growing
tags: [research]
updated: 2026-12-29
---

# Project: what architecture should a Rust session-core process use?

> TL;DR: before scaffolding a Rust "session core" (one process owning all
> session state, GUI/CLI/agent clients as equal peers, hour-long child-process
> tasks), a five-phase research run settled the vocabulary and the rules; this
> project tracks the answer and its two open items.

## Question

Which architecture lets a single Rust process hold all authoritative session
state, serve GUI, CLI, and agent clients as equal peers over one protocol, and
supervise tasks that run up to an hour as child processes?

## Current answer

Single-writer session core; commands in / revisioned state out
([[session-core-authority-hybrid]]); UDS + NDJSON with one bounded queue and
writer task per connection ([[per-connection-queue-backpressure]]); snapshot +
`epoch` + `revision` on attach, heal by re-snapshot, never replay
([[snapshot-attach-not-event-replay]]); child-process tasks supervised with
process-group TERM→grace→KILL and an interruption record written at spawn
([[child-process-kill-semantics]]); attach-or-start via a held election lock
plus a bound rendezvous socket ([[daemon-attach-or-start-handshake]]); a
seven-crate workspace with a CI-enforced leaf protocol crate
([[in-process-transport-test-seam]]) and capability flags at initialize
([[capability-flags-not-version-negotiation]])[^1].

**Live questions** (the only places the research left a real choice):

1. **Approval with no capable approver attached** — park visibly in the
   projection with a deadline, defaulting to fail-closed, is the synthesized
   recommendation; the state machine is unwritten.
2. **Snapshot-vs-subscribe ordering** — actor-turn vs
   subscribe-then-filter-by-revision; both correct, pick at implementation.

## Evidence & runs

- [[session-core-rust-architecture]] — synthesis of run
  2026-12-28-session-core-rust-architecture (two models on one frozen prompt,
  merged with citation spot-checks)
- [[openai-codex-app-server-architecture]] — the most-cited prior system
- [[agent-client-protocol]] — message classes; its one-client-per-session
  assumption is what this design must beat

## Done when

- [ ] Both live questions resolved in writing (pending-decision state machine;
  ordering choice)
- [ ] The three exposed tests specified (snapshot-window event; `since=rev`
  against an evicted ring; attach-or-start race)
- [ ] Workspace scaffolded from the seven-crate sketch, or the sketch is
  deliberately revised

## Related

- [[session-core-rust-architecture]] — the full synthesis with citations
- [[rust-gui-framework-tradeoffs]] — the GUI client for this same core; its
  "pushed events wake the UI" ranking is the client-side half
- [[session-core-authority-hybrid]] — the central verdict, graduated

## References

[^1]: Synthesis of run 2026-12-28, verified against Codex, zellij, Turborepo,
    tokio, LSP, Jupyter, ACP, and Docker prior art; see
    `projects/session-core/session-core-rust-architecture.md` for the per-claim
    citations.

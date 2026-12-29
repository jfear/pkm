---
status: growing
tags: [research]
updated: 2026-12-29
---

# Heal by re-snapshot: epoch + revision beats event replay

> TL;DR: with ephemeral events, every state-bearing message carries an epoch and
> a strictly monotonic revision; a client accepts `r′ > r` and treats any
> `r′ ≤ r` as proof it missed something — re-snapshot — and the core refuses
> `sinceRevision` replay it cannot honestly serve.

## The problem

A client attaches (or reconnects) mid-session while mutations continue
underneath. If events are ephemeral — no retained transcript — replay is off the
table, so coherence must come from *snapshots that are provably current* and a
protocol for detecting staleness.

## The rules

1. **Snapshot and subscription registration are one serialized step.** Either
   read the projection at `rev r`, register the connection, and only then stream
   `rev > r` (Codex initializes a connection before registering it for
   broadcasts[^1]); or subscribe-and-buffer, snapshot at `r`, and discard
   buffered events with `rev ≤ r`. The classic bug is snapshot-then-subscribe
   with **no revision filter**: an event landing in the window is invisible
   forever[^2].
2. **`epoch` + `revision` on every state-bearing message.** `epoch` is a fresh
   id per process — a restart invalidates every client cache, because revision
   numbers are meaningless across epochs. `revision` is a strictly monotonic
   `u64` per committed transition. Task output keeps its own per-task sequence,
   tied to the global counter only inside snapshots
   (`task { status_rev, next_output_seq }`)[^1].
3. **The counter is the only truth (client rule).** Accept `r′ > r`; any
   `r′ ≤ r` means something was missed — re-snapshot. Silent staleness is the
   failure mode the whole scheme exists to prevent.
4. **Gap detection is both sides.** Sender: state never rides a lossy queue —
   close the connection on overflow. Client: revision jumps plus a periodic rev
   heartbeat for the silent "missed the final event" case (Zed runs keepalives
   for the same class of problem[^3]).
5. **Refuse `sinceRevision` replay** unless a real retained log exists.
   Half-replay from a lossy ring silently skips evicted lower revisions — the
   gap becomes invisible, which is worse than an honest error (inference; run's
   most non-obvious rule)[^2].
6. **Never serialize under the state lock.** Build an immutable snapshot
   (`ArcSwap<Projection>`, clone) and serialize outside the lock.

## What must still be versioned (even though nothing replays)

Version: the projection, each task's lifecycle state, each task's output cursor,
pending approvals — everything a reconnecting client needs to heal from a
snapshot instead of from a notification it missed. Do not version: raw output
bytes, progress percentages, who-said-what.

No prior system hands you this shape: LSP versions documents and answers
`ContentModified` rather than replaying[^4]; Jupyter has message ids but no
projection revision[^5]. It is yours to build.

## Related

- [[session-core-authority-hybrid]] — the revision counter is the hybrid's price
  of admission
- [[per-connection-queue-backpressure]] — drop-and-mark-stale is what triggers a
  re-snapshot
- [[session-core-rust-architecture]] — full synthesis with citation checks
- [[openai-codex-app-server-architecture]] — connection registration and
  per-process sequence precedent

## References

[^1]: OpenAI, `codex-rs/app-server-transport` (connection init ordering) and
    `exec-server` (per-process `next_seq`). <https://github.com/openai/codex>

[^2]: Synthesis of run 2026-12-28,
    `projects/session-core/session-core-rust-architecture.md`.

[^3]: Zed Industries, `crates/rpc` keepalive (reported from a local checkout;
    not re-verified). <https://github.com/zed-industries/zed>

[^4]: LSP 3.17 specification — `ContentModified`.
    <https://microsoft.github.io/language-server-protocol/specifications/lsp/3.17/specification/>

[^5]: Project Jupyter, *Kernel Messaging*.
    <https://jupyter-client.readthedocs.io/en/stable/messaging.html>

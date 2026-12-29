---
status: growing
tags: [research]
updated: 2026-12-29
---

# Fan-out is enqueue; the drop policy is per message class

> TL;DR: a server pushing to N uneven consumers must never await a socket write
> from its actor — every outbound message goes into a per-connection bounded
> queue drained by its own writer task — and the drop policy is chosen per
> message class, not globally.

## The actor rule

One core, clients consuming at wildly different speeds: a fast CLI, a GUI
mid-repaint, an agent blocked on a model call. If the actor `.await`s a client's
socket write, one stalled reader head-of-line-blocks every other client *and*
task supervision[^1] [^2]. So: per-connection `mpsc` queue + dedicated writer
task; the router `try_send`s and never blocks. Codex names this
`QueuedOutgoingMessage` with `CHANNEL_CAPACITY = 128` and answers inbound
overload as JSON-RPC `-32001` "Server overloaded; retry later."[^1]

## The per-class policy table

The single most useful output of the run it came from[^3]: different message
classes have different loss semantics, so one global drop policy is always wrong
somewhere.

  | Class                          | Policy                                                                  | Precedent                                                     |
  | ---                            | ---                                                                     | ---                                                           |
  | Replies                        | Never dropped; reserved capacity; on close, fail every pending callback | Codex[^1]; Zed fails pending channels on close[^4]            |
  | Control (approvals, terminals) | Reliable, bounded; replay pending items to eligible reconnects          | Codex replays pending approvals[^1]                           |
  | Projected state                | Latest-value (`watch`-style) + revision — coalescing is *correct*       | tmux, where the screen *is* the state[^5]                     |
  | Task output                    | Bounded, seq-addressable ring; wire delivery lossy; catch-up by cursor  | Codex exec-server `next_seq` / `ReadParams { after_seq }`[^6] |
  | Ephemeral hints                | Drop or coalesce                                                        | tokio-console drops observers that fall too far behind[^4]    |

## The policy that fits "current state only"

**Drop-and-mark-stale with forced re-snapshot.** This is exactly what
`tokio::sync::broadcast`'s `RecvError::Lagged` forces on you[^7]; Docker's
`GET /events` re-anchors with `since` rather than replaying[^8]; Jupyter's
PUB/SUB slow-joiner drops were severe enough to need JEP-65[^9]. The ladder:
drop coalescibles, keep transitions; if *transitions alone* overflow, disconnect
that client honestly and fail its pending requests; after any drop, enqueue
`resync_required { revision }` (see [[snapshot-attach-not-event-replay]]).

Two refinements: **bound bytes, not only message counts** — count-only caps let
one huge frame win (inference from the run). And a lossy protocol wire does not
have to lose data: spool full task output to a core-owned file and stream only a
tail, so the wire is never the authoritative copy (design addition from the
run).

Numbers are starting points, not truths: Codex 128[^1], zellij
`CLIENT_BUFFER_LIMIT = 5000` — whose own source comment says the raise from 50
showed "no noticeable increase in RAM" and there is "no reason beyond that"[^2].
Tune by bytes and measured latency.

## Related

- [[snapshot-attach-not-event-replay]] — where dropped messages are healed
- [[session-core-authority-hybrid]] — why the actor is the single writer
- [[session-core-rust-architecture]] — synthesis, incl. the corrected Codex
  "reserved slots" attribution
- [[openai-codex-app-server-architecture]] — the queue precedent

## References

[^1]: OpenAI, `codex-rs/app-server-transport` (`QueuedOutgoingMessage`,
    `CHANNEL_CAPACITY = 128`, `-32001`). <https://github.com/openai/codex>

[^2]: Zellij, `zellij-server/src/os_input_output.rs`
    (`CLIENT_BUFFER_LIMIT = 5000` and rationale comment).
    <https://github.com/zellij-org/zellij>

[^3]: Synthesis of run 2026-12-28,
    `projects/session-core/session-core-rust-architecture.md`.

[^4]: Zed Industries, `crates/rpc`; tokio-console observer behavior (reported
    from local checkouts; not re-verified).
    <https://github.com/zed-industries/zed>

[^5]: `tmux(1)` manual. <https://man.openbsd.org/tmux.1>

[^6]: OpenAI, `codex-rs/exec-server`. <https://github.com/openai/codex>

[^7]: Tokio, `tokio::sync::broadcast` docs (`RecvError::Lagged`).
    <https://docs.rs/tokio/latest/tokio/sync/broadcast/index.html>

[^8]: Docker Engine API — *Monitor events* with `since` re-anchoring.
    <https://docs.docker.com/reference/api/engine/>

[^9]: JEP-65, *Replace PUB socket with XPUB socket*.
    <https://jupyter.org/enhancement-proposals/65-jupyter-xpub/jupyter-xpub.html>

---
status: evergreen
tags: [research]
updated: 2026-12-29
---

# Authority lives where nondeterminism enters — commands in, revisioned state out

> TL;DR: when a system's nondeterministic effects (child output, exit statuses,
> model calls) all enter through one process, that process is the authority by
> construction — replicate its state through snapshots and revisions instead of
> replicating the log, and only buy a replicated append-only log when offline
> identical replicas or deterministic replay become hard requirements.

## The shape

One authoritative server process, N equal clients that must see each other's
work live. Two candidate models:

  |                          | RPC hybrid (commands in, revisioned state/events out)   | Replicated log (clients as deterministic replicas) |
  | ---                      | ---                                                     | ---                                                |
  | Ordering                 | Authority assigns a `revision` per committed transition | Log position is the order                          |
  | Late joiner              | Snapshot at a revision                                  | Replay from a checkpoint — needs retained history  |
  | Nondeterministic effects | Absorbed at the authority                               | Break "same reducer everywhere"                    |
  | Per-client views         | Routed per connection                                   | Every replica needs the filtering reducer          |
  | Request errors           | Per-connection                                          | Become shared history                              |
  | Cost                     | Hand-build snapshot isolation, revisioning, resync      | Consensus machinery, retention                     |

The verdict from a two-model research run (no dissent): the hybrid[^1]. The
replica model's load-bearing mechanism — replay — requires retaining the full
event history; its hard part — nondeterministic child bytes — cannot be solved
without reinventing the authority anyway. *The authority is where nondeterminism
enters; exactly one process can order those effects* (stated as inference by
both models).

## It is convergent prior art, not a compromise

LSP, neovim msgpack-RPC, Jupyter shell/control/iopub, ACP, and the Codex
app-server all ship the same three message classes — request, response,
notification — plus server-initiated requests[^2] [^3] [^4] [^5] [^1].

## Where the hybrid breaks (the four rules)

1. **Response ordering is not causality.** Carry the revision in every
   notification *and* every mutating response, or a client applies a delta over
   a base it no longer holds.
2. **Server→client requests are a third direction.** Approvals need
   pending-decision state in the projection plus a resolution/withdrawal
   broadcast, or two clients answer the same prompt (ACP assumes one client per
   session[^5]).
3. **Capability filtering routes per connection**, never inside the reducer.
4. **Two order domains:** a global revision for state and a per-task output
   sequence are different counters, tied only inside snapshots (Codex
   exec-server keeps a separate per-process `next_seq`)[^6].

## Flip condition

Move to the log only if: clients must keep identical materialized state while
offline and reconcile later, or deterministic replay is required for audit.
Otherwise — per the run — *"don't buy the log now as insurance"*; the hybrid is
strictly cheaper and every named system ships it.

## Related

- [[session-core-rust-architecture]] — the run that produced this verdict
- [[snapshot-attach-not-event-replay]] — the healing protocol the revision
  exists to enable
- [[capability-flags-not-version-negotiation]] — how per-client views stay out
  of the reducer
- [[openai-codex-app-server-architecture]] — the densest example system

## References

[^1]: Synthesis of run 2026-12-28 (two models, one frozen prompt),
    `projects/session-core/session-core-rust-architecture.md`.

[^2]: Microsoft, *Language Server Protocol Specification 3.17*.
    <https://microsoft.github.io/language-server-protocol/specifications/lsp/3.17/specification/>

[^3]: Neovim, `api.txt` / msgpack-RPC. <https://neovim.io/doc/user/api.html>

[^4]: Project Jupyter, *Kernel Messaging*.
    <https://jupyter-client.readthedocs.io/en/stable/messaging.html>

[^5]: Agent Client Protocol Rust SDK — `session/request_permission`, capability
    flags. <https://github.com/agentclientprotocol/rust-sdk>

[^6]: OpenAI, `codex-rs/exec-server` (`next_seq`, `ReadParams { after_seq }`).
    <https://github.com/openai/codex>

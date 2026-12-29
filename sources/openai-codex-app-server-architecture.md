---
status: growing
tags: [tooling, research]
updated: 2026-12-29
---

# OpenAI Codex app-server architecture (codex-rs)

> TL;DR: the `codex-rs` workspace is the closest production prior art to a local
> multi-client session core — one agent engine fronted by CLI, TUI, IDE plugins,
> and programmatic clients over JSON-RPC, with the protocol, transport, and
> subprocess-supervision concerns already split into named crates and types.

- Author: OpenAI
- Kind: repo
- Canonical URL: <https://github.com/openai/codex>
- Accessed: 2026-12-29 (local shallow checkout; constants spot-checked)

## Summary (their claims, their framing)

One core agent engine serves many frontends over one protocol. The claims
verified against the tree[^1]:

  | Area                   | Mechanism                                                                                                                                                                                             |
  | ---                    | ---                                                                                                                                                                                                   |
  | Crate split            | `app-server-protocol` (wire types) / `app-server-transport` / `app-server-` `client` — protocol and transport are separate leaves[^1]                                                                 |
  | Message classes        | `OutgoingMessage = Request \| Notification \| Response \| Error` — server-initiated requests included[^1]                                                                                             |
  | Fan-out                | `QueuedOutgoingMessage`: one bounded queue per connection, capacity `CHANNEL_CAPACITY = 128`; overload answered as JSON-RPC `-32001` "Server overloaded; retry later."[^1]                            |
  | Backpressure nuance    | `sender.reserve().await` used for **account notifications specifically** — per-class capacity waiting, not reserved reply slots[^2]                                                                   |
  | Attach-or-start        | `app-server-startup.lock` held via `try_lock` (`WouldBlock` → 10 ms retry); identity recheck; removes only its own rendezvous symlink[^1]                                                             |
  | Connection origins     | `ConnectionOrigin` distinguishes stdio vs socket; `--listen stdio` vs `unix://`[^1]                                                                                                                   |
  | Approvals              | Pending approvals are replayed to eligible reconnecting connections; capability-gated at `initialize`[^1]                                                                                             |
  | Crash visibility       | `RecoverySnapshot`, `daemon_recovery_file_path`, `InterruptedTurn` — explain interrupted work without a durability system[^1]                                                                         |
  | Subprocess supervision | `exec-server`: "a small JSON-RPC server for spawning and controlling subprocesses"; per-process `next_seq`, `ReadParams { after_seq }` — seq-addressable output with cursor catch-up and eviction[^3] |
  | Process groups         | `utils/pty`: `process_group(0)`, `setsid`, `set_parent_death_signal`, TERM-then-kill ladder[^4]                                                                                                       |
  | Socket hygiene         | Parent-dir ownership and sticky-bit verification on the listening socket[^1]                                                                                                                          |

## My take (my claims, linked to my notes)

Codex names every concept the session-core design needs, which is why it is the
most-cited source in [[session-core-rust-architecture]]: the queue, the overload
error, the election lock, the interruption record, and the seq-addressed output
ring all map 1:1 onto [[per-connection-queue-backpressure]],
[[daemon-attach-or-start-handshake]], [[child-process-kill-semantics]], and
[[snapshot-attach-not-event-replay]]. Two cautions from the synthesis's citation
check: the "reserved capacity for replies" reading of `reserve()` is
**contradicted** (it is account notifications only[^2]), and Codex is a
single-source rule risk — rules resting only on Codex were flagged as such.

## References

[^1]: OpenAI, `codex-rs/app-server-transport`, `app-server-protocol`,
    `app-server` — constants and types as listed; verified against a local
    checkout 2026-12-29. <https://github.com/openai/codex>

[^2]: OpenAI, `codex-rs/app-server/src/account_notifications.rs` —
    `sender.reserve().await` for account notifications only. Read locally
    2026-12-29. <https://github.com/openai/codex>

[^3]: OpenAI, `codex-rs/exec-server` — README and `local_process.rs`
    (`next_seq`, `ReadParams { after_seq }`). Verified locally 2026-12-29.
    <https://github.com/openai/codex>

[^4]: OpenAI, `codex-rs/utils/pty/child_command.rs`. Verified locally
    2026-12-29. <https://github.com/openai/codex>

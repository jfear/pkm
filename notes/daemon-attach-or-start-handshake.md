---
status: growing
tags: [research]
updated: 2026-12-29
---

# Election and rendezvous must be different objects

> TL;DR: an attach-or-start handshake needs a lock you *hold* (the kernel
> releases it on any death) to pick who starts, and a socket you *bind* to say
> where to connect — one file doing both jobs is where stale-state split-brain
> lives, and a wedged server is *unhealthy*, never *absent*.

## The problem

Session == process, so every client invocation must decide: attach to a live
core, or start one. Two clients racing that decision, and a crash that leaves a
socket file behind, are the two failure modes.

```text
  client                                would-be core
    │ probe: connect + initialize        │
    ├──── timeout / ECONNREFUSED? ───────►│
    │   ENOENT, ECONNREFUSED → absent     │ try_lock election lock
    │   EACCES               → perms      │  held → back off, re-probe
    │   timeout/protocol     → UNHEALTHY  │  won  → clean stale endpoint
    │   never unlink, spawn, or kill      │  bind 0600 socket in 0700 dir
    ◄─────────────────────────────────────┤ serve; on exit unlink, drop lock
```

## The rules

1. **Separate the primitives.** Election = a held lock (`File::lock` /
   `try_lock` — advisory locks are released by the kernel when the descriptor
   closes, i.e. on *any* death)[^1]. Rendezvous = the bound socket. A PID file
   or socket file asked to do both is the bug.
2. **Probe = connect + `initialize`, not connect.** A wedged server accepts
   connections but never replies — zellij sends `ConnStatus` and waits 5 s on
   the receive for exactly this reason[^2].
3. **Classify, don't assume.** `ENOENT`/`ECONNREFUSED` → absent, may start.
   `EACCES` → permissions; never "fix" it by deleting the path. Timeout or
   protocol error → **unhealthy, not absent**: do not unlink, do not spawn a
   second core, do not kill a PID (auto-killing on probe timeout destroys live
   sessions or kills reused PIDs)[^3].
4. **Stale cleanup happens only under the held lock**, by the future core —
   never by a client racing it; and never delete a lock file whose inode is
   held[^3].
5. **Permissions anyway.** `/tmp` is shared even on a single-user machine:
   `0700` parent dir, `0600` socket, peer-credential check on accept; mind the
   ~108-byte `sockaddr_un` path limit[^4] [^2].

## What real daemons do

  | Daemon           | Mechanism                                                                                                                      | Source    |
  | ---              | ---                                                                                                                            | ---       |
  | Codex app-server | `app-server-startup.lock`, `try_lock` → `WouldBlock` retry at 10 ms, identity recheck, removes only its own rendezvous symlink | [^4]      |
  | Turborepo        | forked `pidlock`: PID file **plus** `get_owner()`/`process_exists()` liveness, then remove stale socket, bind `0600`           | [^5]      |
  | zellij           | `ConnStatus` probe, 5 s timeout, `remove_file` only on `ConnectionRefused`, launch detached                                    | [^2]      |
  | tmux / Docker    | one server, well-known socket in a per-uid dir (tmux requires it not world-readable)                                           | [^6] [^7] |

**systemd socket activation** (`Accept=no`, `LISTEN_FDS`/`LISTEN_PID`)
eliminates the race and the cleanup entirely, but is Linux-only — adopt later if
Linux-only polish matters[^8].

## Related

- [[child-process-kill-semantics]] — killing a PID is the same wrong reflex,
  over there
- [[session-core-rust-architecture]] — synthesis; source note
  [[openai-codex-app-server-architecture]]
- [[in-process-transport-test-seam]] — the handshake deserves a
  two-clients-on-cold-socket test

## References

[^1]: Rust std, `std::fs::File::lock` / `try_lock` — advisory locks released
    when the descriptor closes.
    <https://doc.rust-lang.org/std/fs/struct.File.html>

[^2]: Zellij, `zellij-utils/src/sessions.rs` — `ConnStatus` probe, 5 s recv
    timeout, `remove_file` on `ConnectionRefused` only. Verified against a local
    checkout 2026-12-29. <https://github.com/zellij-org/zellij>

[^3]: Synthesis of run 2026-12-28,
    `projects/session-core/session-core-rust-architecture.md`.

[^4]: OpenAI, `codex-rs/app-server-transport` — startup lock, identity recheck,
    parent-dir ownership and sticky-bit verification.
    <https://github.com/openai/codex>

[^5]: Vercel, `turbo`, `crates/pidlock` (`get_owner()`, `process_exists()`) and
    daemon endpoint handling. <https://github.com/vercel/turbo>

[^6]: `tmux(1)` manual. <https://man.openbsd.org/tmux.1>

[^7]: Docker Engine API reference — daemon socket.
    <https://docs.docker.com/reference/api/engine/>

[^8]: systemd, `systemd.socket(5)`.
    <https://www.freedesktop.org/software/systemd/man/latest/systemd.socket.html>

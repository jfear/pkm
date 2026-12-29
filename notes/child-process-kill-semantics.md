---
status: growing
tags: [research]
updated: 2026-12-29
---

# Aborting an await is not killing a process

> TL;DR: cancelling a future that waits on a child stops the *polling*, not the
> child — real cancellation of a subprocess tree is `kill(-pgid, SIGTERM)` →
> bounded grace → `SIGKILL`, plus exactly one `wait()` to reap the exit status.

## The three things people conflate

  | You do this                                                      | This dies                                                         | Evidence                                                                                                            |
  | ---                                                              | ---                                                               | ---                                                                                                                 |
  | `AbortHandle::abort()`, drop the future, time out `child.wait()` | Only the polling future — **the process keeps running**           | tokio: "a spawned process will, by default, continue to execute even after the `Child` handle has been dropped"[^1] |
  | `Child::kill` / `start_kill`                                     | The **direct child only**, by SIGKILL — and a zombie until reaped | tokio docs require `wait()`/`try_wait()`[^1]                                                                        |
  | `kill(-pgid, SIGTERM)` → bounded grace → `SIGKILL`               | The whole tree — the only correct answer                          | Codex `utils/pty`[^2]; Turborepo job objects[^3]                                                                    |

So: spawn with `process_group(0)` (or `setsid`; Windows: job objects), escalate
TERM→grace→KILL against the **group**, and make exactly one waiter own `wait()`,
capturing `ExitStatus` once (`OnceLock`/watch) so killed children never become
zombies and the status is never lost or double-read.

## Who owns the timer

A **per-task supervisor**, never the request handler and never per-client. The
handler records `Cancelling` and returns; the supervisor runs the ladder in a
`select!` over cancel signal / child exit / grace timer. Progress and terminal
states go out as notifications to *every* connection, not replies to whoever
spawned the task[^4].

## Pipes before exits

Take stdout/stderr handles immediately and pump both concurrently; never
`wait()` before EOF or a child that writes more than the pipe buffer blocks
forever in `write()` and never exits[^1].

## Lifetime rules

- **Disconnect never cancels.** The task belongs to the session, not the
  connection — tmux panes persist after detach[^5]; Codex and Turborepo own
  children core-side[^6] [^3]. A late client learns results via
  `task/result { id }`.
- **Core exit:** orderly shutdown runs the same ladder under a bounded deadline.
  Under `SIGKILL` no code runs, so the record of interrupted work must be
  written **at spawn and cleared at terminal state** — leftovers are then
  provably "interrupted" (a write-at-shutdown marker is skipped).
- **`PR_SET_PDEATHSIG` is per-child** and does not cover descendants that
  escaped the group. "Tasks die with the core" is a policy you implement
  (process group + job object / cgroup scope), not an OS gift. Codex also flags
  the pgid-reuse hazard; `pidfd` is the chase item[^2].

## Related

- [[session-core-rust-architecture]] — the run that produced these rules
- [[daemon-attach-or-start-handshake]] — killing PIDs is also the wrong recovery
  move there
- [[per-connection-queue-backpressure]] — how task output streams without
  blocking the supervisor
- [[openai-codex-app-server-architecture]] — `exec-server` and `utils/pty` as
  production supervision

## References

[^1]: Tokio, `tokio::process::Child` docs — no kill on drop; `start_kill` is
    SIGKILL with zombie caveat; `wait()` closes stdin to avoid the full-pipe
    deadlock. <https://docs.rs/tokio/latest/tokio/process/struct.Child.html>

[^2]: OpenAI, `codex-rs/utils/pty/child_command.rs` — `process_group(0)`,
    `setsid`, `set_parent_death_signal`, TERM-then-kill ladder. Verified against
    a local checkout 2026-12-29. <https://github.com/openai/codex>

[^3]: Vercel, `turbo` — `turborepo-process` job objects / process scopes.
    <https://github.com/vercel/turbo>

[^4]: Synthesis of run 2026-12-28,
    `projects/session-core/session-core-rust-architecture.md`.

[^5]: `tmux(1)` manual — panes keep running after the client detaches.
    <https://man.openbsd.org/tmux.1>

[^6]: OpenAI, `codex-rs/exec-server`. <https://github.com/openai/codex>

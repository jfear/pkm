---
status: growing
tags: [research]
updated: 2026-12-29
---

# Single-writer session core: commands in, revisioned state out

> TL;DR: A Rust "session core" that owns all state, serves GUI/CLI/agent clients
> as equal peers, and supervises hour-long child processes wants RPC with
> commands in and revisioned state out — *not* a replicated log — and the whole
> design follows one principle: the core never waits on a client and never waits
> on a child.

Research run 2026-12-28, one frozen prompt answered independently by two models
(DeepSeek, Qwen), merged by a synthesizer with citation spot-checks. Model
attribution is kept inline below. **Confidence caveat:** both models read the
same reference checkouts, so their convergence is partly shared-source bias; the
load-bearing claims were re-verified against code and specs[^1] [^4] [^11].

## The shape being designed (givens)

  | Topic              | Decision                                                                                       |
  | ---                | ---                                                                                            |
  | Session ↔ process  | One process, one session. No registry, no multi-tenancy.                                       |
  | Late joiner        | Current projection + task list only. No transcript; live events are ephemeral.                 |
  | Client locality    | All clients local: Unix domain sockets / stdio. No auth, TLS, or network.                      |
  | Task execution     | Long tasks (minutes–~1 hour) are separate **child processes**, not in-core tasks.              |
  | Crash fate         | In-flight tasks die with the core; no durability — but interrupted work must be *explainable*. |
  | Runtime / delivery | tokio; a multi-crate Rust workspace.                                                           |

```text
   GUI ──┐                     ┌── task A (child process, ~1 h)
   CLI ──┼── UDS, one protocol ├── task B (child process)
 agent ──┘        │            └── task C (child process)
                  ▼
        ┌───────────────────┐     one writer task + bounded queue
        │   session core    │ ──► per connection; the actor never
        │ single writer /   │     awaits a socket write
        │ authority +       │
        │ task supervisors  │ ──► spawn into process groups;
        └───────────────────┘     TERM → grace → KILL; reap exactly once
```

## 1. Authority model — RPC, not a replicated log

**Verdict (both models, no dissent): the hybrid — commands in, revisioned
state/events out, one authoritative process.** The dominating tradeoff is
nondeterminism: child stdout, exit status, and model calls all enter through
*one* process, which is therefore the authority by construction; a shared log
does not remove it, it only adds replicas that must agree with it (Qwen: *"the
authority is where nondeterminism enters"*). The load-bearing mechanism of the
replica model — replay from session start — *is* a transcript, which the givens
forbid[^8].

The hybrid is convergent prior art, not a compromise invented here: LSP, neovim
msgpack-RPC, Jupyter shell/control/iopub, ACP, and Codex app-server all ship
exactly three message classes (request, response, notification) plus
server-initiated requests[^6] [^7] [^8] [^13] [^1].

What the replica log would give, and why it does not pay: deterministic
replay/audit is forbidden by the no-transcript decision; optimistic local
execution is moot when all clients are local (if the core dies, everything dies)
(Qwen named this, then rejected it; DeepSeek never named it); effects
(spawn/kill/signals) can never live in a replicated reducer; and errors as log
entries would make per-connection request errors shared history.

**Where the hybrid breaks** (both, merged, priority order):

1. **Response ordering is not causality.** Carry `revision` in every
   notification *and* every mutating response, or a client applies a delta over
   a base it no longer holds.
2. **Server→client requests break "commands in, events out."** Approvals are a
   third direction. ACP assumes one client per session[^13]; with N
   interchangeable clients you need pending-decision state in the projection
   **and** an `approval.resolved`/withdrawal broadcast so a second client cannot
   answer twice (both; Qwen's framing sharper).
3. **Per-client views break one-stream-for-everyone.** Capability filtering is
   routed per connection, never applied inside the reducer.
4. **Two order domains.** A global `Revision` for session state and a per-task
   output sequence are different counters; tie them only inside snapshots
   (`task { status_rev, next_output_seq }`), mirroring Codex exec-server's
   per-process `next_seq`[^2].

**Flip condition** (both): buy the log only if clients must keep identical
materialized state offline and reconcile, or deterministic replay becomes an
audit requirement. Qwen: *"Don't buy the log now as insurance."* The cost of the
hybrid, written down: snapshot isolation, revisioning, per-client routing, and
resync are yours to hand-build.

Detail: [[session-core-authority-hybrid]].

## 2. Transport and framing

- **One UDS listener, one connection per client, identical framing everywhere**;
  stdio only as the embedded single-client mode. Used by neovim `--embed`,
  rust-analyzer, Codex `--listen stdio` vs `unix://`, zellij, tmux, Docker's
  socket[^7] [^22] [^1] [^4] [^15] [^16]. stdio glues the core's lifetime to one
  client.
- **One writer task per connection draining one bounded queue carrying every
  outbound class** (replies, notifications, server requests, snapshots)[^1]
  [^22].
- **Correlate by request id; responses may go out of order.** Ordering is a
  property of state (`revision`), not of replies[^6] [^7]. Mutating commands
  must never be auto-retried — use a client-supplied idempotency key
  (inference).
- **NDJSON with a hard maximum line size** as the minimum human-inspectable
  framing. Precedent caps: ACP 64 MiB, rmcp 16 MiB[^13] [^14]; pick 8–16 MiB and
  state it. The inspectability test (Qwen):
  `socat - UNIX-CONNECT:<path> | jq -c` must work against the live socket.
- `Content-Length` framing only when payloads get large (LSP)[^6]; binary
  framing (protobuf/msgpack) only for cross-language schemas — unjustified at v0
  and it costs `jq`-inspectability[^4] [^7].

**"Just use jsonrpsee" fails, verified:** `jsonrpsee-server` supports HTTP and
WebSocket transports only[^10]. An all-local core is `tokio::net::UnixListener`
(or `interprocess`) + `tokio_util::codec` + `serde_json` — roughly 200 lines
(DeepSeek; both reached this). Capability flags belong in `session/initialize`,
as Codex and ACP do[^1] [^13] — that is *not* version negotiation; see
[[capability-flags-not-version-negotiation]].

## 3. Fan-out and backpressure

**The rule: fan-out is enqueue, never a write.** The actor must not `.await` a
socket — one GUI mid-repaint would head-of-line-block every other client *and*
task supervision. Per-connection `mpsc` + dedicated writer task; `try_send` from
the router[^1] [^4].

**The slow-consumer policy is per message class, not global** — the single most
useful finding of the run (DeepSeek's table):

  | Class                          | Policy                                                                  | Prior art                                  |
  | ---                            | ---                                                                     | ---                                        |
  | Replies                        | Never dropped; reserved capacity; on close, fail every pending callback | Codex[^1], Zed[^21]                        |
  | Control (approvals, terminals) | Reliable bounded; replay pending approvals to eligible reconnects       | Codex[^1]                                  |
  | Projected state                | Latest-value (`watch`) + revision — coalescing is correct               | tmux, where the screen *is* the state[^15] |
  | Task output                    | Bounded seq-addressable ring; wire delivery lossy; catch-up by cursor   | Codex exec-server `next_seq`[^2]           |
  | Ephemeral hints                | Drop or coalesce                                                        | tokio-console drops laggard observers[^21] |

For a "current state only" design the fit is **drop-and-mark-stale with forced
re-snapshot** — exactly what `tokio::sync::broadcast`'s `RecvError::Lagged`
forces[^12]; Docker re-anchors `GET /events` with `since` rather than
replaying[^16]; Jupyter's slow-joiner drops required a whole JEP[^9]. Ladder:
drop coalescibles, keep transitions; if transitions alone overflow, disconnect
honestly and fail pending requests; after any drop enqueue
`resync_required { revision }`.

Numbers are starting points, not truths: Codex `CHANNEL_CAPACITY = 128` with
overload answered as JSON-RPC `-32001`[^1]; zellij `CLIENT_BUFFER_LIMIT = 5000`,
whose source comment says the raise from 50 showed "no noticeable increase in
RAM"[^4]. **Bound bytes, not only message counts** (DeepSeek) — count-only caps
let one huge frame win. Qwen's addition: full task output goes to a **core-owned
spool file** and only a tail rides the wire, so lost frames never lose
authoritative data. Detail: [[per-connection-queue-backpressure]].

## 4. Coherent snapshot on attach

**Snapshot and subscription registration must be one serialized step.** Two safe
variants survive: (a) actor turn — read projection at `rev`, register
connection, enqueue snapshot, then stream `rev > snapshot.rev` (DeepSeek; Codex
initializes before registering for broadcasts[^1]); (b) subscribe-and-buffer,
snapshot at `rev r`, discard buffered `rev ≤ r` (Qwen). **Unresolved which to
implement** — both correct given one serialized ordering source. The classic bug
both name is snapshot-then-subscribe with no revision filter: an event landing
in the window is invisible forever.

**`epoch` + `revision` on every state-bearing message:** `epoch` is a fresh id
per core process (a restart invalidates every client cache), `revision` a
strictly monotonic `u64` per committed transition; task output keeps its own
per-task sequence[^2]. No prior system ships this shape (LSP versions documents
and answers `ContentModified`[^6]; Jupyter has message ids but no projection
revision[^8]) — it is yours to build. **Client rule (Qwen): accept `r′ > r`; any
`r′ ≤ r` means you missed something — re-snapshot.**

Version what clients need to heal: the projection, each task's lifecycle state,
each task's output cursor, pending approvals. Do not version raw output bytes or
progress percentages. **Gap detection is both sides:** sender-side, state never
rides a lossy queue (close on overflow[^1] [^4]); client-side, revision jumps
plus a periodic `session/rev` heartbeat for the silent missed-final-event case
(DeepSeek; Zed keepalives[^21]). **Refuse `sinceRevision` replay** unless a real
retained log exists — a lossy ring silently skips evicted revisions (DeepSeek;
inference, and the run's most non-obvious rule). Never hold the state lock
across serialization: build an immutable `ArcSwap<Projection>` and serialize
outside it (Qwen). Detail: [[snapshot-attach-not-event-replay]].

## 5. Supervising subprocess tasks

**Kill semantics — the distinction that matters most** (both; this is the most
likely way a reader gets cancellation wrong):

  | You abort                                                       | What actually dies                                                | Evidence                                         |
  | ---                                                             | ---                                                               | ---                                              |
  | The core's `await`: `AbortHandle`, dropped future, wait-timeout | Nothing but the polling future — **the process keeps running**    | tokio: dropping `Child` does not kill[^11]       |
  | `Child::kill` / `start_kill`                                    | The **direct child only**, by SIGKILL, plus a zombie until reaped | tokio docs[^11]                                  |
  | Group signal `kill(-pgid, SIGTERM)` → bounded grace → `SIGKILL` | The whole tree — the only correct answer                          | Codex `utils/pty`[^3], Turborepo job objects[^5] |

Consensus rules: task API `spawn` (idempotent client key), `list`, `status`,
`cancel` (idempotent, returns immediately), `result`, `output` (cursor-based);
progress and **terminal states are notifications to every connection**, not
replies to the spawner. A **per-task supervisor** (never the request handler,
never per-client) owns the escalation ladder in a `select!` over cancel /
child-exit / grace timer. Exactly one waiter owns `wait()`; capture `ExitStatus`
once. Pump stdout/stderr concurrently and take them immediately — never `wait()`
before EOF, or a full pipe deadlocks the child[^11]. **Disconnect never
cancels:** the task belongs to the session (tmux panes persist after
detach[^15]; Codex and Turborepo own children core-side[^1] [^5]); a late client
learns results via `task/result { id }`. Detail:
[[child-process-kill-semantics]].

**Core exit:** orderly exit runs the same ladder under a bounded deadline; under
SIGKILL no code runs, so **the record of interrupted work must already exist**.
The run's main behavioral disagreement: when a task needs an approval and no
capable client is attached, DeepSeek argued fail-closed (citing Codex's
no-eligible-connection behavior[^1]); Qwen argued *block visibly* —
`pending_decision` in the projection with an opt-in deadline, because silent
failure is the wrong answer. Synthesis (inference): **park with a deadline *and*
surface it in the projection, defaulting to fail-closed on expiry, announcing
`no_approver` as the terminal reason.** This stays an open question — see
[[session-core]].

**Crash visibility:** record interrupted work **at spawn, clear at terminal
state** (Qwen) — a write-at-shutdown marker is skipped by SIGKILL. Never resume;
only explain. `PR_SET_PDEATHSIG` is per-child and does not cover escaped
descendants — "tasks die with the core" is a policy you implement (process
group, job object, or cgroup scope), not an OS gift (DeepSeek, verified against
code[^3]).

## 6. Rust workspace decomposition

Both converged on the same seven boundaries under different names — good
evidence the shape is right, weak evidence the names are:

  | Crate          | Owns                                                                                                                            |
  | ---            | ---                                                                                                                             |
  | `protocol`     | Wire types: request/response/notification, `RequestId`, `Epoch`, `Revision`, `TaskId`, errors — serde only, **no tokio, no OS** |
  | `transport`    | Codec, connect/accept, per-connection writer task + queue, `ConnectionOrigin { Stdio, Uds, InProcess }`                         |
  | `client`       | attach-or-start, pending map `HashMap<Id, oneshot>`, `request<R>`, `subscribe()`                                                |
  | `core`         | actor loop, projection (`ArcSwap`), revision/epoch, router to connection queues                                                 |
  | `tasks`        | one supervisor per child: pgid spawn, pumps, escalation ladder, reaping, recovery record                                        |
  | `daemon` (lib) | lock, stale-endpoint cleanup, probe — shared so client and core cannot drift (DeepSeek; Qwen folds it into `client`)            |
  | binaries       | `daemon`, `cli`, GUI — composition roots only                                                                                   |

**Boundaries follow authority, not interfaces** (DeepSeek): one protocol leaf,
one engine crate only the server links, one client crate that can never reach
the engine — mirroring rust-analyzer's layering[^22] and Codex's
`app-server-protocol` / `-transport` / `-client` split[^1]. Enforce the leaf
**mechanically**: a CI `cargo tree` guard, not convention (DeepSeek). Thin
binaries — *"a GUI feature the CLI cannot do is a core gap by definition"*
(Qwen, via git plumbing/porcelain[^19]). Test seam: an in-process transport
whose "socket" is `tokio::io::duplex()` — real codec, real framing, real
backpressure[^1] [^21] [^22] — **plus** a fake task backend behind a port trait
(DeepSeek's seam; Qwen's `core`→`tasks` dependency is worse). Detail:
[[in-process-transport-test-seam]].

## 7. Single instance and the attach-or-start handshake

**The election primitive and the rendezvous primitive must be different
objects.** A lock you *hold* (the kernel releases it on any death) picks who
starts; a socket you *bind* says where to connect[^17]. A socket file or PID
file doing both jobs is where stale-state bugs live.

Client algorithm (merged): probe = **connect + `initialize`** with a short
timeout — a bare connect is not liveness (zellij waits 5 s on the receive
because *"a wedged server accepts connections but never replies"*)[^4]. Classify
errors: `ENOENT`/`ECONNREFUSED` → absent, may start; `EACCES` → permissions,
never "fix" by deleting; timeout → **unhealthy, not absent**: do not unlink,
spawn, or kill. Would-start → `try_lock` the election lock, back off and retry
if held (Codex retries at 10 ms[^1]). The lock holder binds a `0600` socket in a
`0700` directory; stale-endpoint cleanup happens **only under the held lock**,
by the future core — never by a client[^5]. Detail:
[[daemon-attach-or-start-handshake]].

What real daemons do: Codex `app-server-startup.lock` + identity recheck and
removes only its own rendezvous symlink[^1]; Turborepo's forked `pidlock` adds a
`process_exists()` liveness check to the PID file[^5]; zellij probes
`ConnStatus` and removes the socket only on `ConnectionRefused`[^4]. **systemd
socket activation** (`Accept=no`, `LISTEN_FDS`) eliminates the race entirely but
is Linux-only; DeepSeek: adopt later if Linux-only polish matters; Qwen: wrong
for on-demand user sessions (unsourced, same direction)[^18]. Socket hygiene on
a "single-user" machine (Qwen, correcting a real preconception): `/tmp` is
shared — `0700` dir, `0600` socket, peer-credential check on accept; mind the
~108-byte `sockaddr_un` path limit[^1] [^5] [^4].

## Corrections: plausible designs that break

The highest-value section of the run (24 merged; who named it in parens):

1. **Poll instead of push** — a poll-only client cannot show another client's
   work live (both).
2. **Multiplex every client through the core's stdio** — stdio belongs to the
   launcher; one slow reader stalls all (both).
3. **The replicated log for this shape** — replay is a retained transcript;
   nondeterministic child bytes break identical reducers (both).
4. **"Just use jsonrpsee"** — HTTP/WebSocket only[^10] (both).
5. **Broadcast by awaiting each client's socket write** — one blocked GUI stalls
   the actor and task supervision (both).
6. **One drop policy for all message classes** — drop-oldest silently deletes
   approvals and terminal states (both).
7. **The connection owns the task** — disconnect deletes an hour of work (both).
8. **`AbortHandle`/`Child::kill` as "kill the task"** — only a group
   TERM→grace→KILL kills a tree[^11] (both).
9. **`socket.exists()` or a PID file as liveness; clients delete stale files** —
   reused PIDs and unlink races give split-brain (both).
10. **"In-flight tasks die with the core" is free** — `PR_SET_PDEATHSIG` is
    per-child; escaped descendants survive (DeepSeek).
11. **Snapshot then subscribe as two steps** — the window is a permanent blind
    spot (both).
12. **Trust arrival order or timestamps; skip epoch/revision** — a missed delta
    and a restarted core both look like a quiet session (both).
13. **Reconnect with `sinceRevision` replay** — impossible without a retained
    log; heal by snapshot only (DeepSeek).
14. **`tokio::spawn` the task inside the core, or await it in the actor** —
    freezes everything for an hour (both).
15. **Read stdout after the child exits** — the pipe fills, the child blocks in
    `write()`, never exits (both).
16. **Unbounded lines / count-only caps** — cap bytes (both).
17. **Prompt whoever is attached; skip capability flags** — the task hangs
    invisibly (both).
18. **An empty task list after a crash is fine** — record that work was
    interrupted, never resume it (both).
19. **Treat the output ring as the result transcript** — the ring is bounded and
    lossy; the result is recorded once (DeepSeek).
20. **A wedged live core is stale — auto-unlink, re-spawn, or kill the PID** —
    destroys a live session; report "unresponsive" (DeepSeek).
21. **"NDJSON can't carry binary, so add protobuf"** — JSON escapes fine; large
    payloads go to a spool, the wire carries a reference (Qwen).
22. **Single-user machine ⇒ no socket permissions** — `/tmp` is shared (Qwen).
23. **The GUI is a privileged client, or the CLI shells out to it** —
    reintroduces tiers through the build graph (Qwen).
24. **Snapshot while holding the mutex across serialization** — blocks the loop
    or serializes torn state (Qwen).

Neither model argued any *given* decision is wrong; two of them (no transcript,
session == process) are precisely what make the rest of the design cheap.

## Agreements and disagreements

Strong agreement on: the hybrid authority model; snapshot + revision (never
replay) for late joiners; one UDS listener with stdio only embedded;
per-connection writer tasks; out-of-order correlated responses; NDJSON with a
line cap; enqueue-only fan-out; per-class drop policy healed by re-snapshot;
seq-addressable lossy task output; disconnect never cancels; abort ≠ kill;
CI-enforced leaf protocol crate; duplex test seam; election vs rendezvous;
capability flags not version negotiation. One claim both made without a source
(labelled inference in both): nondeterministic child output forces single
authority.

Genuine disagreements and verdicts: interrupted-work record — Qwen wins (record
at spawn; SIGKILL proof). Gap detection — DeepSeek wins (both sides, not
client-only). Task-backend seam — DeepSeek wins (port trait). Split sockets per
stream — Qwen named and declined them with a reason (Jupyter's five-socket split
is the alternative design[^8] [^9]). Output durability: in-memory seq ring vs
core-owned spool file — complementary. systemd activation — DeepSeek's sourced
"adopt later" over Qwen's unsourced dismissal[^18]. **Unresolved:**
snapshot-vs-subscribe ordering, and the approval-with-no-approver policy
(combined recommendation in §5).

## Citation check outcome

Spot-checked 2026-12-29 against local checkouts and live docs: zellij's buffer
limit and probe timeout, Codex's `CHANNEL_CAPACITY`/`-32001`/startup lock,
exec-server `after_seq`, ACP 64 MiB and rmcp 16 MiB caps, JEP-65, jsonrpsee
docs, and the tokio `Child` semantics all **verified**[^4] [^1] [^2] [^13] [^14]
[^9] [^10] [^11]. One DeepSeek claim **partly contradicted**: Codex "reserves
capacity so progress can't consume reply slots" — `reserve()` is used for
account notifications only[^20]; keep the design rule, drop the attribution. Zed
and rust-analyzer internals were reported from local checkouts but **not
re-verified**[^21] [^22] — verify before citing them in durable claims.

## Open questions and next steps

- [ ] Resolve **approval with no capable approver** deliberately: one page on
  the pending-decision state machine (states, who may answer, withdrawal,
  deadline, what a late joiner sees).
- [ ] Decide snapshot-vs-subscribe ordering (variant (a) vs (b) above).
- [ ] Write the three tests the run exposed: task-finish event enqueued during
  snapshot registration; `since=rev` against a ring that evicted that seq;
  two clients racing attach-or-start on a cold socket.
- [ ] Pin starting numbers (queue depths in bytes, ring bytes, grace period,
  probe deadlines) and mark them unvalidated.
- [ ] Verify the unverified rows (Zed in-memory connection, rust-analyzer
  attach) before citing them.
- [ ] Decide the `daemon`-as-shared-library question early.

## Related

- [[session-core]] — the project this synthesis answers
- [[session-core-authority-hybrid]] — graduate note: the central verdict
- [[snapshot-attach-not-event-replay]] — graduate note: epoch/revision healing
- [[per-connection-queue-backpressure]] — graduate note: per-class drop policy
- [[child-process-kill-semantics]] — graduate note: abort ≠ kill
- [[daemon-attach-or-start-handshake]] — graduate note: election vs rendezvous
- [[in-process-transport-test-seam]] — graduate note: the duplex seam
- [[capability-flags-not-version-negotiation]] — graduate note: cheap gating
- [[openai-codex-app-server-architecture]] — the most-cited source system
- [[agent-client-protocol]] — message classes and the single-client assumption
- [[rust-gui-framework-tradeoffs]] — the client side of this same design

## References

[^1]: OpenAI, `codex-rs` — `app-server-transport` (`CHANNEL_CAPACITY = 128`,
    `-32001` overload, `app-server-startup.lock`, `ConnectionOrigin`,
    `QueuedOutgoingMessage`), `app-server-protocol`, `app-server` (approval
    replay, `RecoverySnapshot`/`InterruptedTurn`, in-process transport),
    `app-server` initialize capabilities. Verified against a local checkout
    2026-12-29. <https://github.com/openai/codex>

[^2]: OpenAI, `codex-rs/exec-server` — JSON-RPC server for spawning and
    controlling subprocesses; per-process `next_seq`,
    `ReadParams { after_seq }`, retained output and eviction. Verified locally
    2026-12-29. <https://github.com/openai/codex>

[^3]: OpenAI, `codex-rs/utils/pty` — `process_group(0)`, `setsid`,
    `set_parent_death_signal`, TERM-then-kill ladder. Verified locally
    2026-12-29. <https://github.com/openai/codex>

[^4]: Zellij, `zellij-server/src/os_input_output.rs`
    (`CLIENT_BUFFER_LIMIT = 5000` and its rationale comment) and
    `zellij-utils/src/sessions.rs` (`ConnStatus` probe, 5 s recv timeout,
    `remove_file` only on `ConnectionRefused`). Verified locally 2026-12-29.
    <https://github.com/zellij-org/zellij>

[^5]: Vercel, `turbo` — `crates/pidlock` (`get_owner()`, `process_exists()`) and
    `turborepo-daemon` endpoint handling (remove stale socket, bind `0600`, peer
    authorization); `turborepo-process` job objects. Verified locally
    2026-12-29. <https://github.com/vercel/turbo>

[^6]: Microsoft, *Language Server Protocol Specification 3.17 — Base Protocol*
    (Content-Length framing, out-of-order responses, server-initiated requests,
    `ContentModified`).
    <https://microsoft.github.io/language-server-protocol/specifications/lsp/3.17/specification/>

[^7]: Neovim project, *Neovim documentation: `api.txt` / msgpack-RPC* — RPC as
    the only embedded front-end, `--embed` over stdio, responses may be sent in
    reverse order. <https://neovim.io/doc/user/api.html>

[^8]: Project Jupyter, *Jupyter Kernel Messaging* — shell/control/iopub sockets,
    replies matched by `msg_id`, iopub publish/subscribe with no replay.
    <https://jupyter-client.readthedocs.io/en/stable/messaging.html>

[^9]: JEP-65, *Replace PUB socket with XPUB socket* (Accepted 2021-12-24) — the
    iopub slow-joiner drop that motivates `iopub_welcome`. Verified live
    2026-12-29.
    <https://jupyter.org/enhancement-proposals/65-jupyter-xpub/jupyter-xpub.html>

[^10]: Parity Technologies, `jsonrpsee-server` docs — "supports both HTTP and
    WebSocket transport"; no stdio or Unix-socket server transport. Verified on
    docs.rs 2026-12-29 (v0.26.2).
    <https://docs.rs/jsonrpsee-server/latest/jsonrpsee_server/>

[^11]: Tokio project, `tokio::process::Child` docs — a spawned process continues
    running after the `Child` handle is dropped; `start_kill` is SIGKILL and can
    leave a zombie unless `wait()`/`try_wait()` reaps; `wait()` closes stdin to
    avoid full-pipe deadlock. Verified 2026-12-29.
    <https://docs.rs/tokio/latest/tokio/process/struct.Child.html>

[^12]: Tokio project, `tokio::sync::broadcast` docs — one ring, per-receiver
    cursor, `RecvError::Lagged(n)`; slow receivers observe lag rather than
    blocking the sender.
    <https://docs.rs/tokio/latest/tokio/sync/broadcast/index.html>

[^13]: Agent Client Protocol official Rust SDK — stdio NDJSON with a 64 MiB
    default line cap, `session/update`, `session/request_permission`, client
    capability flags. Verified locally 2026-12-29.
    <https://github.com/agentclientprotocol/rust-sdk>

[^14]: Model Context Protocol Rust SDK `rmcp` — `DEFAULT_MAX_LINE_LENGTH` 16 MiB
    with an explicit oversized-message error. Verified locally 2026-12-29.
    <https://github.com/modelcontextprotocol/rust-sdk>

[^15]: `tmux(1)` manual — one server owns all sessions; clients attach over a
    socket; panes keep running after detach. <https://man.openbsd.org/tmux.1>

[^16]: Docker Engine API reference — *Monitor events* (`GET /events`) with
    `since`/`until` re-anchoring instead of replay; daemon socket.
    <https://docs.docker.com/reference/api/engine/>

[^17]: Rust standard library, `std::fs::File::lock` / `try_lock` — advisory
    locks released by the kernel when the descriptor closes, i.e. on any process
    death. <https://doc.rust-lang.org/std/fs/struct.File.html>

[^18]: systemd, `systemd.socket(5)` — `Accept=no` binds the listening socket,
    starts the service on first connection, passes fds via
    `LISTEN_FDS`/`LISTEN_PID`.
    <https://www.freedesktop.org/software/systemd/man/latest/systemd.socket.html>

[^19]: Scott Chacon and Ben Straub, *Pro Git* — "Git Internals: Plumbing and
    Porcelain".
    <https://git-scm.com/book/en/v2/Git-Internals-Plumbing-and-Porcelain>

[^20]: OpenAI, `codex-rs/app-server/src/account_notifications.rs` —
    `sender.reserve().await` for *account* notifications specifically; per-class
    capacity waiting, **not** reserved reply/control slots. Read locally
    2026-12-29. <https://github.com/openai/codex>

[^21]: Zed Industries, `crates/rpc` (in-memory connection, keepalive) and
    `crates/collab`. Reported from local checkouts by both models; **not
    re-verified in the synthesis pass**. <https://github.com/zed-industries/zed>

[^22]: Rust project, `rust-analyzer` — layered crates behind a thin
    protocol-dispatch binary; connections over stdio or arbitrary
    `Read`/`Write`. Reported from local checkouts; **not re-verified in the
    synthesis pass**. <https://github.com/rust-lang/rust-analyzer>

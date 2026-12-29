---
status: growing
tags: [research]
updated: 2026-12-29
---

# Test the real protocol over duplex pipes, not a mocked transport

> TL;DR: the seam that makes a session server testable is an in-process
> transport whose "socket" is `tokio::io::duplex()` — real codec, real framing,
> real backpressure, no files — plus a *second*, separate seam: a fake task
> backend behind a port trait, because the two fakes answer different questions.

## The transport seam

Expose a `ConnectionOrigin { Stdio, Uds, InProcess }` and let tests attach the
real client stack over `tokio::io::duplex()` paired with the real core. This
keeps the codec, framing, request-id correlation, and queue backpressure in the
test; a trait-mocked transport tests only your routing. Production prior art:
Codex's in-process transport preserves JSON-RPC envelopes[^1], Zed ships
`Connection::in_memory()`[^2], and rust-analyzer's `lsp_server` attaches to
arbitrary `Read`/`Write`[^3].

The claim "duplex is *strictly stronger* than mocking the transport trait" came
up in the run and is **overstated**: they test different things. The duplex seam
catches framing/queue bugs the mock hides; the mock is still the cheapest way to
inject socket-level failures (write errors, sudden close) that duplex cannot
stage cheaply.

## The task seam

The other half (named by only one of the two research models, and the better
call): put the task backend behind a **port trait** so core/reducer tests never
touch `tokio::process`. A core crate that depends on the real `tasks` crate
directly couples every state-machine test to process spawning. The seven-crate
sketch keeps this cheap: `core` depends on the trait, the composition-root
binary wires in the real supervisor.

## Boundary rules that make the seams possible

- The protocol crate is a **leaf** — serde types only, no tokio, no OS —
  enforced mechanically (a CI `cargo tree` guard fails the build), not by
  convention[^1] [^3].
- Binaries are composition roots; *"a GUI feature the CLI cannot do is a core
  gap by definition"* — the git plumbing/porcelain test[^4].

## Related

- [[session-core-rust-architecture]] — the seven-crate sketch this seam serves
- [[per-connection-queue-backpressure]] — the behavior duplex tests can actually
  exercise
- [[daemon-attach-or-start-handshake]] — cold-socket races need the same
  in-process framing to test

## References

[^1]: OpenAI, `codex-rs` — in-process transport preserving JSON-RPC envelopes;
    `app-server-protocol` as a leaf crate. <https://github.com/openai/codex>

[^2]: Zed Industries, `crates/rpc` — `Connection::in_memory()` (reported from a
    local checkout; not re-verified). <https://github.com/zed-industries/zed>

[^3]: Rust project, `rust-analyzer` — layered crates behind a thin protocol
    binary; connections over arbitrary `Read`/`Write` (reported from a local
    checkout; not re-verified). <https://github.com/rust-lang/rust-analyzer>

[^4]: Chacon & Straub, *Pro Git* — Plumbing and Porcelain.
    <https://git-scm.com/book/en/v2/Git-Internals-Plumbing-and-Porcelain>

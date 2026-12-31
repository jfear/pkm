---
status: growing
tags: [moc]
updated: 2026-12-31
---

# Index — Map of Content

> TL;DR: entry point to the vault. One link per topic area; each area may have
> its own MOC note.

## Knowledge management (meta)

- [[pkm-terminology]] — the method landscape: Zettelkasten, second brain, PARA,
  evergreen notes, digital gardens, MOCs
- [[pkm-tooling-neovim]] — nvim + markdown-oxide + ripgrep stack, and why
- [[pkm-vault-conventions]] — how notes are written here

## Working projects

- [[session-core]] — what architecture should a Rust session-core process use?
  (answered by [[session-core-rust-architecture]], two live questions)
- [[rust-software-architecture]] — which software architectures to know and what
  each looks like in Rust (open 2026-12-31: 13 designs + comparison note; hub:
  [[software-architecture-moc]] with the consult table; all five waves written
  2026-12-31 — fourteen notes, full list on the MOC, starting points
  [[fcis-in-rust]], [[hexagonal-in-rust]], [[core-plus-thin-clients-in-rust]],
  [[event-sourcing-cqrs-in-rust]], [[plugin-microkernel-in-rust]]; contract:
  [[rust-software-architecture-recipe]], progress:
  [[rust-software-architecture-ledger]])
- [[rust-idioms]] — collating nine Rust idiom sources into compile-verified
  notes for the `rust-idioms` skill (closed 2026-12-30: 161 notes, skill
  shipped; hub: [[rust-idioms-moc]])
- [[rust-design-patterns]] — human-readable design-patterns reference (closed
  2026-12-31: 36 notes — 23 GoF-in-Rust (origin, ASCII structure, Rust
  rendering, verdict) + 13 Rust-native; hub: [[rust-design-patterns-moc]])

## Rust idioms

Hub: [[rust-idioms-moc]] — atomic, compile-verified idiom notes; all five
writing waves complete — error handling, ownership & types, API design, GoF
patterns, and Community & FFI.

## Rust design patterns

Hub: [[rust-design-patterns-moc]] — detailed GoF-in-Rust reference notes (OOP
origin, Rust rendering, verdict) and Rust-native notes; all waves written —
three GoF batches plus the three Rust-native batches (type system, runtime &
state, composition & modules).

## Systems: sessions, protocols, daemons

Grew from the [[session-core]] run; a candidate area MOC if it keeps
accumulating.

- [[session-core-rust-architecture]] — the synthesis: single-writer core,
  commands in / revisioned state out, and 24 designs that break
- [[session-core-authority-hybrid]] — why the replicated log loses when
  nondeterminism enters through child processes
- [[snapshot-attach-not-event-replay]] — epoch + revision; heal by re-snapshot
- [[per-connection-queue-backpressure]] — fan-out is enqueue; drop policy per
  message class
- [[child-process-kill-semantics]] — abort ≠ kill; group TERM→grace→KILL; reap
  once
- [[daemon-attach-or-start-handshake]] — election lock vs rendezvous socket;
  unhealthy ≠ absent
- [[in-process-transport-test-seam]] — duplex pipes + a fake task backend
- [[capability-flags-not-version-negotiation]] — cheap per-feature gating
- [[rust-gui-framework-tradeoffs]] — the client side: pick for the render plane
  and pushed events
- Sources: [[openai-codex-app-server-architecture]], [[agent-client-protocol]]

## Seedling areas

No further area has earned its own MOC yet; promote one from `notes/` when it
accumulates three or more related notes.

## How to navigate

1. Follow links from this page.
2. Use backlinks (nvim LSP `gr`, or `rg '\[\[<slug>'`) to see who cites a note.
3. `rg -il <keyword>` when you know a word but not a note.

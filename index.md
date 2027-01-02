---
status: growing
tags: [moc]
updated: 2027-01-02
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
  each looks like in Rust (closed 2026-12-31: 14 notes — 13 designs + the
  dependency-rule comparison, each with origin, dependency rule, compiled Rust
  shape, repo cites at recorded commits, and an honest verdict; hub:
  [[software-architecture-moc]] with the consult table)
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

## Genome visualization (seedling)

Seed of a new area: what a mature genome browser is made of, mined while
designing a Rust viewer. Two reviewed products, opposite spines:
[[ingest-vs-stream-genome-data]] is the fork between them.

- [[igv-desktop]] — IGV Desktop's architecture and domain data models, reviewed
  at a pinned commit; the streaming spine; the case this area grew from
- [[geneious-prime]] — Geneious Prime SDK review: a plugin microkernel — the
  product ships as ~111 plugins over its plugin API (first-party plugins also
  link internal jars); the ingest spine
- [[store-ungapped-derive-gapped-views]] — store sequences ungapped, gapped rows
  are live views over a gap map (Geneious's signature move)
- [[mate-as-signed-expected-distance]] — pairing as one signed number per read;
  no mate object, no library-orientation code
- [[metadata-content-split-urn-identity]] — URN identity, indexed metadata
  wrapper, lazy content; GC by reachability
- [[open-string-vocabulary-annotation-types]] — annotation types as open strings
  with curated constants; vocabularies outgrow enums
- [[genomic-coordinates-half-open-one-boundary]] — 0-based half-open convention;
  1-based conversion is the intended parse edge, though IGV leaks it
- [[whole-genome-view-kb-scaled-virtual-chromosome]] — "All" is a kb-measured
  virtual chromosome; small contigs filtered out at load
- [[zoom-keyed-tile-cache-not-pyramid]] — recompute per zoom, cache by
  `(region, zoom, window-fn)`; pyramids come from file formats
- [[interval-packing-is-layout-not-aggregation]] — packing arranges rows, it
  merges nothing; collapsing is a separate mode

## Seedling areas

No further area has earned its own MOC yet; promote one from `notes/` when it
accumulates three or more related notes (genome visualization above now has nine
graduated notes plus two sources — well past the promotion threshold, but the
owner hasn't promoted it yet).

## How to navigate

1. Follow links from this page.
2. Use backlinks (nvim LSP `gr`, or `rg '\[\[<slug>'`) to see who cites a note.
3. `rg -il <keyword>` when you know a word but not a note.

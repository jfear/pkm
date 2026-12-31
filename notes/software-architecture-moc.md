---
status: evergreen
tags: [moc, rust, software-architecture]
updated: 2026-12-31
---

# MOC: software architecture in Rust — Map of Content

> TL;DR: the front door to the architecture reference corpus built by the
> [[rust-software-architecture]] project — one note per design: its origin, its
> dependency rule, the smallest compile-verified Rust shape, real-repo file
> cites at recorded commits, and an honest verdict including "the brand adds
> nothing" where true. Start at the consult table below — it is the finalized
> front door: every tool shape in scope has exactly one starting row. All
> fourteen notes landed 2026-12-31 across five waves and the project closed the
> same day (forward links all resolve; the sibling corpora [[rust-idioms-moc]]
> and [[rust-design-patterns-moc]] link here) — contract and full history in
> [[rust-software-architecture-ledger]] and
> [[rust-software-architecture-recipe]].

Start here: **pick the row that matches the tool you are actually building** —
not the architecture you heard of first. Each row names a starting note; every
note then says when *not* to use it and which neighbor fits better. Sibling
corpora this one leans on and never duplicates: [[rust-idioms-moc]] (write-time
rules) and [[rust-design-patterns-moc]] (object-level patterns). What neither
covers is application structure — where dependencies point, where side effects
live, how state changes, how many clients share one core. That is this corpus.

## Consult table — tool shape → starting architecture

  | Tool shape                                       | Start with                                                                   | Why                                                                                                        |
  | ---                                              | ---                                                                          | ---                                                                                                        |
  | One-shot CLI: input file → output file, no state | [[fcis-in-rust]]                                                             | a pure decide/do split is the whole architecture at this size; skip crates until the core needs protecting |
  | Streaming pipeline: records through stages       | [[pipes-and-filters-in-rust]]                                                | stages compose as lazy iterators; backpressure is the real design problem, layers are not                  |
  | CLI with real domain rules + swappable storage   | [[hexagonal-in-rust]]                                                        | ports pay off the day a second driver (TUI, library consumer) or a second persistence format is real       |
  | Many independent features, shared conventions    | [[vertical-slice-in-rust]]                                                   | cut by feature, not by direction; the dependency rule is per-slice                                         |
  | One core, several faces (CLI + GUI + agent)      | [[core-plus-thin-clients-in-rust]]                                           | the topology; its real decision is library API vs versioned protocol                                       |
  | Shared mutable state, concurrent clients         | [[actor-single-writer-in-rust]]                                              | one owner task, messages in — the mechanism inside a session core ([[session-core-rust-architecture]])     |
  | GUI app in Rust                                  | [[elm-architecture-in-rust]] + [[rust-gui-framework-tradeoffs]]              | TEA is the state discipline; the framework note is the rendering decision                                  |
  | Classic n-tier service (web + DB)                | [[layered-in-rust]], then [[clean-architecture-in-rust]] / [[onion-in-rust]] | the family overlap is naming more than structure — [[dependency-rule-family-compared]] sorts it            |
  | Network transport library                        | [[sans-io-in-rust]]                                                          | pure state machine + external driver; quinn/str0m are the production evidence                              |
  | Event store with replay/audit requirements       | [[event-sourcing-cqrs-in-rust]]                                              | the log as source of truth; expensive — earn it with a real replay need                                    |
  | Extendable tool: third-party plugins             | [[plugin-microkernel-in-rust]]                                               | nushell/extism are the two Rust answers: child-process plugins vs sandboxed wasm                           |

The crate-vs-module question every row hits: publish a boundary as a crate when
it must be *reused* or its dependency direction must be *enforced*
(compiler-checked edges); keep app-private glue in modules —
[[prefer-small-single-purpose-crates]], [[modules-as-interfaces-in-rust]].

## The Rust Shape

The corpus's own schema, honored: the consult decision rendered as the
exhaustive match it is — a new tool shape doesn't compile until it is placed,
the same no-catch-all trick the FCIS rejection tables use ([[fcis-in-rust]]):

```rust,warn
#[derive(Debug)]
enum ToolShape {
    OneShot,
    StreamingPipeline,
    CliWithSwappableStorage,
    OneCoreManyClients,
}

fn start_here(shape: ToolShape) -> &'static str {
    match shape {
        ToolShape::OneShot => "fcis-in-rust",
        ToolShape::StreamingPipeline => "pipes-and-filters-in-rust",
        ToolShape::CliWithSwappableStorage => "hexagonal-in-rust",
        ToolShape::OneCoreManyClients => "core-plus-thin-clients-in-rust",
    }
}

fn main() {
    assert_eq!(start_here(ToolShape::OneShot), "fcis-in-rust");
    assert_eq!(start_here(ToolShape::StreamingPipeline), "pipes-and-filters-in-rust");
    assert_eq!(start_here(ToolShape::CliWithSwappableStorage), "hexagonal-in-rust");
    println!("{:?}", ToolShape::OneCoreManyClients);
}
```

## Wave 1 — written (2026-12-31)

- [[fcis-in-rust]] — decide/do split; in Rust only a `no_std`, dependency-free
  crate boundary actually keeps the core pure
- [[hexagonal-in-rust]] — traits are the ports, the crate edge is the arrow;
  ceremony costs, second adapter earns
- [[core-plus-thin-clients-in-rust]] — the topology the rest live inside;
  library API vs versioned protocol is the whole decision

## Wave 2 — dataflow and state (written 2026-12-31)

- [[pipes-and-filters-in-rust]] — stages are trivial, pipes are the design: pull
  chains cost nothing, push queues decide capacity, ordering, drop policy
- [[elm-architecture-in-rust]] — a state discipline, not a framework: Crux
  enforces one-model/effects-as-values at a crate boundary, tui-realm keeps the
  vocabulary and shards the model
- [[actor-single-writer-in-rust]] — ownership already gives the single writer;
  ractor/kameo sell the mailbox, lifecycle, and supervision

## Wave 3 — the dependency-rule family (written 2026-12-31)

- [[dependency-rule-family-compared]] — four brands, one rule; the only
  compiler-visible difference is which boundaries are crate edges, and the
  artifact that separates serious projects is the `cargo metadata` edge test
- [[layered-in-rust]] — layers are arrows, not boxes; cargo makes a layer real
  the day it becomes a crate edge, and ripgrep/jj invert the bottom until the
  stack is quietly hexagonal
- [[clean-architecture-in-rust]] — traits are the boundaries, constructors are
  the injection, no container needed; the bill arrives as a trait-per-use-case
  tax (dddrs: seven traits for one entity)
- [[onion-in-rust]] — rings become crates; Palermo's domain-services ring
  vanishes in Rust because entities carry their behavior; dddrs ships the
  direction rule as a unit test

## Wave 4 — grouping and protocols (written 2026-12-31)

- [[vertical-slice-in-rust]] — the cut is by use case, not direction; a slice is
  a module with a plain-function handler and the router is a match — cargo
  polices isolation only once a slice is a crate, and the two Rust repos named
  for the design never make it one
- [[sans-io-in-rust]] — bytes and instants in, effects out; quinn-proto and
  str0m prove the shape at production weight because `&mut self` replaces the
  whole runtime story — and the driver you write is where the bugs go

## Wave 5 — extension and history (written 2026-12-31)

- [[plugin-microkernel-in-rust]] — the kernel is a dispatcher; the whole
  architecture is the boundary you put at: nushell's child-process plugins
  (stdio protocol, cooperative "should exit soon" shutdown, idle GC) vs extism's
  embedded wasm (bytes plus host functions, isolated memory, untrusted code
  in-process); a trait-object registry is DI in a plugin costume
- [[event-sourcing-cqrs-in-rust]] — state is a fold over an append-only log of
  past-tense enums; `handle` decides, `apply` folds, append carries the
  optimistic version; snapshots and upcasters are the standing tax, and the CQRS
  half is a separately-priced decision Fowler warns is "the minority case"

## Related

- [[rust-software-architecture]] — the project this corpus answers
- [[rust-software-architecture-recipe]] — schema, firewall, verification
  contract every note follows
- [[rust-software-architecture-ledger]] — sources, commits, row statuses
- [[rust-idioms-moc]] — the write-time rules layer these notes assume
- [[rust-design-patterns-moc]] — object-level patterns, deliberately out of
  scope here
- [[session-core-rust-architecture]] — the settled worked instance of the
  core+clients topology

## References

Project provenance (frozen problem statement, wave-0 audit):
[[rust-software-architecture]] §References. Per-note citations live in each
note's own `## References`.

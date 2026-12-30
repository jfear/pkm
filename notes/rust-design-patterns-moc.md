---
status: growing
tags: [moc, rust, design-patterns]
updated: 2026-12-30
---

# MOC: Rust design patterns — Map of Content

> TL;DR: detailed human-readable reference notes built by the
> [[rust-design-patterns]] project — one note per pattern: what it was in OOP
> (intent, motivation, ASCII structure), how Rust renders it, and a cited
> verdict. Progress and the rest of the backlog:
> [[rust-design-patterns-ledger]].

Every note follows [[rust-design-patterns-recipe]]: the GoF triple first, then
`## The Rust rendering` with compile-verified snippets, then when the pattern
earns its keep and when the language ate it. The title's em-dash clause is the
verdict. The agent-facing rule layer lives in the "Rendering GoF patterns"
sections of [[rust-idioms-moc]]; this MOC links to those atomics and never
restates them. The meta-verdict behind every note — check whether the language
already covers the scaffold — is [[skip-gof-patterns-rust-features-cover]].

## Creational (wave 1 — written)

- [[abstract-factory-in-rust]] — product families as one trait with associated
  types; mixing families fails to compile, `dyn` only for runtime families
- [[builder-in-rust]] — the consuming builder with a validating `build(self)`:
  Rust's answer to named and optional arguments
- [[factory-method-in-rust]] — a required creation hook under a default
  algorithm; plain functions and enums eat the rest
- [[prototype-in-rust]] — absorbed by `#[derive(Clone)]`; what remains is clone
  depth and the copy-vs-rebuild question *(contested; note shows both
  positions)*
- [[singleton-in-rust]] — repudiated as architecture, exact as mechanism: inject
  the value, `OnceLock` as last resort *(contested; note shows both positions)*

## Structural (wave 2)

Not yet written — the seven rows (adapter, bridge, composite, decorator, facade,
flyweight, proxy) with their sources and contested flags are in
[[rust-design-patterns-ledger]].

## Behavioral (wave 3)

Not yet written — the eleven rows (chain-of-responsibility through visitor) are
in [[rust-design-patterns-ledger]].

## Rust-native patterns (wave 4, to be curated)

Candidates from Williams ch9–12 and the Community book (typestate, newtype,
parse-don't-validate, sealed traits, RAII guards, …) await curation with the
owner; the candidate table is in [[rust-design-patterns-ledger]].

## Related

- [[rust-design-patterns]] — the project these notes serve
- [[rust-design-patterns-ledger]] — the backlog; status of every row
- [[rust-design-patterns-recipe]] — the contract each note's shape follows
- [[rust-idioms-moc]] — the sibling corpus: atomic write-time rules, the agent
  layer these exposition notes link to

## References

Not a research note — no external claims of its own; every factual claim lives
in a linked note with its `## References` citations.

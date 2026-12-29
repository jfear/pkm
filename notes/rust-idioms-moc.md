---
status: growing
tags: [moc, rust]
updated: 2026-12-29
---

# MOC: Rust idioms — Map of Content

> TL;DR: atomic, compile-verified Rust idiom notes built by the [[rust-idioms]]
> project; one link per written note, grouped by the decision you are making,
> not by the wave that produced it.

Every note here follows [[rust-idioms-recipe]]: an imperative rule, a
`Use when / avoid when` payload, and a good/bad example pair verified against a
stable toolchain. Rows still unwritten live in [[rust-idioms-ledger]] (waves
2–5); they appear here only as they get promoted to notes.

## Propagating errors

- [[propagate-errors-with-question-mark]] — let `?` convert and propagate; keep
  `match` for the calls whose errors you actually handle
- [[convert-foreign-errors-early]] — convert on the line that produces the
  foreign error, while its context is still in scope
- [[return-consumed-argument-in-error]] — a fallible `fn` that moves an argument
  hands it back inside `Err` so the caller can retry
- [[collect-first-error]] — collect to `Result<Vec<T>, E>`; it short-circuits at
  the first `Err` for you

## Designing error types

- [[avoid-stringly-typed-errors]] — `String` and `()` are not error types; every
  failure mode gets a variant
- [[domain-error-enum-per-crate]] — one crate-wide error enum is the public
  failure vocabulary
- [[concrete-error-types-not-erased]] — libraries name a concrete enum; erase
  only at the binary root *(contested; note shows both positions)*
- [[error-types-implement-error-send-sync]] — implement `Error` + `Display`,
  keep `Send + Sync`, never override `description()`
- [[error-source-field]] — wrap causes in a field named `source`; hide
  dependency types behind an opaque `Internal`
- [[error-message-style]] — `Display` text: lowercase, verb-first, no trailing
  punctuation — your message may join someone else's line
- [[error-result-at-root]] — declare `Error` and its `Result<T>` alias once, at
  the crate root
- [[destructors-never-fail-or-block]] — `Drop` logs and swallows; expose a
  `close()` that returns `Result`

## Panic policy

- [[panic-only-unrecoverable]] — a panic means the programmer is wrong, never
  the input *(contested; binaries and demos get carve-outs)*
- [[unwrap-in-tiny-scopes]] — `unwrap()` only where you can see the guarantee
  from the call site; elsewhere `expect` with a reason

## Control flow around `Result`

- [[early-returns]] — guard clauses return early; throw with `return Err(err)`,
  never `Err(err)?`
- [[match-over-if-let-else]] — when both branches do work, `match` names every
  case; `if let … else` hides the wildcard
- [[return-ok-unit-explicitly]] — end `Result<()>` fns with `Ok(())`; write
  do-nothing arms as `{}`

## Ownership & types (wave 2, in progress)

- [[no-self-referential-structs]] — store offsets or owned data; a struct
  borrowing its own field is rejected by design

## Related

- [[rust-idioms]] — the project these notes serve
- [[rust-idioms-ledger]] — the backlog; status of every row behind a note
- [[rust-idioms-recipe]] — the contract each note's shape and verification
- [[rust-idioms-tasks]] — where the project stands between waves

## References

Not a research note — no external claims of its own; every factual claim lives
in a linked note with its chapter-level `## Sources` citations.

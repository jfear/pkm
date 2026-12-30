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
3–5); they appear here only as they get promoted to notes.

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

## When the borrow checker complains

- [[avoid-clone-to-satisfy-borrow-checker]] — a clone that silences a borrow
  error forks meaning; restructure the borrows instead
- [[use-mem-take-to-move-out-of-borrow]] — `mem::take`/`mem::replace` move an
  owned value out through a `&mut`; no clone-and-overwrite
- [[phase-split-read-write-borrows]] — split a method into read-then-write
  phases instead of fighting the checker inside one body
- [[split-large-structs-for-independent-borrows]] — compose sub-structs so
  helpers borrow only the part they touch
- [[no-self-referential-structs]] — store offsets or owned data; a struct
  borrowing its own field is rejected by design

## Borrowed views and `Deref`

- [[reserve-deref-for-smart-pointers]] — `Deref` is for smart pointers, not
  pseudo-inheritance or coercion tricks
- [[implement-deref-to-expose-borrowed-view]] — an owning collection derefs to
  its borrowed view: `Vec<T>`→`[T]`, `String`→`str`
- [[freeze-ownership-with-deref-only-newtype]] — wrap a finalized value in a
  `Deref`-only newtype so callers read it but cannot mutate it

## Types that carry meaning

- [[use-newtype-to-distinguish-same-shaped-values]] — confusing two same-typed
  values would be a bug: wrap them, don't alias them
- [[validate-newtypes-at-construction]] — parse, don't validate: constructors
  return `Result`, invariants hold thereafter
- [[box-recursive-types]] — box the recursive edge; a type cannot embed itself
- [[keep-sum-types-within-one-domain]] — one enum, one family of choices; a
  god-enum makes every `match` know everything

## Where mutability lives

- [[scope-mut-to-construction]] — `let mut` for building, immutable for living
- [[shadow-mut-as-immutable-after-setup]] — once setup is done, `let x = x;`
  locks the value down
- [[shadowing-discipline]] — shadow at most once, same concept, never type
  ping-pong
- [[show-mutation-in-self-receiver]] — `&mut self` promises change, `&self`
  promises none
- [[rebind-to-control-closure-capture]] — rebind at the call site to choose move
  vs clone vs borrow into a closure
- [[move-closures-when-capturing-ownership]] — a closure that outlives or
  consumes what it captures needs `move`

## Shared mutability and globals

- [[prefer-mut-plumbing-over-rc-refcell]] — thread `&mut` explicitly;
  `Rc<RefCell<T>>` trades compile-time checks for runtime panics *(contested;
  note shows both positions)*
- [[wrap-shared-mutability-at-boundary]] — expose a newtype over `Mutex`, not
  raw `Arc<Mutex<_>>` fields
- [[cell-replace-to-mutate-behind-shared-ref]] — `Cell::replace`/`take` swap
  non-`Copy` fields through a shared reference
- [[break-rc-cycles-with-weak]] — back-references `upgrade()` from `Weak`;
  child-pointing-up is a leak
- [[lazy-init-globals-with-once-lock]] — `OnceCell`/`OnceLock` (plus `Mutex`
  when shared), never `static mut`
- [[avoid-global-mutable-state]] — thread config and state through arguments;
  Singleton globals are hidden coupling
- [[intern-shared-immutable-state-with-rc]] — share bulk immutable data behind
  an `Rc` cache (Flyweight) instead of copying per instance

## Resource and view lifetimes

- [[release-resources-in-drop]] — cleanup in `Drop`: guards release on every
  exit path
- [[avoid-explicit-drop]] — end borrows with scopes, not scattered `drop()`
  calls
- [[no-raw-pointer-caching]] — a cached `*const` into a growing `Vec` dangles;
  re-resolve from indices

## Iterators and combinators

- [[prefer-iterator-adapters-over-loops]] — combinators say what the pipeline
  does, by default; a loop when it reads better *(contested; note shows both
  positions)*
- [[de-nest-combinator-chains]] — name intermediate stages; don't push domain
  steps off the right edge
- [[implement-std-iterator-trait]] — custom traversal is `Iterator` with `next`,
  never a private iterator interface
- [[implement-iterator-trio-for-collections]] — a collection offers
  `iter`/`iter_mut`/`into_iter` and all three `IntoIterator` impls
- [[treat-option-as-zero-or-one-iterator]] — `Option` as a 0/1 iterator is
  `extend`/`chain` glue; elsewhere `if let` reads better *(contested; note shows
  both positions)*

## Collections and values

- [[use-cow-to-clone-only-on-write]] — borrow by default; `to_mut()` clones only
  when modification really happens
- [[set-as-map-via-borrow]] — `HashSet` keyed lookup via `Borrow`:
  `contains(&str_key)` without cloning keys into a map
- [[construct-empty-vec-with-new]] — `Vec::new()` for setup, `with_capacity(n)`
  when sized; not `vec![]`
- [[store-values-borrow-at-use-site]] — own in the binding, take `&` where used;
  don't entangle the binding early
- [[populate-structs-in-field-order]] — fill fields in declaration order,
  shorthand where possible

## Pattern matching

- [[match-exhaustively-on-internal-enums]] — no `_` arm on internal enums: new
  variants should break the build
- [[dereference-explicitly-in-patterns]] — write `*x` in patterns rather than
  borrowing to match
- [[destructure-tuples-not-index]] — name the parts at binding; `.0`/`.1` chains
  hide transposition bugs
- [[tuple-match-decision-tables]] — encode two-input decisions as `match (a, b)`
  rows, not nested matches

## Naming and annotations

- [[name-lifetimes-from-references]] — lifetimes get the reference's role:
  `'db`, `'ctx`, not `'a`
- [[minimal-type-annotations]] — annotate only what inference cannot decide
- [[name-overflow-behavior-explicitly]] — where overflow is plausible, choose
  `checked_`/`saturating_`/`wrapping_` visibly

## Related

- [[rust-idioms]] — the project these notes serve
- [[rust-idioms-ledger]] — the backlog; status of every row behind a note
- [[rust-idioms-recipe]] — the contract each note's shape and verification
- [[rust-idioms-tasks]] — where the project stands between waves

## References

Not a research note — no external claims of its own; every factual claim lives
in a linked note with its chapter-level `## Sources` citations.

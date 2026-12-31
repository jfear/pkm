---
name: rust-idioms
description: Write or review Rust using 161 atomic, compile-verified idiom
  notes. Use when writing, refactoring, or reviewing any Rust code — error
  handling, borrowing and ownership, function and trait design, builders,
  generics, GoF-style design patterns, unsafe, FFI, async, or performance.
---

# Rust idioms

A corpus of atomic Rust idiom notes built by the `rust-idioms` project in this
vault. Read a matched note before writing code; do not apply a rule from its
slug alone.

Each note at `~/Projects/pkm/notes/<slug>.md` is one imperative rule with: a
one-line TL;DR, a `Use when / avoid when` section (the applicability test), an
`Idiomatic` and a `Non-idiomatic` code block — both compile-verified against a
stable toolchain with `-D warnings` — and chapter-level source citations.

## How to use

1. Scan the slugs below for the situations in your task — the slug **is** the
   rule, compressed to kebab-case. Read every match in full; copy its
   `Idiomatic` shape and heed its `avoid when` clauses.
2. Reviewing a diff: map each hunk to applicable slugs and cite slugs in
   feedback, so advice is checkable.
3. Contested rules (29 of the 161): the note presents both positions with
   citations. Pick the one the surrounding codebase already follows, or ask, and
   say which position you took.
4. Alternative index: `~/Projects/pkm/notes/rust-idioms-moc.md` groups the same
   slugs by the decision you are making instead of by topic cluster.
5. No match and the decision still feels nontrivial: check the ledger at
   `~/Projects/pkm/projects/rust-idioms/rust-idioms-ledger.md` — the 73 cut rows
   record rules that were seen and deliberately dropped, with reasons.

## Error handling (wave 1 — 17)

Propagating `Result`, designing error types, `panic`/`unwrap` policy, control
flow around fallible calls:

`avoid-stringly-typed-errors`, `collect-first-error`,
`concrete-error-types-not-erased`, `convert-foreign-errors-early`,
`destructors-never-fail-or-block`, `domain-error-enum-per-crate`,
`early-returns`, `error-message-style`, `error-result-at-root`,
`error-source-field`, `error-types-implement-error-send-sync`,
`match-over-if-let-else`, `panic-only-unrecoverable`,
`propagate-errors-with-question-mark`, `return-consumed-argument-in-error`,
`return-ok-unit-explicitly`, `unwrap-in-tiny-scopes`

## Ownership & types (wave 2 — 45)

Borrow-checker pressure, `Deref`, newtypes, mutability placement, shared
mutability, lifetimes of resources, iterators, collections, pattern matching,
naming:

`avoid-clone-to-satisfy-borrow-checker`, `avoid-explicit-drop`,
`avoid-global-mutable-state`, `box-recursive-types`,
`break-rc-cycles-with-weak`, `cell-replace-to-mutate-behind-shared-ref`,
`construct-empty-vec-with-new`, `de-nest-combinator-chains`,
`dereference-explicitly-in-patterns`, `destructure-tuples-not-index`,
`freeze-ownership-with-deref-only-newtype`,
`implement-deref-to-expose-borrowed-view`,
`implement-iterator-trio-for-collections`, `implement-std-iterator-trait`,
`intern-shared-immutable-state-with-rc`, `keep-sum-types-within-one-domain`,
`lazy-init-globals-with-once-lock`, `match-exhaustively-on-internal-enums`,
`minimal-type-annotations`, `move-closures-when-capturing-ownership`,
`name-lifetimes-from-references`, `name-overflow-behavior-explicitly`,
`no-raw-pointer-caching`, `no-self-referential-structs`,
`phase-split-read-write-borrows`, `populate-structs-in-field-order`,
`prefer-iterator-adapters-over-loops`, `prefer-mut-plumbing-over-rc-refcell`,
`rebind-to-control-closure-capture`, `release-resources-in-drop`,
`reserve-deref-for-smart-pointers`, `scope-mut-to-construction`,
`set-as-map-via-borrow`, `shadow-mut-as-immutable-after-setup`,
`shadowing-discipline`, `show-mutation-in-self-receiver`,
`split-large-structs-for-independent-borrows`,
`store-values-borrow-at-use-site`, `treat-option-as-zero-or-one-iterator`,
`tuple-match-decision-tables`, `use-cow-to-clone-only-on-write`,
`use-mem-take-to-move-out-of-borrow`,
`use-newtype-to-distinguish-same-shaped-values`,
`validate-newtypes-at-construction`, `wrap-shared-mutability-at-boundary`

## API design (wave 3 — 62)

Signatures, argument lists, construction and builders, conversions and operator
traits, trait design and dispatch, API surface and future-proofing, imports and
module hygiene:

`accept-borrowed-types-in-signatures`, `accept-callbacks-as-generic-fn-traits`,
`annotate-must-use-on-discarded-returns`, `avoid-downcasting-trait-objects`,
`avoid-monomorphization-at-crate-boundaries`,
`bind-dyn-trait-in-binding-for-stack-dispatch`, `builder-setters-consume-self`,
`bundle-bounds-behind-named-traits`, `config-struct-over-many-params`,
`context-parameters-first`, `declare-supertrait-bounds`,
`derive-common-traits-on-data-types`, `encode-typestate-in-generic-parameter`,
`expose-prelude-module`, `express-preconditions-in-signature`,
`extend-foreign-types-via-extension-traits`, `gate-serde-impls-behind-feature`,
`generics-minimize-parameter-assumptions`,
`grant-capabilities-with-blanket-impls`,
`hide-builder-constructor-behind-type-builder`,
`hide-generic-params-where-possible`,
`hide-return-representation-behind-newtype-or-impl-trait`,
`implement-default-for-composeable-types`,
`implement-from-and-tryfrom-not-into`, `implement-fromiterator-and-extend`,
`inline-single-use-helpers`, `keep-public-traits-object-safe`,
`keep-published-types-send-sync`, `keep-serde-types-local`,
`keep-struct-fields-private-unless-data-only`, `let-callers-own-allocations`,
`mark-public-types-non-exhaustive`, `mod-rs-declarations-only`,
`model-flag-sets-with-bitflags`,
`model-optional-arguments-with-builders-or-options`,
`model-trait-outputs-as-associated-types`, `mutate-through-mut-references`,
`name-multiline-condition-halves`, `no-glob-imports`,
`no-redundant-trait-bounds-on-data-structs`,
`overload-operators-only-with-matching-semantics`, `pass-read-write-by-value`,
`pattern-match-params-in-body`, `prefer-default-over-zero-arg-new`,
`prefer-free-functions-over-doer-objects`, `prefer-methods-over-free-functions`,
`prefer-static-dispatch-trait-objects-when-open`,
`provide-new-associated-constructors`, `push-control-flow-to-caller`,
`replace-bool-params-with-named-types`, `return-closures-as-impl-fn`,
`return-intermediate-results`, `return-values-not-out-params`,
`seal-traits-for-controlled-extension`,
`share-behavior-via-traits-not-struct-hierarchies`,
`simple-factory-function-returns-enum-or-dyn`,
`smart-pointers-no-shadowed-inherent-methods`,
`split-function-called-with-literal-bool`,
`use-builder-for-complex-construction`, `use-dyn-for-heterogeneous-collections`,
`use-self-alias-in-impls`, `use-tryfrom-for-fallible-conversions`

## GoF patterns in Rust (wave 4 — 19)

Always start at `skip-gof-patterns-rust-features-cover` — the GoF (Gang of Four)
pattern may already be an enum, iterator, `Drop`, or closure:

`abstract-factory-via-associated-types`,
`chain-handlers-only-when-order-is-domain-data`,
`express-problems-as-mini-language`, `factory-method-as-default-trait-method`,
`gate-service-with-proxy-same-trait`, `mediator-owns-components-top-down`,
`prefer-enum-state-machines-over-state-objects`,
`rebuild-structures-with-fold-trait`, `render-adapter-over-local-target-trait`,
`render-command-objects-for-deferred-undo`,
`render-composite-as-trait-object-tree`, `render-decorator-as-wrapping-impl`,
`render-observer-as-closure-or-trait-bus`,
`render-strategy-as-trait-or-closure`,
`render-template-method-as-default-trait-method`,
`skip-gof-patterns-rust-features-cover`, `snapshot-state-with-serialize`,
`split-bridge-only-when-both-dimensions-vary`,
`use-visitor-only-for-open-type-sets`

## Unsafe, FFI & crate engineering (wave 5 — 18)

Unsafe policy, the FFI (foreign function interface) boundary, crate structure
and lint policy, macros, performance and async:

`accept-ffi-strings-as-borrowed-cstr`, `avoid-intermediate-collections`,
`benchmark-data-structure-choices`, `buffer-raw-file-io`,
`collapse-boilerplate-with-macro-rules`,
`consolidate-exported-types-into-one-wrapper`,
`contain-unsafe-in-minimal-module`, `document-unsafe-preconditions`,
`export-opaque-pointer-apis`, `forbid-unsafe-crate-wide`,
`keep-await-points-clean`, `keep-cstring-alive-across-ffi-call`,
`keep-lint-policy-out-of-crate-source`, `map-rust-errors-to-ffi-int-codes`,
`prefer-format-macro-over-string-push`, `prefer-small-single-purpose-crates`,
`prefer-vec-over-std-linkedlist`, `reuse-accumulator-in-recursion`

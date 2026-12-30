---
status: growing
tags: [rust, design-patterns]
updated: 2026-12-30
---

# Ledger: design-patterns reference backlog

> TL;DR: resumable backlog for [[rust-design-patterns]] — 23 GoF rows + wave-4
> Rust-native candidates. Statuses:
> `indexed → drafted → verified → reviewed → committed`
> ([[rust-design-patterns-recipe]]). ⚔ = sources disagree; the note must show
> both positions.

Source keys: **RG** = RefactoringGuru/design-patterns-rust (CC BY-NC-ND:
link/paraphrase only); **EW** = Williams, *Design Patterns and Best Practices in
Rust* (Packt 2026) chapter; **CB** = rust-unofficial/patterns (MPL-2.0).
Atomic-note keys link the existing agent-facing notes (unchangeable, link-only).

## Wave 1 — creational

  | Pattern (note slug)      | RG                              | EW  | CB      | Atomic counterparts                                                                                                                                                                 | ⚔                      | Status   |
  | ---                      | ---                             | --- | ---     | ---                                                                                                                                                                                 | ---                    | ---      |
  | abstract-factory-in-rust | abstract-factory                | ch5 | —       | [[abstract-factory-via-associated-types]]                                                                                                                                           |                        | verified |
  | builder-in-rust          | builder, static-creation-method | ch5 | builder | [[use-builder-for-complex-construction]], [[builder-setters-consume-self]], [[hide-builder-constructor-behind-type-builder]], [[model-optional-arguments-with-builders-or-options]] |                        | verified |
  | factory-method-in-rust   | factory-method, simple-factory  | ch5 | —       | [[factory-method-as-default-trait-method]], [[simple-factory-function-returns-enum-or-dyn]]                                                                                         |                        | verified |
  | prototype-in-rust        | prototype                       | ch5 | —       | [[rebuild-structures-with-fold-trait]] (thin)                                                                                                                                       | ⚔ Clone vs fold        | verified |
  | singleton-in-rust        | singleton                       | ch5 | —       | [[avoid-global-mutable-state]], [[lazy-init-globals-with-once-lock]]                                                                                                                | ⚔ never-ok vs OnceLock | verified |

## Wave 2 — structural

  | Pattern (note slug) | RG        | EW                                          | CB  | Atomic counterparts                              | ⚔                       | Status   |
  | ---                 | ---       | ---                                         | --- | ---                                              | ---                     | ---      |
  | adapter-in-rust     | adapter   | ch6                                         | —   | [[render-adapter-over-local-target-trait]]       |                         | verified |
  | bridge-in-rust      | bridge    | ch6                                         | —   | [[split-bridge-only-when-both-dimensions-vary]]  | ⚔ rarely vs when-2-dims | verified |
  | composite-in-rust   | composite | ch6                                         | —   | [[render-composite-as-trait-object-tree]]        |                         | verified |
  | decorator-in-rust   | decorator | ch6                                         | —   | [[render-decorator-as-wrapping-impl]]            |                         | verified |
  | facade-in-rust      | facade    | ch6 (incl. "modules and crates as facades") | —   | [[expose-prelude-module]] (thin)                 |                         | verified |
  | flyweight-in-rust   | flyweight | ch6                                         | —   | [[intern-shared-immutable-state-with-rc]] (thin) | ⚔ rare in Rust          | verified |
  | proxy-in-rust       | proxy     | ch6                                         | —   | [[gate-service-with-proxy-same-trait]]           |                         | verified |

## Wave 3 — behavioral

  | Pattern (note slug)             | RG                         | EW                                           | CB          | Atomic counterparts                                                                                                                                              | ⚔                                          | Status   |
  | ---                             | ---                        | ---                                          | ---         | ---                                                                                                                                                              | ---                                        | ---      |
  | chain-of-responsibility-in-rust | chain-of-responsibility    | ch7                                          | —           | [[chain-handlers-only-when-order-is-domain-data]]                                                                                                                | ⚔ skeptical vs live (input processing)     | verified |
  | command-in-rust                 | command                    | ch7                                          | command     | [[render-command-objects-for-deferred-undo]]                                                                                                                     |                                            | verified |
  | interpreter-in-rust             | **missing — no directory** | —                                            | interpreter | [[express-problems-as-mini-language]]                                                                                                                            | ⚔ alive vs dissolved (web pass 2026-12-30) | verified |
  | iterator-in-rust                | iterator                   | ch8                                          | —           | [[implement-std-iterator-trait]], [[prefer-iterator-adapters-over-loops]], [[implement-iterator-trio-for-collections]], [[treat-option-as-zero-or-one-iterator]] |                                            | verified |
  | mediator-in-rust                | mediator                   | ch7                                          | —           | [[mediator-owns-components-top-down]]                                                                                                                            |                                            | verified |
  | memento-in-rust                 | memento                    | ch8 (incl. "Persistence with serialization") | —           | [[snapshot-state-with-serialize]]                                                                                                                                | ⚔ object vs serialize                      | verified |
  | observer-in-rust                | observer                   | ch8                                          | —           | [[render-observer-as-closure-or-trait-bus]]                                                                                                                      |                                            | verified |
  | state-in-rust                   | state                      | ch8                                          | —           | [[prefer-enum-state-machines-over-state-objects]], [[encode-typestate-in-generic-parameter]]                                                                     | ⚔ enum vs trait-object states              | verified |
  | strategy-in-rust                | strategy                   | ch7                                          | strategy    | [[render-strategy-as-trait-or-closure]]                                                                                                                          | ⚔ "no need, use traits" vs live            | verified |
  | template-method-in-rust         | template-method            | ch7                                          | —           | [[render-template-method-as-default-trait-method]]                                                                                                               | ⚔ composition-first                        | verified |
  | visitor-in-rust                 | visitor                    | ch8                                          | visitor     | [[use-visitor-only-for-open-type-sets]]                                                                                                                          | ⚔ match-beats-visitor                      | verified |

Cross-cutting for every note: [[skip-gof-patterns-rust-features-cover]] (the
meta-verdict, already `contested` in the atomics).

## Wave 4 input — Rust-native candidates (unfrozen)

Curation happens after wave 3; curation rule in [[rust-design-patterns-recipe]]
§Rust-native candidates. Sources: EW ch9–12, CB idioms/patterns pages without an
atomic yet, web staples.

  | Candidate                                                                         | Source              | Existing coverage                                                                                         |
  | ---                                                                               | ---                 | ---                                                                                                       |
  | typestate                                                                         | EW ch10+11          | [[encode-typestate-in-generic-parameter]] (atomic only)                                                   |
  | newtype                                                                           | EW ch10, CB newtype | [[freeze-ownership-with-deref-only-newtype]], [[hide-return-representation-behind-newtype-or-impl-trait]] |
  | parse-don't-validate                                                              | EW ch10             | —                                                                                                         |
  | sealed trait                                                                      | EW ch10             | —                                                                                                         |
  | RAII guard                                                                        | CB RAII, EW ch12    | [[destructors-never-fail-or-block]] (adjacent)                                                            |
  | function pipelines / closures as strategy                                         | EW ch11             | [[render-strategy-as-trait-or-closure]], [[accept-callbacks-as-generic-fn-traits]]                        |
  | data flows downward / contained mutability / modules-as-interfaces / pack lightly | EW ch9              | [[mod-rs-declarations-only]] (adjacent)                                                                   |
  | Result/Option combinator idioms                                                   | EW ch12             | [[collect-first-error]], [[de-nest-combinator-chains]]                                                    |
  | on-stack dynamic dispatch                                                         | CB                  | [[bind-dyn-trait-in-binding-for-stack-dispatch]]                                                          |
  | mem::take / replace                                                               | CB                  | [[cell-replace-to-mutate-behind-shared-ref]] (adjacent)                                                   |
  | handles/capabilities, ZSTs, interior-mutability ladder, extension traits          | web                 | scattered atomics                                                                                         |

Ecosystem lens for curation: [blessed.rs/crates](https://blessed.rs/crates) —
for each candidate, record which de facto crate embodies the pattern (typed
builders, lazy globals, state machines, event buses) so Rust-native notes can
cite ecosystem practice alongside std.

## Notes on the sourcing

- RG has no `interpreter` directory (README claims "all 23" but ships 22 +
  simple-factory + static-creation-method). Interpreter needs CB + web sourcing;
  flag a Kagi pass when its batch starts.
- EW chapter numbers are pattern-level sections confirmed from the book's TOC
  (Apr 2026 edition); writers paraphrase, never quote long.
- Rows marked "thin": the atomic covers an adjacent idiom, not the pattern — the
  exposition note carries the pattern for these.

## References

- GoF: Gamma, Helm, Johnson, Vlissides, *Design Patterns*, Addison-Wesley, 1994,
  ISBN 0-201-63361-2.
- Williams, *Design Patterns and Best Practices in Rust*, Packt, April 2026,
  ISBN 978-1-83620-947-8; chapter numbers from that edition's table of contents;
  repo:
  <https://github.com/PacktPublishing/Design-Patterns-and-Best-Practices-in-Rust>.
- <https://github.com/RefactoringGuru/design-patterns-rust> (CC BY-NC-ND 4.0).
- <https://github.com/rust-unofficial/patterns> (MPL-2.0).
- <https://blessed.rs/crates>.

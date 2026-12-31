---
status: growing
tags: [rust, design-patterns]
updated: 2026-12-30
---

# Ledger: design-patterns reference backlog

> TL;DR: resumable backlog for [[rust-design-patterns]] — 23 GoF rows (waves
> 1–3, all verified) + 13 frozen Rust-native rows (waves 5–7, curated
> 2026-12-30). Statuses: `indexed → drafted → verified → reviewed → committed`
> ([[rust-design-patterns-recipe]]). ⚔ = sources disagree; the note must show
> both positions.

Source keys: **RG** = RefactoringGuru/design-patterns-rust (CC BY-NC-ND:
link/paraphrase only); **EW** = Williams, *Design Patterns and Best Practices in
Rust* (Packt 2026) chapter; **CB** = rust-unofficial/patterns (MPL-2.0); **AG** =
rust-lang/api-guidelines (MIT/Apache). Atomic-note keys link the existing
agent-facing notes (unchangeable, link-only).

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

## Wave 4 — curation (done 2026-12-30, frozen with the owner)

Candidate pool: EW ch9–12, CB idiom/pattern pages, web staples (pre-freeze table
in git history `eba7042`). Curation decisions:

- **EW ch9 → 2 notes**: `modules-as-interfaces-in-rust` absorbs "data flows
  downward"; `contained-mutability-in-rust` stands alone; "pack lightly" dropped
  — covered by [[prefer-small-single-purpose-crates]] + the CB "Prefer Small
  Crates" page.
- **Small CB items folded**: temporary-mutability → `mem-take-replace-in-rust`;
  generics-as-type-classes → `pipeline-composition-in-rust`. **Dropped**: optics
  (too niche); return-consumed-arg-on-error — already atomic
  [[return-consumed-argument-in-error]]; constructor/default idioms — already
  atomics [[prefer-default-over-zero-arg-new]],
  [[provide-new-associated-constructors]], [[builder-in-rust]].
- **Web staples**: ZST zero-value markers absorbed by `typestate-in-rust`;
  handles/capabilities dropped — no single source, adjacent idea already in
  [[capability-flags-not-version-negotiation]].

Frozen shape: waves 5–7, three batches of 4–5, one `pkm-note-review` gate per
batch as in waves 1–3. Schema = recipe schema **without**
`## The pattern (OOP origin)`, replaced by `## The problem in unidiomatic Rust`;
filenames keep the `<slug>-in-rust.md` convention. Ecosystem lens carries into
every note: record the de facto crate(s) embodying the pattern via
[blessed.rs/crates](https://blessed.rs/crates) and cite them alongside std.

## Wave 5 — Rust-native: type system

  | Pattern (note slug)         | Source                                                      | Atomic counterparts                                                                                                                                                                                                                           | ⚔                                                                      | Status   |
  | ---                         | ---                                                         | ---                                                                                                                                                                                                                                           | ---                                                                    | ---      |
  | typestate-in-rust           | EW ch10+11; absorbs web ZST-marker staple                   | [[encode-typestate-in-generic-parameter]]                                                                                                                                                                                                     |                                                                        | verified |
  | newtype-in-rust             | EW ch10, CB newtype                                         | [[use-newtype-to-distinguish-same-shaped-values]], [[validate-newtypes-at-construction]], [[freeze-ownership-with-deref-only-newtype]], [[hide-return-representation-behind-newtype-or-impl-trait]], [[replace-bool-params-with-named-types]] | ⚔ CB "Deref Polymorphism" anti-pattern vs the deref-only-newtype idiom | verified |
  | parse-dont-validate-in-rust | EW ch10                                                     | [[validate-newtypes-at-construction]] (adjacent)                                                                                                                                                                                              |                                                                        | verified |
  | sealed-trait-in-rust        | EW ch10, CB priv-extend (absorbs privacy-for-extensibility) | [[seal-traits-for-controlled-extension]]                                                                                                                                                                                                      |                                                                        | verified |

## Wave 6 — Rust-native: runtime & state

  | Pattern (note slug)                | Source                                                                               | Atomic counterparts                                                                  | ⚔                                                               | Status   |
  | ---                                | ---                                                                                  | ---                                                                                  | ---                                                             | ---      |
  | raii-guard-in-rust                 | CB RAII, EW ch12                                                                     | [[destructors-never-fail-or-block]] (adjacent)                                       |                                                                 | reviewed |
  | mem-take-replace-in-rust           | CB mem-replace, temporary-mutability (absorbed)                                      | [[use-mem-take-to-move-out-of-borrow]], [[cell-replace-to-mutate-behind-shared-ref]] |                                                                 | reviewed |
  | interior-mutability-ladder-in-rust | web staple + std docs (web pass done 2026-12-30: Bos ch1, Rust Reference, pitdicker) | [[cell-replace-to-mutate-behind-shared-ref]] (adjacent)                              |                                                                 | reviewed |
  | on-stack-dynamic-dispatch-in-rust  | CB                                                                                   | [[bind-dyn-trait-in-binding-for-stack-dispatch]]                                     | ⚔ CB idiom predates `impl Trait` argument ergonomics; show both | reviewed |

## Wave 7 — Rust-native: composition & modules

  | Pattern (note slug)           | Source                                       | Atomic counterparts                                                                              | ⚔   | Status   |
  | ---                           | ---                                          | ---                                                                                              | --- | ---      |
  | pipeline-composition-in-rust  | EW ch11, CB generics-type-classes (absorbed) | [[render-strategy-as-trait-or-closure]], [[accept-callbacks-as-generic-fn-traits]]               |     | reviewed |
  | combinator-idioms-in-rust     | EW ch12, CB option-iter                      | [[de-nest-combinator-chains]], [[collect-first-error]], [[treat-option-as-zero-or-one-iterator]] |     | reviewed |
  | extension-trait-in-rust       | AG future-proofing, web                      | [[extend-foreign-types-via-extension-traits]]                                                    |     | reviewed |
  | modules-as-interfaces-in-rust | EW ch9 (absorbs data-flows-downward)         | [[mod-rs-declarations-only]] (adjacent)                                                          |     | reviewed |
  | contained-mutability-in-rust  | EW ch9                                       | [[cell-replace-to-mutate-behind-shared-ref]] (adjacent)                                          |     | reviewed |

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

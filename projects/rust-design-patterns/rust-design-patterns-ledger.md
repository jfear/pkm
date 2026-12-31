---
status: evergreen
tags: [rust, design-patterns]
updated: 2026-12-31
---

# Ledger: design-patterns reference backlog

> TL;DR: the durable state of [[rust-design-patterns]], frozen at close
> 2026-12-31: all 36 rows `committed` — 23 GoF (Gang-of-Four) rows (waves 1–3) +
> 13 Rust-native rows (waves 5–7, curated in wave 4). To extend the corpus,
> claim a new row and follow [[rust-design-patterns-recipe]] as waves 1–7 did. ⚔ =
> sources disagree; the note shows both positions.

Source keys: **RG** = RefactoringGuru/design-patterns-rust (CC BY-NC-ND:
link/paraphrase only); **EW** = Williams, *Design Patterns and Best Practices in
Rust* (Packt 2026) chapter; **CB** = rust-unofficial/patterns (MPL-2.0); **AG** =
rust-lang/api-guidelines (MIT/Apache). Atomic-note keys link the existing
agent-facing notes (unchangeable, link-only).

## Wave 1 — creational

  | Pattern (note slug)      | RG                              | EW  | CB      | Atomic counterparts                                                                                                                                                                 | ⚔                      | Status    |
  | ---                      | ---                             | --- | ---     | ---                                                                                                                                                                                 | ---                    | ---       |
  | abstract-factory-in-rust | abstract-factory                | ch5 | —       | [[abstract-factory-via-associated-types]]                                                                                                                                           |                        | committed |
  | builder-in-rust          | builder, static-creation-method | ch5 | builder | [[use-builder-for-complex-construction]], [[builder-setters-consume-self]], [[hide-builder-constructor-behind-type-builder]], [[model-optional-arguments-with-builders-or-options]] |                        | committed |
  | factory-method-in-rust   | factory-method, simple-factory  | ch5 | —       | [[factory-method-as-default-trait-method]], [[simple-factory-function-returns-enum-or-dyn]]                                                                                         |                        | committed |
  | prototype-in-rust        | prototype                       | ch5 | —       | [[rebuild-structures-with-fold-trait]] (thin)                                                                                                                                       | ⚔ Clone vs fold        | committed |
  | singleton-in-rust        | singleton                       | ch5 | —       | [[avoid-global-mutable-state]], [[lazy-init-globals-with-once-lock]]                                                                                                                | ⚔ never-ok vs OnceLock | committed |

## Wave 2 — structural

  | Pattern (note slug) | RG        | EW                                          | CB  | Atomic counterparts                              | ⚔                       | Status    |
  | ---                 | ---       | ---                                         | --- | ---                                              | ---                     | ---       |
  | adapter-in-rust     | adapter   | ch6                                         | —   | [[render-adapter-over-local-target-trait]]       |                         | committed |
  | bridge-in-rust      | bridge    | ch6                                         | —   | [[split-bridge-only-when-both-dimensions-vary]]  | ⚔ rarely vs when-2-dims | committed |
  | composite-in-rust   | composite | ch6                                         | —   | [[render-composite-as-trait-object-tree]]        |                         | committed |
  | decorator-in-rust   | decorator | ch6                                         | —   | [[render-decorator-as-wrapping-impl]]            |                         | committed |
  | facade-in-rust      | facade    | ch6 (incl. "modules and crates as facades") | —   | [[expose-prelude-module]] (thin)                 |                         | committed |
  | flyweight-in-rust   | flyweight | ch6                                         | —   | [[intern-shared-immutable-state-with-rc]] (thin) | ⚔ rare in Rust          | committed |
  | proxy-in-rust       | proxy     | ch6                                         | —   | [[gate-service-with-proxy-same-trait]]           |                         | committed |

## Wave 3 — behavioral

  | Pattern (note slug)             | RG                         | EW                                           | CB          | Atomic counterparts                                                                                                                                              | ⚔                                          | Status    |
  | ---                             | ---                        | ---                                          | ---         | ---                                                                                                                                                              | ---                                        | ---       |
  | chain-of-responsibility-in-rust | chain-of-responsibility    | ch7                                          | —           | [[chain-handlers-only-when-order-is-domain-data]]                                                                                                                | ⚔ skeptical vs live (input processing)     | committed |
  | command-in-rust                 | command                    | ch7                                          | command     | [[render-command-objects-for-deferred-undo]]                                                                                                                     |                                            | committed |
  | interpreter-in-rust             | **missing — no directory** | —                                            | interpreter | [[express-problems-as-mini-language]]                                                                                                                            | ⚔ alive vs dissolved (web pass 2026-12-30) | committed |
  | iterator-in-rust                | iterator                   | ch8                                          | —           | [[implement-std-iterator-trait]], [[prefer-iterator-adapters-over-loops]], [[implement-iterator-trio-for-collections]], [[treat-option-as-zero-or-one-iterator]] |                                            | committed |
  | mediator-in-rust                | mediator                   | ch7                                          | —           | [[mediator-owns-components-top-down]]                                                                                                                            |                                            | committed |
  | memento-in-rust                 | memento                    | ch8 (incl. "Persistence with serialization") | —           | [[snapshot-state-with-serialize]]                                                                                                                                | ⚔ object vs serialize                      | committed |
  | observer-in-rust                | observer                   | ch8                                          | —           | [[render-observer-as-closure-or-trait-bus]]                                                                                                                      |                                            | committed |
  | state-in-rust                   | state                      | ch8                                          | —           | [[prefer-enum-state-machines-over-state-objects]], [[encode-typestate-in-generic-parameter]]                                                                     | ⚔ enum vs trait-object states              | committed |
  | strategy-in-rust                | strategy                   | ch7                                          | strategy    | [[render-strategy-as-trait-or-closure]]                                                                                                                          | ⚔ "no need, use traits" vs live            | committed |
  | template-method-in-rust         | template-method            | ch7                                          | —           | [[render-template-method-as-default-trait-method]]                                                                                                               | ⚔ composition-first                        | committed |
  | visitor-in-rust                 | visitor                    | ch8                                          | visitor     | [[use-visitor-only-for-open-type-sets]]                                                                                                                          | ⚔ match-beats-visitor                      | committed |

Cross-cutting for every note: [[skip-gof-patterns-rust-features-cover]] (the
meta-verdict, already `contested` in the atomics).

## Wave 4 — curation (done 2026-12-30, frozen with the owner)

Candidate pool: EW ch9–12, CB idiom/pattern pages, web staples (widely cited
blog posts; pre-freeze table in git history `eba7042`). Curation decisions:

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
- **Web staples**: zero-sized-type (ZST) marker types absorbed by
  `typestate-in-rust`; handles/capabilities dropped — no single source, adjacent
  idea already in [[capability-flags-not-version-negotiation]].

Frozen shape: waves 5–7, three batches of 4–5, one `pkm-note-review` gate (a
different model reviews the batch) per batch as in waves 1–3. Schema = recipe
schema **without** `## The pattern (OOP origin)`, replaced by
`## The problem in unidiomatic Rust`; filenames keep the `<slug>-in-rust.md`
convention. Ecosystem lens carries into every note: record the de facto crate(s)
embodying the pattern via [blessed.rs/crates](https://blessed.rs/crates) and
cite them alongside std.

## Wave 5 — Rust-native: type system

  | Pattern (note slug)         | Source                                                      | Atomic counterparts                                                                                                                                                                                                                           | ⚔                                                                      | Status    |
  | ---                         | ---                                                         | ---                                                                                                                                                                                                                                           | ---                                                                    | ---       |
  | typestate-in-rust           | EW ch10+11; absorbs web ZST-marker staple                   | [[encode-typestate-in-generic-parameter]]                                                                                                                                                                                                     |                                                                        | committed |
  | newtype-in-rust             | EW ch10, CB newtype                                         | [[use-newtype-to-distinguish-same-shaped-values]], [[validate-newtypes-at-construction]], [[freeze-ownership-with-deref-only-newtype]], [[hide-return-representation-behind-newtype-or-impl-trait]], [[replace-bool-params-with-named-types]] | ⚔ CB "Deref Polymorphism" anti-pattern vs the deref-only-newtype idiom | committed |
  | parse-dont-validate-in-rust | EW ch10                                                     | [[validate-newtypes-at-construction]] (adjacent)                                                                                                                                                                                              |                                                                        | committed |
  | sealed-trait-in-rust        | EW ch10, CB priv-extend (absorbs privacy-for-extensibility) | [[seal-traits-for-controlled-extension]]                                                                                                                                                                                                      |                                                                        | committed |

## Wave 6 — Rust-native: runtime & state

  | Pattern (note slug)                | Source                                                                               | Atomic counterparts                                                                  | ⚔                                                               | Status    |
  | ---                                | ---                                                                                  | ---                                                                                  | ---                                                             | ---       |
  | raii-guard-in-rust                 | CB RAII, EW ch12                                                                     | [[destructors-never-fail-or-block]] (adjacent)                                       |                                                                 | committed |
  | mem-take-replace-in-rust           | CB mem-replace, temporary-mutability (absorbed)                                      | [[use-mem-take-to-move-out-of-borrow]], [[cell-replace-to-mutate-behind-shared-ref]] |                                                                 | committed |
  | interior-mutability-ladder-in-rust | web staple + std docs (web pass done 2026-12-30: Bos ch1, Rust Reference, pitdicker) | [[cell-replace-to-mutate-behind-shared-ref]] (adjacent)                              |                                                                 | committed |
  | on-stack-dynamic-dispatch-in-rust  | CB                                                                                   | [[bind-dyn-trait-in-binding-for-stack-dispatch]]                                     | ⚔ CB idiom predates `impl Trait` argument ergonomics; show both | committed |

## Wave 7 — Rust-native: composition & modules

  | Pattern (note slug)           | Source                                       | Atomic counterparts                                                                              | ⚔   | Status    |
  | ---                           | ---                                          | ---                                                                                              | --- | ---       |
  | pipeline-composition-in-rust  | EW ch11, CB generics-type-classes (absorbed) | [[render-strategy-as-trait-or-closure]], [[accept-callbacks-as-generic-fn-traits]]               |     | committed |
  | combinator-idioms-in-rust     | EW ch12, CB option-iter                      | [[de-nest-combinator-chains]], [[collect-first-error]], [[treat-option-as-zero-or-one-iterator]] |     | committed |
  | extension-trait-in-rust       | AG future-proofing, web                      | [[extend-foreign-types-via-extension-traits]]                                                    |     | committed |
  | modules-as-interfaces-in-rust | EW ch9 (absorbs data-flows-downward)         | [[mod-rs-declarations-only]] (adjacent)                                                          |     | committed |
  | contained-mutability-in-rust  | EW ch9                                       | [[cell-replace-to-mutate-behind-shared-ref]] (adjacent)                                          |     | committed |

## Notes on the sourcing

- RG has no `interpreter` directory (README claims "all 23" but ships 22 +
  simple-factory + static-creation-method). Interpreter needs CB + web sourcing;
  flag a Kagi web-search pass when its batch starts. (resolved in wave 3: the
  note shipped with CB + web sourcing and the alive-vs-dissolved ⚔ on
  2026-12-30)
- Wave-6 web-pass keys: **Bos ch1** = Joshua (Mara) Bos, *Rust Atomics and
  Locks* (O'Reilly, 2023), ch1 §"Interior Mutability"; **pitdicker** = Sebastian
  Dröge, "Interior mutability patterns" (pitdicker.github.io); "Rust Reference"
  and "std docs" = the Rust Reference's "Interior mutability" page plus the
  `std::cell` module docs.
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

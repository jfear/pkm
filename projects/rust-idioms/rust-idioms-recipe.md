---
status: evergreen
tags: [research]
updated: 2026-12-30
---

# Recipe: one atomic note per Rust idiom, compile-verified

> TL;DR: the frozen working contract for the [[rust-idioms]] project — the note
> schema, what "verified" means, how concepts are tiered and waved. All waves
> are complete; this is the recipe the `rust-idioms` skill was drafted from, and
> everything here got used.

## Scope

Write-time guidance for an agent authoring or reviewing Rust: checkable rules
and idioms with a good/bad code pair. In scope: style/API rules, language-level
idioms (ownership, iterators, `Option`/`Result`), the Gang-of-Four (GoF) design
patterns — the classic OOP catalogue — and the Rust-specific patterns and
anti-patterns of the Community Patterns book (`rust-unofficial/patterns`). Out
of scope: migrating real codebases, authoring the skill file itself, API
guidelines as a publishing-compliance checklist.

## Concept note schema (uniform — every note)

````text
---
status: growing
tags: [rust]
updated: YYYY-MM-DD
---
# <Idiom as an imperative rule>

> TL;DR: <one line the agent can act on>

## Use when / avoid when    ← the retrieval payload; 2–4 bullets each
## Idiomatic                ← one fenced ```rust block
## Non-idiomatic            ← one fenced ```rust block + why it is worse
## Related                  ← [[wikilinks]], one-clause reason each
## Sources                  ← chapter-level citations from ≥2 sources where
                               they exist; see Citing below
````

Rules that make the schema work:

- **Title is a rule, not a topic.** "Accept `&str`, return `String`", never
  "Strings". A note titled with a noun phrase has not committed to advice.
- **One concept per note.** If the draft needs a "and" in the title, it is two
  notes; if a rule has three exceptions, the exceptions are `Related` notes.
- `## Use when / avoid when` is what the skill matches on, so it states
  triggering situations ("you are writing a public `fn` taking text…"), not
  restatements of the rule.
- Anti-patterns get their own note with the same shape, its `Idiomatic` section
  showing the fix.

## Verification contract — what "verified" means

Defined once here so the word means the same thing in every wave.

- A scratch script (wave 0, `.agent-work/verify_snippets.py`) extracts every
  Rust fenced block from a note and checks it against the current stable
  toolchain (`rustc 1.101`, edition 2021).
- **Blocks must be self-contained**: `fn main` present, no `// …` elision, no
  relying on items from another block. A concept needing library context gets
  std only — no `extern crate` — unless the note declares the dependency in a
  `## Sources` footnote.
- `## Idiomatic` blocks compile with **zero warnings** (`-D warnings`).
- `## Non-idiomatic` blocks must compile too — an anti-pattern is *legal but
  worse*, so it compiles and the prose says why. Exception: a block marked
  `ignore` (won't compile, e.g. a borrow-check violation being illustrated)
  requires a one-line `// fails:` comment stating the error the reader will see.
- Where behavior is the point, the block must be run, not just compiled.
- A note is `verified` in [[rust-idioms-ledger]] only when the script passes;
  nothing half-verified is committed.

## Tiering rubric (applied during the Wave A scan)

  | Tier        | Test                                                               | Outcome                                         |
  | ---         | ---                                                                | ---                                             |
  | `core`      | Getting it wrong produces wrong, unsafe, or genuinely hostile code | always written up                               |
  | `useful`    | Changes how code reads or how it evolves; not machine-enforced     | written up when the wave reaches it             |
  | `marginal`  | clippy/rustfmt already enforce it, or it is naming/doc minutiae    | recorded-and-cut with a reason; no note         |
  | `contested` | flag, orthogonal to tier — sources disagree                        | note must present both positions with citations |

The cut list stays in the ledger so a later reader can see the rule was seen and
deliberately dropped, not missed.

## Waves

  | #   | Wave              | Scope                                                                                                                 |
  | --- | ---               | ---                                                                                                                   |
  | 0   | Infrastructure    | snippet verify script, ledger scaffold, 2 pilot notes to prove schema + contract                                      |
  | 1   | Error handling    | `Result`/`?`, error enums, `panic` policy, `unwrap`/`expect`, context                                                 |
  | 2   | Ownership & types | borrow/clone discipline, `Cow`, interior mutability, iterators vs loops, newtype, `Deref` anti-pattern                |
  | 3   | API design        | argument types, builders for construction, sealed traits, `From`/`TryFrom`, generics vs `dyn`, prelude/module shape   |
  | 4   | GoF patterns      | creational, structural, behavioral as design-patterns-rust and Design-Patterns-and-Best-Practices-in-Rust render them |
  | 5   | Community & FFI   | Community Patterns book remainder, idioms, functional/optics, anti-patterns, FFI (foreign function interface)         |

**Wave tie-break:** assign a concept to the *earliest* wave whose scope
genuinely covers it (the wave where a writer first meets the decision), and link
the other angle via `## Related`. A concept appearing only as a
pattern-rendering of an ownership rule lives in the ownership wave.

**Wave 6** — the retrieval-only skill file `.agents/skills/rust-idioms/SKILL.md`
— is out of scope here; see [[rust-idioms]].

## Source table

Volume measured 2026-12-29 (`*.md` line counts, `*.rs` file counts, `.git`
excluded). Two sources are **code-first** — `idiomatic-rust-book` and
`Design-Patterns-and-Best-Practices-in-Rust` have almost no prose to read. A
third, design-patterns-rust, splits: its 32 md files name the pattern, its 112
`.rs` files hold the shape. A markdown-only pass misses the first two entirely
and half of the third.

  | Source                                   | Local path                                                    | Volume                                          | Role                                                                                                                                                                |
  | ---                                      | ---                                                           | ---                                             | ---                                                                                                                                                                 |
  | Community Patterns book                  | `~/Sources/patterns`                                          | 56 md / ~5.2k lines                             | primary (prose) — patterns, idioms, anti-patterns, functional, refactoring                                                                                          |
  | design-patterns-rust (VignetteLabs)      | `~/Sources/design-patterns-rust`                              | 32 md + 112 rs                                  | primary (prose + code) — 23 GoF patterns, runnable code per pattern                                                                                                 |
  | rust-best-practices                      | `~/Sources/rust-best-practices/site`                          | 21 md + 10 rs / ~2.3k lines                     | primary (prose) — discipline chapters of micro-rules                                                                                                                |
  | Rust API Guidelines                      | `~/Sources/api-guidelines`                                    | 17 md / ~2.6k lines                             | primary (prose) — checklist chapters                                                                                                                                |
  | Elements of Rust                         | `~/Sources/elements-of-rust`                                  | 1 md / 515 lines                                | primary (prose)                                                                                                                                                     |
  | Idiomatic Rust (Manning)                 | `~/Sources/idiomatic-rust-book`                               | 58 rs in 50 crates, ch02–ch10; README 183 lines | primary (**code-first**) — one crate per section: builder, newtypes, optional arguments, marker/extension/blanket traits, Deref misuse, unsafe policy, benchmarking |
  | Design Patterns & Best Practices in Rust | `~/Sources/Design-Patterns-and-Best-Practices-in-Rust`        | 124 rs, 8 thin md / 289 lines                   | primary (**code-first**) — ch1–ch13 example crates; mine the code, the READMEs are stubs                                                                            |
  | rust-analyzer style guide                | `~/Sources/rust-analyzer/docs/book/src/contributing/style.md` | 1166 lines / 51 headings                        | primary (prose, narrow) — one project's internal conventions; a specimen of large-codebase style, not an authority                                                  |
  | cheats.rs                                | `~/Sources/cheats.rs`                                         | HTML templates                                  | cross-check only — gap check on the finished ledger                                                                                                                 |

**Name correction:** the `design-patterns-rust` row's "VignetteLabs" label is
wrong — the checkout is RefactoringGuru's *Design Patterns in Rust* (Alexander
Fadeev); [[rust-idioms-ledger]] §References records the same correction.

Extraction set (8): every row above except cheats.rs.

`~/Sources` is read-only. Companion books in `~/Documents/Books/` are background
reading, not separate extraction targets. Translation `po/` directories are
ignored.

**Citing:** name the source and its chapter, book-section file, or crate path —
`patterns — src/anti_patterns/borrow_clone.md`, or
`idiomatic-rust-book — ch10/misusing-deref/src/main.rs`. A concept cited by only
one source is fine, but the ledger row carries a `single-source` marker so Wave
A's cheats.rs gap check looks hardest there.

## Working order per note

1. Claim a ledger row (`indexed → drafted`) — one row per agent, never a whole
   wave.
2. Read every source chapter the row cites before writing.
3. Draft to schema; write both snippets expecting them to compile.
4. Run the verify script; fix until green (`→ verified`).
5. `panache format` + `panache lint` the note, then commit (`→ committed`).
6. Stop-anytime is safe: the ledger row's status is the only checkpoint.

## Related

- [[rust-idioms]] — the project this recipe serves
- [[rust-idioms-ledger]] — backlog of rows this recipe processes

## References

Recipe frozen 2026-12-29 from run `2026-12-29-rust-idioms-patterns`
(`.agent-work/`, problem statement `problem.md`, status frozen). Source checkout
paths in the Source table above; upstream URLs recorded per note in each note's
`## Sources`.

---
status: evergreen
tags: [research]
updated: 2026-12-30
---

# Project: how do we collate nine Rust idiom sources into a write-time skill?

> TL;DR: closed 2026-12-30 — 161 atomic, compile-verified Rust idiom/pattern
> notes power the `rust-idioms` skill at `.agents/skills/rust-idioms/SKILL.md`.
> To *use* the corpus, enter at [[rust-idioms-moc]]; this note is its
> provenance.

## Question

How do we turn nine overlapping local sources (Community Patterns book,
design-patterns-rust, rust-best-practices, API guidelines, and five more, all in
`~/Sources` and catalogued in [[rust-idioms-recipe]] §Source table) into one
note per concept — each with a `Use when / avoid when` payload and a compiled
good/bad example pair — without baking the sources' heavy duplication into the
vault?

## Current answer

The frozen recipe: see [[rust-idioms-recipe]]. Summary —

- **Concept-first hybrid**: Wave A (the opening scan) indexes every source's
  rules into one deduplicated, tiered [[rust-idioms-ledger]]; waves 1–5 write
  one note per kept concept. Source notes are coverage maps only, never
  summaries.
- **Verified-only commits**: ledger statuses
  (`indexed → drafted → verified → committed`) carried the state wave to wave;
  only verify-green notes were committed.
- **Five themed waves** (error handling; ownership & types; API design; the
  Gang-of-Four (GoF) patterns; Community/FFI (foreign-function-interface)
  patterns), worked after a wave-0 that builds the snippet-compile script.
- **Skill shipped** (wave 6): `.agents/skills/rust-idioms/SKILL.md` triggers on
  writing/refactoring/reviewing Rust and names the 161 note slugs by wave — it
  retrieves notes, it does not restate rules.

## Evidence & runs

- Run `2026-12-29-rust-idioms-patterns` (explore + restructure; raw scratch in
  untracked `.agent-work/`)
- Eight extraction sources plus cheats.rs as cross-check, catalogued with
  measured volumes in [[rust-idioms-recipe]] §Source table; read-only checkouts
  in `~/Sources/`
- Volume census measured 2026-12-29 corrected an earlier misreading: two sources
  are **code-first** (`idiomatic-rust-book`,
  `Design-Patterns-and-Best-Practices-in-Rust` — guidance only in `.rs`) and a
  third (`design-patterns-rust`) splits its advice between markdown and code, so
  Wave A indexes Rust files as well as prose. The 150–250 candidate estimate
  predated the census; Wave A replaced it with measured counts (234 rows: 161
  kept, 73 cut).

## How it was built

Wave A scanned the eight extraction sources (plus cheats.rs as cross-check) into
the 234-row [[rust-idioms-ledger]]; waves 0–6 then ran off one line of task text
each — "per [[rust-idioms-recipe]], scope = ledger rows with wave=N" — because
the recipe, not a prompt, carries the contract.

  | Wave | Scope                                                    | Result                                                            | Date       |
  | ---- | -------------------------------------------------------- | ----------------------------------------------------------------- | ---------- |
  | A    | scan 8 sources + cheats.rs cross-check                   | 234 ledger rows: 161 kept, 73 cut with reasons                    | 2026-12-29 |
  | 0    | infrastructure                                           | snippet verify script + 2 pilot notes                             | 2026-12-29 |
  | 1    | error handling                                           | 16 notes                                                          | 2026-12-29 |
  | 2    | ownership & types                                        | 44 notes                                                          | 2026-12-29 |
  | 3    | API design                                               | 62 notes                                                          | 2026-12-30 |
  | 4    | GoF patterns                                             | 19 notes                                                          | 2026-12-30 |
  | 5    | Community & FFI                                          | 18 notes                                                          | 2026-12-30 |
  | 6    | skill                                                    | `.agents/skills/rust-idioms/SKILL.md`, retrieval-only             | 2026-12-30 |

Notes were written by serial worker subagents in batches of four (the local
model server serves one model at a time, so no parallel fan-out); every note
went verify-green (compile `-D warnings`, assertions run, `ignore` blocks fail
as declared), `panache format`, then the `pkm-note-review` gate before commit.
The verify script lives at `.agent-work/verify_snippets.py` (untracked scratch —
save it before cleaning if the contract will ever be enforced again). The
per-wave task file this section replaces is preserved in git history:
`git log --follow -- projects/rust-idioms/rust-idioms-tasks.md`.

## Done when

- [x] Ledger frozen after the Wave A scan; every source chapter maps to a ledger
  row or a cut-with-reason row (234 rows: 161 kept, 73 cut; 2026-12-29)
- [x] Every `core`/`useful` row has a note matching the recipe schema, passing
  the wave-0 verify script, citing ≥1 source chapter (waves 1–5 complete
  2026-12-30; histogram 161 `committed`)
- [x] `contested` rows show both positions with citations in their notes (29
  contested rows, all written up both-sides)
- [x] `rust-idioms` skill drafted from the recipe, pruned to patterns that
  actually appear in written code (wave 6, 2026-12-30:
  `.agents/skills/rust-idioms/SKILL.md`)

## Related

- [[rust-idioms-moc]] — the hub: every note grouped by the decision you are
  making, not the wave that produced it
- [[rust-idioms-recipe]] — the frozen working recipe (schema, verification
  contract, tiering rubric); the recipe the skill was drafted from
- [[rust-idioms-ledger]] — the backlog: one row per concept, source-mapped,
  including the 73 cut rows with reasons
- [[session-core]] — sibling Rust project that will consume the skill

## References

Source checkouts (local, read-only):
`~/Sources/{patterns, design-patterns-rust, rust-best-practices, api-guidelines, elements-of-rust, Design-Patterns-and-Best-Practices-in-Rust, idiomatic-rust-book, cheats.rs, rust-analyzer}`.
Canonical upstream URLs are recorded per note in each note's `## Sources`
section.

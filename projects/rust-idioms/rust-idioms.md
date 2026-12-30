---
status: growing
tags: [research]
updated: 2026-12-30
---

# Project: how do we collate nine Rust idiom sources into a write-time skill?

> TL;DR: done — 161 atomic, compile-verified Rust idiom/pattern notes power the
> `rust-idioms` skill at `.agents/skills/rust-idioms/SKILL.md`. The ledger is
> the state; any session can stop and resume where it left off.

## Question

How do we turn nine overlapping local sources (Community Patterns book,
VignetteLabs design-patterns, rust-best-practices, API guidelines, and friends
in `~/Sources`) into one note per concept — each with a `Use when / avoid when`
payload and a compiled good/bad example pair — without baking the sources' heavy
duplication into the vault?

## Current answer

The frozen recipe: see [[rust-idioms-recipe]]. Summary —

- **Concept-first hybrid**: Wave A indexes every source's rules into one
  deduplicated, tiered [[rust-idioms-ledger]]; waves 1–5 write one note per kept
  concept. Source notes are coverage maps only, never summaries.
- **Resumable by design**: [[rust-idioms-tasks]] + ledger statuses
  (`indexed → drafted → verified → committed`); only fully verified notes get
  committed.
- **Five themed waves** (error handling; ownership & types; API design; GoF
  patterns; Community/FFI patterns), worked after a wave-0 that builds the
  snippet-compile script.
- **Skill shipped** (wave 6): `.agents/skills/rust-idioms/SKILL.md` triggers on
  writing/refactoring/reviewing Rust and names the 161 note slugs by wave — it
  retrieves notes, it does not restate rules.

## Evidence & runs

- Run `2026-12-29-rust-idioms-patterns` (explore + restructure; lives in
  `.agent-work/` until Archive, which will promote artifacts and wire the MOC)
- Eight extraction sources plus cheats.rs as cross-check, catalogued with
  measured volumes in [[rust-idioms-recipe]] §Source table; read-only checkouts
  in `~/Sources/`
- Volume census measured 2026-12-29 corrected an earlier misreading: two sources
  are **code-first** (`idiomatic-rust-book`,
  `Design-Patterns-and-Best-Practices-in-Rust` — guidance only in `.rs`) and a
  third (`design-patterns-rust`) splits its advice between markdown and code, so
  Wave A indexes Rust files as well as prose. The 150–250 candidate estimate
  predates the census and is treated as unverified until Wave A counts for real.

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

- [[rust-idioms-recipe]] — the frozen working recipe (schema, verification
  contract, tiering rubric); the seed of the eventual skill
- [[rust-idioms-ledger]] — the backlog: one row per concept, source-mapped
- [[rust-idioms-tasks]] — wave checklists and current position
- [[session-core]] — sibling Rust project that will consume the skill

## References

Source checkouts (local, read-only):
`~/Sources/{patterns, design-patterns-rust, rust-best-practices, api-guidelines, elements-of-rust, Design-Patterns-and-Best-Practices-in-Rust, idiomatic-rust-book, cheats.rs, rust-analyzer}`.
Canonical upstream URLs are recorded per note in each note's `## Sources`
section.

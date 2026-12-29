---
status: growing
tags: [research]
updated: 2026-12-29
---

# Tasks: build the Rust idioms corpus, wave by wave

> TL;DR: the current position in [[rust-idioms]]. Wave A (scan) is next; each
> wave is one line of task text — "per [[rust-idioms-recipe]], scope = ledger
> rows with wave=N" — because the recipe, not a prompt, carries the contract.

## Where we are

Wave A (scan) complete: 8 extraction sources + cheats.rs cross-check scanned;
ledger holds 161 `indexed` rows and 73 recorded-and-cut rows (234 total), with
21 contested-register entries and per-source scan artifacts in
`.agent-work/waveA-scan/`. No notes written. **Next action: wave 0**
(infrastructure), then wave 1 (error handling, 17 rows).

## Wave A — scan → ledger (the only wave needing judgment about *shape*)

- [x] Index headings/rules from the 8 extraction sources into candidate rows
  (`~/Sources` paths in [[rust-idioms-recipe]] §Source table)
- [x] Index the two **code-first** sources as code — there is no prose to read:
  `idiomatic-rust-book` (50 crates, ch02–ch10) and
  `Design-Patterns-and-Best-Practices-in-Rust` (124 `.rs`, 289 markdown
  lines in the whole repo). Guidance lives in doc comments, `fn main`
  bodies, and the crate boundaries themselves.
- [x] Read both halves of `design-patterns-rust`: its 32 md files name each
  pattern, its 112 `.rs` files hold the shape — the prose alone yields a
  pattern blurb, not Rust. (Note: the checkout is
  fadeevab/Refactoring.Guru's repo, not VignetteLabs; rows cite the actual
  checkout — see ledger References.)
- [x] Dedupe: same rule under different names collapses to one row with all
  sources listed
- [x] Tier each row (`core`/`useful`/`marginal`); `marginal` → `cut` + reason
- [x] Assign wave 1–5 using the earliest-covering-wave tie-break
- [x] Mark `contested` and `single-source` flags; fill the contested register
- [x] Cross-check the finished ledger against cheats.rs; add rows for gaps it
  reveals, hardest on `single-source` rows (6 new rows, 11 audit cuts, and a
  corroborations/anchors table for the writing waves)
- [x] Update the status histogram with the real row count. The 150–250 candidate
  estimate is a pre-census guess from directory shapes, not a derived number
  — replace it with the count Wave A produces. (Census: 234 rows — 161 kept,
  73 cut.)

**Exit:** every chapter of the 8 extraction sources maps to a row or a cut row
(including the code-first crates); histogram reads `indexed` for all kept rows.

## Wave 0 — infrastructure

- [ ] `.agent-work/verify_snippets.py` implementing the recipe's verification
  contract exactly (self-contained blocks, `-D warnings` on idiomatic,
  `ignore` blocks need a `// fails:` line, run-where-behavior-matters)
- [ ] Prove the script on 2 pilot notes, one per hardest case: a normal idiom
  note and an anti-pattern note with one `ignore` block
- [ ] Confirm `panache format` does not rewrap fenced blocks (it must not)

**Exit:** script passes both pilots; a broken snippet fails loudly.

## Waves 1–5 — write the notes

Each wave: claim rows (`indexed → drafted`), read all cited chapters, draft to
schema, verify (`→ verified`), `panache format`/`lint`, commit (`→ committed`),
then wire the notes into `index.md` and a `rust` MOC once ≥5 notes exist.

- [ ] Wave 1 — error handling
- [ ] Wave 2 — ownership & types
- [ ] Wave 3 — API design
- [ ] Wave 4 — GoF patterns
- [ ] Wave 5 — Community & FFI patterns

Per-wave exit: no row in that wave below `verified`, and every committed note
cites ≥1 source chapter. Run `pkm-note-review` on the wave's diff before commit.

## Wave 6 — skill

- [ ] Draft `.agents/skills/rust-idioms/SKILL.md` from [[rust-idioms-recipe]],
  keeping only what the notes actually need
- [ ] Trigger wording keyed to writing/reviewing Rust; body points at the note
  slugs by wave rather than restating rules

**Exit:** skill fires on a Rust-writing task and names the right notes.

## Subagent guidance

Waves A and 1–5 parallelize by row, never by wave: hand each subagent the recipe
path plus a specific row list, and have it return drafted note text plus
verification output — it does not commit. Homelab serves one large or two small
models at a time, so cap fan-out at two.

## Related

- [[rust-idioms]] — project question and done-when
- [[rust-idioms-recipe]] — the frozen contract
- [[rust-idioms-ledger]] — the rows these waves consume

## References

Plan derived from run `2026-12-29-rust-idioms-patterns` (`.agent-work/`,
`problem.md` status frozen).

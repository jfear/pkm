---
status: growing
tags: [research]
updated: 2026-12-30
---

# Tasks: build the Rust idioms corpus, wave by wave

> TL;DR: the current position in [[rust-idioms]]. All waves are complete: 161
> committed notes and the `rust-idioms` skill; each wave is one line of task
> text — "per [[rust-idioms-recipe]], scope = ledger rows with wave=N" — because
> the recipe, not a prompt, carries the contract.

## Where we are

Wave A (scan) complete: 8 extraction sources + cheats.rs cross-check scanned;
Wave A left 161 kept rows — now 159 `indexed` + 2 `committed` — plus 73
recorded-and-cut rows (234 total), with 21 contested-register entries and
per-source scan artifacts in `.agent-work/waveA-scan/`. Wave 0 (infrastructure)
complete 2026-12-29: `.agent-work/verify_snippets.py` enforces the contract and
passed both pilot notes plus an 11-mode fault injection; `panache format`
confirmed fence-safe. Both pilots are promoted vault notes —
[[propagate-errors-with-question-mark]] and [[no-self-referential-structs]] —
their rows are the 2 `committed` rows (histogram: 159 indexed). Waves 1/2 skip
those rows.

Wave 1 (error handling) complete 2026-12-29: 16 rows written by four worker
batches of four (`.agent-work/wave1/` drafts), every note verify-green (compile
`-D warnings`, assertions run, `ignore` blocks fail as declared),
panache-formatted, then committed with the review gate. All three contested rows
([[concrete-error-types-not-erased]], [[panic-only-unrecoverable]],
[[unwrap-in-tiny-scopes]]) present both positions with citations. Histogram now
143 `indexed` + 18 `committed`. The note hub is [[rust-idioms-moc]], wired into
`index.md`; committed notes' slugs are now wikilinks everywhere, incl. the pilot
`## Related` lines.

Wave 2 (ownership & types) complete 2026-12-29: 44 rows written by eleven serial
worker batches of four (`.agent-work/wave2/` drafts — ivy serves one model at a
time, so no parallel fan-out this wave), every note verify-green (compile
`-D warnings`, assertions run, `ignore` blocks fail as declared),
panache-formatted. All three contested rows
([[prefer-mut-plumbing-over-rc-refcell]],
[[prefer-iterator-adapters-over-loops]],
[[treat-option-as-zero-or-one-iterator]]) present both positions with citations.
The MOC now groups wave-1 + wave-2 notes by decision, not wave. Histogram: 99
`indexed` + 62 `committed`.

Wave 3 (API design) complete 2026-12-30: 62 rows written by fifteen serial
worker batches of four plus a closing pair — sixteen batches
(`.agent-work/wave3/` drafts; ivy serves one model at a time, so no parallel
fan-out), every note verify-green (compile `-D warnings`, assertions run,
`ignore` blocks fail as declared), panache-formatted. All fifteen contested rows
present both positions with citations — the dyn-vs-generics cluster, the builder
cluster (including [[builder-setters-consume-self]] and the struct-update-syntax
alternative), methods-vs-free-functions, `new()`-vs-`Default`, panicking `From`,
eager `Copy`, Send+Sync absolutism, `impl Trait` vs newtype returns, and Any
downcasting. Wave-0 infrastructure extension: the verify script's `deps:`
mechanism was smoke-tested for the serde feature-gate row
(`#![allow(unexpected_cfgs)]` required in `feature = "…"` blocks). The MOC
acquires seven new decision sections (signatures, argument lists, construction,
conversions, trait design, API surface, module hygiene); histogram now 37
`indexed` and 124 `committed`.

Wave 4 (GoF patterns) complete 2026-12-30: 19 rows written by five serial worker
batches (`.agent-work/wave4/` drafts; ivy serves one model at a time, so no
parallel fan-out), every note verify-green (compile `-D warnings`, assertions
run, blocks single-file self-contained), panache-formatted. All seven contested
rows present both positions with citations — strategy as trait/closure vs the
abstract-class transliteration, skip-patterns-first (YAGNI vs design
vocabulary), Visitor legitimacy, closed state machines, the Bridge split (the
two books disagree with each other and internally), Mediator's ownership and its
shared-mutability tax, and the missing Template Method super-call. The MOC
acquires three GoF sections (creational, structural, behavioral); histogram now
18 `indexed` and 143 `committed`.

Wave 5 (Community & FFI) complete 2026-12-30: 18 rows written by five serial
worker batches (`.agent-work/wave5/` drafts; ivy serves one model at a time, so
no parallel fan-out), every note verify-green (compile `-D warnings`, assertions
run, `ignore` blocks fail as declared — none needed this wave; the
dangling-CString trap is honestly a warning, not a hard error, and the prose
says so), panache-formatted. FFI blocks link against real libc symbols
(`strlen`, `getcwd`) declared `extern "C"` — self-contained and runnable; the
async note hand-rolls a 12-line std executor instead of pulling tokio. The one
contested row ([[keep-lint-policy-out-of-crate-source]]) presents both positions
with citations. The MOC acquires five sections (unsafe code policy, crossing the
FFI boundary, crate structure and lint policy, metaprogramming, performance and
async) and two new iterator entries; histogram now 0 `indexed` and 161
`committed` — every kept ledger row is a note.

Wave 6 (skill) complete 2026-12-30: `.agents/skills/rust-idioms/SKILL.md`
drafted from [[rust-idioms-recipe]]. Trigger wording covers writing,
refactoring, and reviewing Rust; the body restates no rules — it lists all 161
committed slugs by wave (17 / 45 / 62 / 19 / 18, verified slug-for-slug against
the ledger) with a one-line topic hint per wave, and a five-step working
procedure: read every matched note in full before applying, cite slugs in review
feedback, treat the 29 contested notes as both-positions notes, use
[[rust-idioms-moc]] as the by-decision index, and fall back to the ledger's cut
rows before inventing advice. Everything the recipe carries for *producing*
notes (schema, verification contract, tiering, wave mechanics) is deliberately
absent — the skill only needs what consuming the notes requires.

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

- [x] `.agent-work/verify_snippets.py` implementing the recipe's verification
  contract exactly (self-contained blocks, `-D warnings` on idiomatic,
  `ignore` blocks need a `// fails:` line, run-where-behavior-matters).
  Extras found necessary: `ignore` blocks must *fail* to compile and the
  declared `// fails:` text is matched against real rustc output; fence
  attribute `run` plus auto-run of any block containing `assert*!`; unknown
  fence attributes are hard errors; `deps:` line in `## Sources` switches
  the build to cargo (smoke-tested with itoa).
- [x] Prove the script on 2 pilot notes, one per hardest case: a normal idiom
  note and an anti-pattern note with one `ignore` block. Pilots in
  `.agent-work/wave0/` (rows [[propagate-errors-with-question-mark]],
  [[no-self-referential-structs]]); the script caught two real bugs in pilot
  A (`io::Error` is not `PartialEq`; unread enum field under `-D warnings`).
  `.agent-work/wave0/faultcheck.md` breaks every contract clause (11 modes)
  and each fails loudly with an actionable message.
- [x] Confirm `panache format` does not rewrap fenced blocks (it must not).
  Confirmed byte-identical fences on both pilots (prose rewrap only); lint
  clean; re-verify after format passes.

**Exit:** script passes both pilots; a broken snippet fails loudly.

## Waves 1–5 — write the notes

Each wave: claim rows (`indexed → drafted`), read all cited chapters, draft to
schema, verify (`→ verified`), `panache format`/`lint`, commit (`→ committed`),
then wire the notes into `index.md` and a `rust` MOC once ≥5 notes exist.

**Unwritten-slug convention:** dead wikilinks are a review-gate BLOCK, so
`## Related` lines pointing at uncommitted ledger concepts cite the slug as
inline code marked *(unwritten)*. When you commit a note, convert every
backticked mention of its slug vault-wide into a wikilink (the pilot notes carry
six such mentions).

- [x] Wave 1 — error handling (16 notes, 2026-12-29; hub: [[rust-idioms-moc]])
- [x] Wave 2 — ownership & types (44 notes, 2026-12-29; hub:
  [[rust-idioms-moc]])
- [x] Wave 3 — API design (62 notes, 2026-12-30; hub: [[rust-idioms-moc]])
- [x] Wave 4 — GoF patterns (19 notes, 2026-12-30; hub: [[rust-idioms-moc]])
- [x] Wave 5 — Community & FFI patterns (18 notes, 2026-12-30; hub:
  [[rust-idioms-moc]])

Per-wave exit: no row in that wave below `verified`, and every committed note
cites ≥1 source chapter. Run `pkm-note-review` on the wave's diff before commit.

## Wave 6 — skill

- [x] Draft `.agents/skills/rust-idioms/SKILL.md` from [[rust-idioms-recipe]],
  keeping only what the notes actually need (2026-12-30; no
  schema/verify/tier content — retrieval and application only)
- [x] Trigger wording keyed to writing/reviewing Rust; body points at the note
  slugs by wave rather than restating rules (all 161 slugs listed verbatim,
  script-checked against the ledger's committed rows)

**Exit:** skill fires on a Rust-writing task and names the right notes.
Spot-checked retrieval: "public `fn` taking text" →
`accept-borrowed-types-in-signatures`; borrow-checker pressure →
`avoid-clone-to-satisfy-borrow-checker`, `use-mem-take-to-move-out-of-borrow`;
builder design → `use-builder-for-complex-construction`,
`builder-setters-consume-self`; `CString` across FFI →
`keep-cstring-alive-across-ffi-call`.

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

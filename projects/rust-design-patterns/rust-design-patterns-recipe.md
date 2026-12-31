---
status: evergreen
tags: [rust, design-patterns]
updated: 2026-12-31
---

# Recipe: one detailed reference note per design pattern, compile-verified

> TL;DR: the frozen working contract for the [[rust-design-patterns]] project —
> note schema, license firewall, verification, verdict rules, waves. Waves 0–7
> are complete (closed 2026-12-31, 36 notes); every section of this recipe got
> used, and it is kept as the schema any extension of the corpus follows.
> Derived from the frozen problem statement at
> `.agent-work/2026-12-30-rust-design-patterns/problem.md`. The rust-idioms
> recipe ([[rust-idioms-recipe]]) is the ancestor; where they differ, this file
> wins for this project.

## Scope

Human-readable reference: what each pattern's problem and shape were (OOP
origin) for the Gang-of-Four (GoF) patterns, how Rust renders it idiomatically,
and a verdict. Out of scope: agent write-time rules (the atomics in
[[rust-idioms-moc]] stay as they are, linked and never rewritten); non-GoF
catalogs (PoSA, *Pattern-Oriented Software Architecture*; EIP, *Enterprise
Integration Patterns*); migrating real codebases.

## Note schema

Filename: `<kebab-pattern>-in-rust.md` in `notes/` (vault-unique; e.g.
`singleton-in-rust.md`, `chain-of-responsibility-in-rust.md`).

```text
---
status: growing
tags: [rust, design-patterns]
updated: YYYY-MM-DD
---

# <GoF name> in Rust — <one-line verdict>

> TL;DR: the verdict in one sentence.

## The pattern (OOP origin)

### Intent        ← paraphrase of GoF, ≤1 tight paragraph
### Motivation    ← the problem it solved, smallest code sketch if useful
### Structure     ← ASCII box-drawing class sketch (roles + arrows); always
                    present unless the pattern is trivially one type
### Consequences  ← what it bought and cost in OOP; ≤1 paragraph

## The Rust rendering      ← idiomatic shape; ASCII diagram where structure is
                              the point; compiled snippet(s); explain *why* the
                              rendering takes this shape (traits/enums/ownership)
## When it earns its keep  ← concrete Rust triggers
## When the language ate it ← what replaces it; may be "nothing — it survives"
## Related                  ← [[skip-gof-patterns-rust-features-cover]], the
                              pattern's atomic counterpart(s), ≥2 sibling notes
## Rust-native candidates (wave 4 — FROZEN 2026-12-30; the curated row list is
in [[rust-design-patterns-ledger]] §Wave 4; the pool below is kept for
provenance only)

From Williams ch9–12: data flows downward, contained mutability,
modules-as-interfaces, pack lightly, newtype, parse-don't-validate, typestate,
sealed traits, function pipelines, generics as type classes, closure
parameters/capture semantics, `Result`/`Option` combinator patterns, RAII
guards, scoping blocks. From the Community book (not yet atomized): on-stack
dynamic dispatch, `mem::take/replace`, temporary mutability, privacy for
extensibility, constructor/default idioms, return-consumed-arg-on-error, optics.
Web staples to consider: handles/capabilities, ZST zero-value structs,
interior-mutability ladder, extension-trait pattern. Ecosystem lens:
[blessed.rs/crates](https://blessed.rs/crates) — the curated "crates for
experienced developers" index; use it to find the crate-shaped form of each
pattern (which de facto library embodies it, e.g. typed builders, lazy globals,
state-machine crates) so notes can point at ecosystem practice, not just std.
Curation rule: one note per pattern with the same schema minus the OOP-origin
section (replace it with "the problem in unidiomatic Rust").

## References               ← GoF bibliographic + ≥1 source backing the verdict
```

**Example domains (owner addendum, 2026-12-30).** The
`## The pattern (OOP origin)` sections keep the classic GoF vocabulary (GUI
widgets, maze, car, printer spool) — that is the history being taught. Snippets
in `## The Rust rendering` and `## When the language ate it` prefer **genomics /
bioinformatics** domains where they fit naturally (reads and filters, record/
index families, alignment configs, QC thresholds); never force the metaphor.
Snippets remain original writing from the concept — where a source's worked
example is canonical (e.g. the clone-a-circle demo), pick different values and
domain so the note is clearly independent, per the license firewall.

Length guidance: ~150–250 lines of body. Longer only when a genuinely distinct
second rendering (e.g. enum-vs-trait for Strategy) needs its own subsection.
Dead-in-Rust patterns get the same structure; their `Motivation` and
`When the language ate it` sections carry the weight.

### Verdict rules

- The title's em-dash clause **is** the verdict; TL;DR restates it.
- Where local sources disagree (the ledger marks the row ⚔), the note presents
  both positions with citations — never papers over. Mark the section
  `*(contested)*` as the atomics do.
- Verdicts are claims → cite-or-cut: every factual claim about what a pattern
  does/doesn't do in Rust needs a footnote to a source or a runnable snippet.

## License firewall (hard rules — the vault is public)

  | Source                                                  | License             | Allowed in notes                                                                                                                      |
  | ---                                                     | ---                 | ---                                                                                                                                   |
  | RefactoringGuru/design-patterns-rust                    | **CC BY-NC-ND 4.0** | Link + paraphrase of ideas **only**. Never copy its code or prose, not even adapted. Snippets are original, written from the concept. |
  | refactoring.guru site/book                              | CC BY-NC-ND         | Same: link + paraphrase.                                                                                                              |
  | Packt repo (Design-Patterns-and-Best-Practices-in-Rust) | MIT                 | Snippets adaptable with attribution line in `## References`.                                                                          |
  | Williams book (Packt, 2026)                             | © Packt             | Cite chapter/section titles; paraphrase; no long quotes.                                                                              |
  | rust-unofficial/patterns (Community book)               | MPL-2.0             | Attributed paraphrase; short quotes with citation.                                                                                    |
  | GoF 1994                                                | —                   | Bibliographic anchor (Intent/Structure vocabulary); paraphrase only.                                                                  |

Privacy: cite upstream URLs, never local paths (`~/Sources/...` never appears in
a committed note).

## Verification contract

Ancestor contract: [[rust-idioms-recipe]] §Verification contract, enforced by
the vendored copy `projects/rust-design-patterns/verify_snippets.py`.

- Every fenced Rust block: self-contained (`fn main`, no elision), compiles on
  current stable, edition 2021, std-only unless the note's `## References`
  declares a dependency via a `deps:` fragment.
- Every note carries at least one Rust block — even a dead-in-Rust pattern shows
  the living replacement (e.g. a `OnceLock` static); the verify script
  hard-fails a note with zero Rust blocks, and that is intended.
- Blocks containing `assert*!` are run and must exit 0.
- A block marked `ignore` must **fail** to compile and carry a
  `// fails: <error text>` line the script matches.
- Adapted in the vendored copy (done 2026-12-30): `deps:` fragments (a line
  naming the extra crates a note's snippets need) are collected from
  `## References` as well as `## Sources`, and `## The Rust rendering` is
  treated as the strict section (`-D warnings`) wherever `## Idiomatic` was in
  the ancestor schema.
- Wave-0 task (done 2026-12-30): the fence grammar now includes `warn` (=
  `-D warnings`; `ignore,warn` is a contradiction error). Mark every
  `## The Rust rendering` snippet `rust,warn` so showcase code is warning-free;
  the script also auto-strictens that section — the attribute states the intent.
- A ledger row reaches `verified` only when the script passes; nothing
  half-verified is committed.

## Citation minimums per note

1. GoF bibliographic line (identical in every note): Gamma, Helm, Johnson,
   Vlissides. *Design Patterns: Elements of Reusable Object-Oriented Software*.
   Addison-Wesley, 1994. ISBN 0-201-63361-2.
2. ≥1 source backing the Rust verdict (Williams chapter, RefactoringGuru
   directory link, Community-book page, or a web source — see the ledger row's
   source columns).
3. Attribution line for any adapted MIT-repo snippet.

## Waves and cadence

  | Wave | Content                                                                                                                                        | Batch size               |
  | ---  | ---                                                                                                                                            | ---                      |
  | 0    | Vendor verify script (done), `warn` fence attr (done)                                                                                          | —                        |
  | 1    | Creational: abstract-factory, builder, factory-method, prototype, singleton                                                                    | 1 batch of 5 (may split) |
  | 2    | Structural: adapter, bridge, composite, decorator, facade, flyweight, proxy                                                                    | 3–4 per batch            |
  | 3    | Behavioral: chain-of-responsibility, command, interpreter, iterator, mediator, memento, observer, state, strategy, template-method, visitor    | 3–4 per batch            |
  | 4    | Curate Rust-native candidate list with the owner → freeze (done 2026-12-30; 13 notes frozen into waves 5–7 in [[rust-design-patterns-ledger]]) | —                        |
  | 5    | Rust-native type system: typestate, newtype, parse-dont-validate, sealed-trait                                                                 | 1 batch of 4             |
  | 6    | Rust-native runtime: raii-guard, mem-take-replace, interior-mutability-ladder, on-stack-dynamic-dispatch                                       | 1 batch of 4             |
  | 7    | Rust-native composition: pipeline-composition, combinator-idioms, extension-trait, modules-as-interfaces, contained-mutability                 | 1 batch of 5             |

- MOC: create `notes/rust-design-patterns-moc.md` with the first wave-1 commit;
  update on every subsequent commit; cross-link from [[rust-idioms-moc]] and
  `index.md`.
- Review gate: every batch passes `pkm-note-review` (different model) before
  commit; commit trailers `agent: <model>` + `reviewed-by: <model>`.
- Interruptible: commit only `reviewed`+ rows; [[rust-design-patterns-ledger]]
  is the sole progress record — any session resumes from recipe + ledger alone.

## Ledger statuses

`indexed → drafted → verified → reviewed → committed` — the first three and the
last as in [[rust-idioms-ledger]] (which has no `reviewed` stage); `reviewed`
means the batch passed the `pkm-note-review` gate.

## References

- Gamma, Helm, Johnson, Vlissides. *Design Patterns: Elements of Reusable
  Object-Oriented Software*. Addison-Wesley, 1994. ISBN 0-201-63361-2.
- Evan Williams. *Design Patterns and Best Practices in Rust*. Packt Publishing,
  April 2026. ISBN 978-1-83620-947-8 (copyright page of the owner's copy); code:
  <https://github.com/PacktPublishing/Design-Patterns-and-Best-Practices-in-Rust>.
- Alexander Fadeev. Design Patterns in Rust (Refactoring.Guru):
  <https://github.com/RefactoringGuru/design-patterns-rust> (CC BY-NC-ND 4.0).
- rust-unofficial. *Patterns* (Community Patterns Idea Book):
  <https://github.com/rust-unofficial/patterns> (MPL-2.0).
- rust-lang. *Rust API Guidelines*:
  <https://github.com/rust-lang/api-guidelines> (MIT/Apache) — source key AG,
  used by `extension-trait-in-rust`.
- blessed.rs: *Crates for experienced Rust developers*:
  <https://blessed.rs/crates>.
- Frozen from run `2026-12-30-rust-design-patterns` (`.agent-work/`, problem
  statement `problem.md`, status frozen).

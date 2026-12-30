---
status: growing
tags: [research]
updated: 2026-12-30
---

# Project: what does each design pattern actually look like in Rust?

> TL;DR: open 2026-12-30 — write one detailed reference note per GoF pattern
> (all 23: full Intent/Motivation/Structure/Consequences, the idiomatic Rust
> rendering, and a verdict), then a curated Rust-native wave (typestate,
> newtype, parse-don't-validate, …). The contract is frozen in
> [[rust-design-patterns-recipe]]; backlog state is
> [[rust-design-patterns-ledger]].

## Question

What does each design pattern actually look like in Rust — written for a human
to read and consult: the pattern's original problem and shape (diagrammed in
ASCII), the idiomatic rendering with compiled snippets, and an honest verdict
including "the language ate this one" where true?[^1]

## Current answer

The frozen recipe: see [[rust-design-patterns-recipe]]. Summary —

- 23 notes, one per GoF pattern, named `<pattern>-in-rust.md`, each with the
  full GoF triple (Intent / Motivation / Structure / Consequences) before the
  Rust rendering + verdict section pair ("earns its keep" / "language ate it").
- Dead-in-Rust patterns get the same depth; the verdict *is* the content.
- Direct staged build (rust-idioms style, no multi-model loop); waves: 0
  tooling, 1 creational (5), 2 structural (7), 3 behavioral (11), then wave-4
  curation of the Rust-native list (Williams[^2] ch9–12 + Community book[^4] +
  web staples + the blessed.rs ecosystem lens[^5]), frozen into the ledger
  before Rust-native waves.
- Every batch passes the `pkm-note-review` gate; snippets compile-gated by the
  vendored `verify_snippets.py`.

How this differs from rust-idioms: that project shipped the agent-facing layer —
~30 atomic write-time rules ("Rendering GoF patterns" in [[rust-idioms-moc]]).
Those notes say *what to do at the keyboard*; nothing in the vault explains *the
patterns themselves* — origin, structure, consequences, and why the Rust
rendering takes the shape it does. This project writes that reference and
**links to** the atomics, never absorbs or rewrites them.

Sources and their licenses (local checkouts in read-only `~/Sources`):

  | Source                                                                                                           | Upstream                                                                                                                                    | License                    | Use rule                                                                 |
  | ---                                                                                                              | ---                                                                                                                                         | ---                        | ---                                                                      |
  | GoF patterns in Rust, runnable per pattern                                                                       | [RefactoringGuru/design-patterns-rust](https://github.com/RefactoringGuru/design-patterns-rust)                                             | **CC BY-NC-ND 4.0**        | reference only — never copy code/prose into the vault; link + paraphrase |
  | Evan Williams, *Design Patterns and Best Practices in Rust*, Packt, Apr 2026, ISBN 978-1-83620-947-8 — code repo | [PacktPublishing/Design-Patterns-and-Best-Practices-in-Rust](https://github.com/PacktPublishing/Design-Patterns-and-Best-Practices-in-Rust) | MIT (repo); © Packt (book) | repo snippets adaptable with attribution; book prose paraphrase-only     |
  | Community Patterns book                                                                                          | [rust-unofficial/patterns](https://github.com/rust-unofficial/patterns)                                                                     | MPL-2.0                    | attributed paraphrase; small quotes OK                                   |
  | GoF original (not on disk)                                                                                       | Gamma, Helm, Johnson, Vlissides, *Design Patterns*, Addison-Wesley, 1994, ISBN 0-201-63361-2                                                | —                          | bibliographic anchor for Intent/Structure; always paraphrase             |
  | Refactoring.Guru book (on disk, PDF/EPUB)                                                                        | refactoring.guru                                                                                                                            | CC BY-NC-ND                | accessible secondary for the OOP triple; link + paraphrase               |
  | Ecosystem lens for wave 4                                                                                        | [blessed.rs/crates](https://blessed.rs/crates)                                                                                              | —                          | find the crate-shaped form of each pattern; cite per-note                |

Corrections over the rust-idioms-era notes: the GoF code repo is
**RefactoringGuru/design-patterns-rust** (README: "all 23 classic GoF design
patterns" — the repo actually ships code for 22; **Interpreter has no
directory**), authored by Alexander Fadeev; its license is CC BY-NC-ND, which
the earlier run's source table did not record.[^3]

## Evidence & runs

- Explored and frozen 2026-12-30 in
  `.agent-work/2026-12-30-rust-design-patterns/problem.md` (scratch, untracked).
- Backlog: [[rust-design-patterns-ledger]] (23 GoF rows + 13 frozen Rust-native
  rows).
- Book TOC (per-pattern chapters) and licenses verified against the local
  checkouts and the PDF copyright page 2026-12-30.

## Done when

- [ ] 23 GoF notes committed, each per the recipe template, snippets verified,
  verdicts cited (⚔ rows showing both positions).
- [ ] `notes/rust-design-patterns-moc.md` exists, wired into `index.md` and
  cross-linked from [[rust-idioms-moc]].
- [x] Rust-native candidate list curated with the owner and frozen; Rust-native
  waves planned in the ledger. (2026-12-30: 13 notes frozen into waves 5–7 —
  type system / runtime & state / composition & modules.)

## Related

- [[rust-design-patterns-recipe]] — the frozen working contract
- [[rust-design-patterns-ledger]] — resumable backlog
- [[rust-idioms-moc]] — the agent-facing layer this reference complements

## References

[^1]: Gamma, Helm, Johnson, Vlissides. *Design Patterns: Elements of Reusable
    Object-Oriented Software*. Addison-Wesley, 1994. ISBN 0-201-63361-2.

[^2]: Evan Williams. *Design Patterns and Best Practices in Rust*. Packt
    Publishing, April 2026. ISBN 978-1-83620-947-8.
    <https://github.com/PacktPublishing/Design-Patterns-and-Best-Practices-in-Rust>

[^3]: Alexander Fadeev. *Design Patterns in Rust* (Refactoring.Guru).
    <https://github.com/RefactoringGuru/design-patterns-rust> (CC BY-NC-ND 4.0).

[^4]: rust-unofficial. *Patterns* (Community Patterns Idea Book).
    <https://github.com/rust-unofficial/patterns> (MPL-2.0).

[^5]: *Crates for experienced Rust developers*. <https://blessed.rs/crates>.

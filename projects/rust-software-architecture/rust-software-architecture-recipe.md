---
status: evergreen
tags: [rust, software-architecture]
updated: 2026-12-31
---

# Recipe: one reference note per software architecture, compile-gated and repo-cited

> TL;DR: the frozen working contract for the [[rust-software-architecture]]
> project — note schema, license firewall, verification, verdict rules, waves.
> Derived from the frozen problem statement at
> `.agent-work/2026-12-31-rust-software-architecture/problem.md`. The
> rust-design-patterns recipe ([[rust-design-patterns-recipe]]) is the ancestor;
> where they differ, this file wins for this project.

## Scope

Human-readable reference: for each of 13 architectures — the problem it solves
and what it costs, its dependency rule or invariant, the smallest idiomatic Rust
shape, where it verifiably shows up in real code, when NOT to use it, and how it
differs from its neighbors. Out of scope: agent write-time rules (the atomics in
[[rust-idioms-moc]] stay as they are, linked and never rewritten); GoF patterns
([[rust-design-patterns]]); microservices/serverless/SOA/web-only MVC; ECS; the
session-core daemon design itself ([[session-core-rust-architecture]] — link,
apply, never re-litigate).

## Backlog (frozen)

Thirteen designs, one note each, plus one comparison note and the MOC:

  | Design                            | Note slug                            |
  | ---                               | ---                                  |
  | Functional core, imperative shell | `fcis-in-rust.md`                    |
  | Hexagonal (ports & adapters)      | `hexagonal-in-rust.md`               |
  | Core + thin clients (topology)    | `core-plus-thin-clients-in-rust.md`  |
  | Pipes and filters                 | `pipes-and-filters-in-rust.md`       |
  | Elm architecture (TEA/MVU)        | `elm-architecture-in-rust.md`        |
  | Actor / single writer             | `actor-single-writer-in-rust.md`     |
  | Layered                           | `layered-in-rust.md`                 |
  | Clean                             | `clean-architecture-in-rust.md`      |
  | Onion                             | `onion-in-rust.md`                   |
  | Vertical slice                    | `vertical-slice-in-rust.md`          |
  | Sans-I/O                          | `sans-io-in-rust.md`                 |
  | Plugin / microkernel              | `plugin-microkernel-in-rust.md`      |
  | Event sourcing + CQRS             | `event-sourcing-cqrs-in-rust.md`     |
  | Dependency-rule family compared   | `dependency-rule-family-compared.md` |
  | MOC with consult table            | `software-architecture-moc.md`       |

Layered/Hexagonal/Onion/Clean are one dependency-rule family: each keeps its own
note but defers the "how is this different from the other three" prose to the
comparison note (one or two sentences plus the link). "Core + thin clients" is a
topology, not a peer design — its note says which of the others fit inside it
and how.

## Note schema

Filename: `<slug>.md` per the backlog table, in `notes/` (vault-unique).

```text
---
status: growing
tags: [rust, software-architecture]
updated: YYYY-MM-DD
---

# <Design> — <one-line verdict>

> TL;DR: the verdict in one sentence.

## The design (origin)   ← who named it, when, the problem it was answering;
                           ASCII box-drawing structure diagram (canonical per
                           AGENTS.md) unless trivially one type
## The dependency rule   ← the invariant stated in one paragraph; if the
                           design has no enforceable rule, saying so IS the
                           content of this section
## The Rust Shape        ← smallest idiomatic rendering: traits, enums, crate
                           or module layout; compiled snippet(s), `rust,warn`;
                           explain WHY Rust takes this shape (ownership,
                           traits, no DI container needed). Running example
                           (below) where it fits
## Where it shows up     ← ≥2 real-repo citations: upstream URL + file path at
                           the recorded commit (see Verification); README
                           claims are claims — Cargo.toml/imports decide
## When NOT to use it    ← concrete costs and failure modes; which tool shapes
                           it never fits
## Neighbors            ← differs-from / combines-with; family overlap defers
                           to [[dependency-rule-family-compared]]
## Related              ← ≥2 sibling corpus notes + the existing vault notes
                           listed on the ledger row
## References           ← original publication + ≥1 source backing the verdict
```

Length guidance: ~150–250 lines of body; the topology and comparison notes may
run longer.

**Running example.** A FASTQ-filter-with-QC-summary tool is the shared example
in `## The Rust Shape` wherever the design genuinely applies to it (FCIS,
hexagonal, pipes-and-filters, layered, core+clients, vertical slice, plugin).
Where it does not fit (TEA, Sans-I/O, actor, event sourcing), pick a better
scenario — never force the metaphor, and never let a forced example carry a
verdict.

### Verdict rules

- The title's em-dash clause **is** the verdict; TL;DR restates it.
- A verdict may conclude **the brand adds nothing** — "plain modules and traits
  already do this" (the rust-design-patterns "language ate it" analog). A note
  whose answer is "marketing, but here's the salvageable core" is a passing
  note.
- Where sources disagree, mark the section `*(contested)*` and present both
  positions with citations — never paper over.
- Verdicts are claims → cite-or-cut: every factual claim needs a footnote or a
  runnable snippet.

## License firewall (hard rules — the vault is public)

Audited at wave-0 clone time; commits live in
[[rust-software-architecture-ledger]].

  | Source class                                                                                                                         | License                    | Allowed in notes                                                                          |
  | ---                                                                                                                                  | ---                        | ---                                                                                       |
  | **Unlicensed repos**: todo-cli-rs, rust-onion-example, clean-architecture-with-rust, funkyrust, sans-io-example, vertical-slice-rust | none (all rights reserved) | **Link + paraphrase only.** Read structure, cite paths; never copy or adapt code or prose |
  | All MIT / MIT-Apache / ISC / Unlicense repos (the rest)                                                                              | permissive                 | Structure readable; adapted snippets need an attribution line in `## References`          |
  | Architecture originals (Cockburn, Palermo, Martin, Fowler, Bogard, Williams talk, Elm guide)                                         | —                          | Bibliographic anchors; paraphrase only                                                    |
  | fastp (C++)                                                                                                                          | MIT                        | Internals study; attribute any adapted idea                                               |

Default rule for anything cloned later without a license file: **link +
paraphrase only**. `## The Rust Shape` snippets are always original writing from
the concept — never transplants.

Privacy: cite upstream URLs, never local paths (`~/Sources/...` never appears in
a committed note).

## Verification contract

Ancestor contract: [[rust-design-patterns-recipe]] §Verification contract,
enforced by the vendored copy
`projects/rust-software-architecture/verify_snippets.py` (adapted 2026-12-31:
`## The Rust Shape` is the strict section, `-D warnings`).

- Every fenced Rust block: self-contained (`fn main`, no elision), compiles on
  current stable, edition 2021, std-only unless the note's `## References`
  declares `deps:` crates.
- Every note carries ≥1 Rust block — including the topology and comparison
  notes; the script hard-fails a note with zero blocks, by design.
- Blocks with `assert*!` are run and must exit 0.
- A block marked `ignore` must **fail** to compile and carry a
  `// fails: <error text>` line the script matches.
- Mark every `## The Rust Shape` snippet `rust,warn` (states intent; the script
  auto-strictens the section anyway).
- **Repo-cite contract** (new vs ancestor): every `## Where it shows up`
  citation names upstream URL, file path, and the commit recorded on the ledger
  row; the path must exist in the `~/Sources` checkout at that commit. The
  review gate spot-checks each batch's cites by opening the actual files.

A ledger row reaches `verified` only when the script passes **and** its repo
cites have been opened; nothing half-verified is committed.

## Citation minimums per note

1. The design's original publication (paper/talk/site) — bibliographic.
2. ≥2 repo citations at ledger commits backing `## Where it shows up`.
3. ≥1 source backing the verdict itself.
4. Attribution line for any adapted permissively-licensed snippet.

## Waves and cadence

  | Wave  | Content                                                                                                                   | Batch                       |
  | ---   | ---                                                                                                                       | ---                         |
  | 0     | Done 2026-12-31: cloned + license-audited 32 repos (index updated), vendored verify script, froze recipe + ledger         | —                           |
  | 1     | FCIS, hexagonal, core+thin-clients; create `software-architecture-moc.md` + consult table, wire `index.md`                | 1 batch of 3 + MOC          |
  | 2     | Pipes and filters, TEA, actor/single-writer                                                                               | 1 batch of 3                |
  | 3     | Dependency-rule family comparison first, then layered, clean, onion                                                       | comparison, then batch of 3 |
  | 4     | Vertical slice, Sans-I/O                                                                                                  | 1 batch of 2                |
  | 5     | Plugin/microkernel, event sourcing + CQRS                                                                                 | 1 batch of 2                |
  | Close | MOC consult table final, all forward links resolved, cross-link from [[rust-idioms-moc]] and [[rust-design-patterns-moc]] | review gate + final commit  |

- **Forward links:** wikilinks to later-wave slugs are allowed from wave 1 on
  (e.g. wave-1 hexagonal → the wave-3 comparison note); every one must resolve
  by Close. `undefined-references` is ignored vault-wide, so the LSP won't nag;
  the ledger tracks the obligation.
- Review gate: every batch passes `pkm-note-review` (different model) before
  commit; commit trailers `agent: <model>` + `reviewed-by: <model>`.
- Interruptible: commit only `reviewed`+ rows;
  [[rust-software-architecture-ledger]] is the sole progress record — any
  session resumes from recipe + ledger alone.

## Ledger statuses

`indexed → drafted → verified → reviewed → committed`, as in
[[rust-design-patterns-ledger]]: `indexed` = sources cloned and audited;
`verified` = verify script passes and repo cites opened; `reviewed` = the batch
passed `pkm-note-review`.

## References

- Frozen from run `2026-12-31-rust-software-architecture` (`.agent-work/`,
  problem statement `problem.md`, status frozen).
- Research seed: `.agent-work/rust-architecture-kagi.md` (Kagi brief,
  2026-12-31).
- Ancestor: [[rust-design-patterns-recipe]] (schema, firewall, verification);
  [[rust-idioms-recipe]] (grandancestor).

---
status: evergreen
tags: [research]
updated: 2026-12-31
---

# Project: which software architectures should I know, and what does each look like in Rust?

> TL;DR: closed 2026-12-31 — a consultable reference corpus, one note per
> architecture: the design's origin and promise, its dependency rule, the
> smallest idiomatic Rust shape (compile-gated), real-repo file citations at
> recorded commits, and an honest verdict including "the brand adds nothing"
> where true. Enter at [[software-architecture-moc]]; this note is provenance.

## Question

Which software architectures should I know — mostly for CLI tools (often
bioinformatics), increasingly for one core with CLI, agent and GUI clients —
when does each pay off, and what does each look like written idiomatically in
Rust?[^1]

## Current answer

Answered 2026-12-31 by the corpus itself: [[software-architecture-moc]] is the
front door — pick the tool shape you are actually building and start at the note
its consult table names. In summary:

- 13 designs, one note each; Layered/Hexagonal/Onion/Clean are one
  dependency-rule family whose overlap [[dependency-rule-family-compared]]
  settles, and "core + thin clients" is the topology everything else fits
  inside, not a peer.
- The finding that repeats across notes: the architecture is the dependency
  arrows, and in Cargo an arrow is only compiler-visible at a crate edge; side
  effects belong at the boundary — FCIS, hexagonal ports, and Sans-I/O are the
  same wall seen from three doors.
- Where true, the brand adds nothing: several notes conclude plain modules and
  traits already do the named job, and every note's *When NOT to use it* section
  is as load-bearing as its pitch.
- The practical shortlist for CLI/bioinformatics tools growing one core with
  several faces: [[fcis-in-rust]] by default, [[pipes-and-filters-in-rust]] for
  streams, [[hexagonal-in-rust]] when a second driver is real,
  [[plugin-microkernel-in-rust]] for third-party code,
  [[event-sourcing-cqrs-in-rust]] only when someone will query the history, and
  [[core-plus-thin-clients-in-rust]] the day the second face arrives.

The frozen recipe: see [[rust-software-architecture-recipe]]; progress and all
cite corrections: [[rust-software-architecture-ledger]].

Shape (frozen from the explore phase):

- 13 designs from the compiled research brief, one note each; Layered,
  Hexagonal, Onion and Clean additionally share
  [[dependency-rule-family-compared]] and lean on it for their overlap. "Core +
  thin clients" is the topology the others fit inside, not a peer.
- Staged direct build (rust-idioms / rust-design-patterns style): one model at a
  time, waves, `pkm-note-review` gate per batch — **no** five-phase multi-model
  run.
- Verification: smallest-shape snippets compile
  (`projects/rust-software-architecture/verify_snippets.py`); structural claims
  cite real file paths at recorded commits in read-only `~/Sources` checkouts;
  README architecture claims are claims until `Cargo.toml` and imports confirm
  them.
- No standalone capstone app: the FASTQ-filter-with-QC-summary scenario is the
  running example inside notes where it fits, substituted honestly where it does
  not.

How this differs from the siblings: [[rust-idioms]] ships agent write-time
rules; [[rust-design-patterns]] covers object-level patterns (GoF +
Rust-native). Neither covers *application structure* — where dependencies point,
where side effects live, how state changes, how many clients share one core.
This project writes that reference and links to both, never absorbing or
rewriting them. The [[session-core]] research already settled one concrete
instance (single-writer core, commands in / revisioned state out); the Actor and
Core+thin-clients notes apply and link it, never re-litigate it.

## Sources

Local checkouts in read-only `~/Sources` (shallow, single commit; commit
recorded in the ledger). Licenses audited at clone time, wave 0.

  | Source                                                                                                                                                                                                                                                                                                 | License                               | Use rule                                                                          |
  | ---                                                                                                                                                                                                                                                                                                    | ---                                   | ---                                                                               |
  | Architecture originals (Cockburn, Palermo, Martin, Fowler, Bogard, Williams talk, Elm guide)                                                                                                                                                                                                           | —                                     | Bibliographic anchors; paraphrase only                                            |
  | Example repos (permissive): hexarch, dddrs, crux, ractor, kameo, cqrs, tui-realm, paraseq, extism, nushell, jj, codex, rust-sdk, blueprint-hexagonal-rust, rust-cli-starter, func-core-feature-example, first-the-filter-then-the-generator, cookiecutter-rust-actix-clean-architecture, nu_plugin_bio | MIT / Apache-2.0 / MIT-Apache / BSD-3 | Structure readable; snippets adaptable with attribution                           |
  | Copyleft examples: **buckpal-rust (AGPL-3.0)**, **helix (MPL-2.0)**                                                                                                                                                                                                                                    | AGPL / MPL                            | Describe structure, cite paths; never adapt their code                            |
  | ripgrep                                                                                                                                                                                                                                                                                                | Unlicense/MIT                         | Same; layout cited, not copied                                                    |
  | quinn, str0m                                                                                                                                                                                                                                                                                           | MIT OR Apache-2.0                     | Sans-I/O production evidence                                                      |
  | awesome-sans-io                                                                                                                                                                                                                                                                                        | CC0                                   | Index only                                                                        |
  | fastp                                                                                                                                                                                                                                                                                                  | MIT (C++)                             | Pipeline-internals study; benchmark target                                        |
  | **Unlicensed** (all-rights-reserved): todo-cli-rs, rust-onion-example, clean-architecture-with-rust, funkyrust, sans-io-example, vertical-slice-rust                                                                                                                                                   | none                                  | **Link + paraphrase only** — read structure, cite paths; never copy or adapt code |

Corrections over the research brief ([.agent-work/rust-architecture-kagi.md]):
`veeso/tui-realm` (the brief's `veso/` is a typo); `blueprint-hexagonal-rust`
carries MIT/Apache-2.0 in its `LICENCE` file; `paraseq` and `nu_plugin_bio`
declare MIT in `Cargo.toml` despite no license file; six of the brief's repos
have **no license at all** — the firewall table above governs. The wave-0
license audit itself was corrected on 2026-12-31 (eleven rows; notably
buckpal-rust is AGPL-3.0 and helix MPL-2.0, not MIT) — see
[[rust-software-architecture-ledger]] §License audit corrections.

## References

[^1]: Problem statement frozen 2026-12-31 at
    `.agent-work/2026-12-31-rust-software-architecture/problem.md` (run
    `2026-12-31-rust-software-architecture`); research seed:
    `.agent-work/rust-architecture-kagi.md`.

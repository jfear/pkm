---
status: evergreen
tags: [rust, software-architecture]
updated: 2026-12-31
---

# Ledger: software-architecture reference backlog

> TL;DR: the durable state of [[rust-software-architecture]]. Wave 0 complete
> 2026-12-31 — all 32 repos cloned and license-audited (audited column corrected
> same day, see §License audit corrections), verify script vendored, recipe
> frozen. Wave 1 (fcis, hexagonal, core+thin-clients, MOC) **committed**
> 2026-12-31 — snippets pass the script, all repo cites opened, review gate PASS
> (Inkling-2-Mini; nits fixed same day). Wave 2 (pipes-and-filters,
> elm-architecture, actor-single-writer) **committed** 2026-12-31 — script
> passes, all cites opened, review gate BLOCK once (mislabeled paraseq
> `Reader::iter()` — fixed to `RecordSet::iter()`), then PASS (Inkling-2-Mini; 6
> nits fixed same day, see §wave-2 correction). Wave 3 (comparison + layered,
> clean, onion) **committed** 2026-12-31 — script passes, all cites opened,
> review gate PASS-NITS (Inkling-2-Mini; dead Fowler Layers cite replaced with
> the live bliki pattern, cleancoder endpoint UNVERIFIED-host, see §wave-3 cite
> corrections). Wave 4 (vertical slice, Sans-I/O) **committed** 2026-12-31 —
> script passes, all cites opened, review gate PASS-NITS (Inkling-2-Mini; 3 nits
> fixed same day — machine-vs-driver comment scope in the snippet, quote
> capitalization + missing `readme.md` path in the awesome-sans-io cite, TL;DR
> phrasing; see §wave-4 cite corrections — the gate could not fetch, so the
> three web originals (Bogard 2018, Firezone 2024, sans-io.readthedocs.io 2016)
> are recorded UNVERIFIED-by-gate, not contradicted; each was fetched and opened
> during authoring). Wave 5 (plugin/microkernel, event-sourcing + CQRS)
> **committed** 2026-12-31 — script passes, all repo cites opened, web originals
> fetched and opened during authoring, review gate BLOCK once (cqrs read side:
> the per-event `update` hook is `View<A>`, not `Query<A>` — fixed), then PASS
> (Inkling-2-Mini; nits fixed same day — demo `domain/` subdir path, extism
> `allowed_paths` WASI opt-in phrasing, `EngineInterface` + stdin-EOF citations,
> index.md wave staleness; see §wave-5 cite notes). **Close complete**
> 2026-12-31 — consult table final, forward links all resolve, sibling MOCs
> cross-linked, project note carries the answer (§Close). ⚠U = source is
> unlicensed: link-and-paraphrase only. ⚠C = copyleft: structure readable, cites
> fine; never adapt code.

## Source keys (cloned wave 0, 2026-12-31; commit = the shallow HEAD)

  | Key        | Repo (`~/Sources/…`)                          | Commit    | License (re-audited 2026-12-31)                            |
  | ---        | ---                                           | ---       | ---                                                        |
  | ripgrep    | BurntSushi/ripgrep                            | `496a9db` | Unlicense OR MIT                                           |
  | hexarch    | howtocodeit/hexarch                           | `522c4a2` | MIT (README-only checkout; guide code on other branches)   |
  | cli-st     | nachog00/rust-cli-starter                     | `475c22d` | MIT                                                        |
  | todo ⚠U    | rafafrdz/todo-cli-rs                          | `07d7b2b` | none                                                       |
  | blp-hex    | fteychene/blueprint-hexagonal-rust            | `ab6a8af` | MIT/Apache-2.0                                             |
  | dddrs      | iktakahiro/dddrs                              | `435f182` | MIT                                                        |
  | onion ⚠U   | pocket7878/rust-onion-example                 | `bf79c8a` | none                                                       |
  | cookcc     | microsoft/cookiecutter-rust-actix-clean-arch  | `9cedb0a` | MIT                                                        |
  | flosse ⚠U  | flosse/clean-architecture-with-rust           | `3a2f2ba` | none                                                       |
  | buckpal ⚠C | schneidersteve/buckpal-rust                   | `7999ad3` | **AGPL-3.0** (LICENSE; ledger wave-0 said MIT — wrong)     |
  | funky ⚠U   | imjacobclark/funkyrust                        | `916010c` | none                                                       |
  | fcf        | ricofritzsche/func-core-feature-example       | `75986f0` | MIT                                                        |
  | ftg        | Ragnagrok/first-the-filter-then-the-generator | `5fa8b81` | MIT                                                        |
  | asansio    | FalkWoldmann/awesome-sans-io                  | `4164b0d` | CC0 (license file; wave-0 said ISC — wrong)                |
  | sio ⚠U     | k0nserv/sans-io-example                       | `2ba2cbb` | none                                                       |
  | quinn      | quinn-rs/quinn                                | `72f03d4` | MIT OR Apache-2.0                                          |
  | str0m      | algesten/str0m                                | `c574b80` | MIT OR Apache-2.0                                          |
  | tui-r      | veeso/tui-realm                               | `c840d1a` | MIT                                                        |
  | crux       | redbadger/crux                                | `158a3a6` | Apache-2.0                                                 |
  | ractor     | slawlor/ractor                                | `f6ea770` | MIT                                                        |
  | kameo      | tqwewe/kameo                                  | `1b6bffb` | MIT OR Apache-2.0                                          |
  | cqrs       | serverlesstechnology/cqrs                     | `a3d19ee` | Apache-2.0                                                 |
  | paraseq    | noamteyssier/paraseq                          | `f562038` | MIT                                                        |
  | fastp      | OpenGene/fastp                                | `7281c11` | MIT (C++)                                                  |
  | nush       | nushell/nushell                               | `d747907` | MIT                                                        |
  | extism     | extism/extism                                 | `1a5bde1` | BSD-3-Clause                                               |
  | npbio      | euphrasiologist/nu_plugin_bio                 | `49ab341` | MIT                                                        |
  | vslice ⚠U  | akachida/vertical-slice-rust                  | `b037aaa` | none                                                       |
  | jj         | jj-vcs/jj                                     | `4aa458e` | Apache-2.0                                                 |
  | helix ⚠C   | helix-editor/helix                            | `ffcec2e` | **MPL-2.0** (file-level copyleft; wave-0 said MIT — wrong) |
  | codex      | openai/codex                                  | `cfbdbdc` | Apache-2.0                                                 |
  | acp-sdk    | agentclientprotocol/rust-sdk                  | `6356767` | Apache-2.0                                                 |

## License audit corrections (2026-12-31, wave 1 authoring)

Re-checked every key against its `LICENSE`/`LICENCE` file and `Cargo.toml` while
opening cites. The wave-0 audit table was wrong on eleven rows (jj, helix,
codex, acp-sdk, crux, cqrs, buckpal, extism, quinn, str0m, asansio); the
corrected column above is now the record. No row changes firewall *class* except
the two ⚠C entries: **buckpal-rust is AGPL-3.0 and helix is MPL-2.0** — wave-3
(buckpal) and any helix cite: describe structure, cite paths, never adapt code.
The six ⚠U unlicensed repos re-confirmed license-free.

Web originals (no checkout; cite by URL): Cockburn hexagonal, Palermo onion,
Uncle Bob clean, Fowler presentation/domain/data + EventSourcing, Bogard
vertical slice, Destroy All Software *Boundaries*, Elm guide, ryhl.io *tokio
actors*, EIP pipes-and-filters, Firezone *sans-IO* post, ccd-akademie
comparison, nushell plugin docs, zellij plugin docs, ratatui TEA page, rust-cqrs
docs.

## Rows

Status flow `indexed → drafted → verified → reviewed → committed`
([[rust-software-architecture-recipe]] §Ledger statuses).

### Wave 1 — FCIS, hexagonal, core + thin clients

  | Note (slug)                    | Sources                                                                                     | Must link                                                                                                  | Status    |
  | ---                            | ---                                                                                         | ---                                                                                                        | ---       |
  | fcis-in-rust                   | ftg, fcf, funky ⚠U                                                                          | [[parse-dont-validate-in-rust]], [[pipeline-composition-in-rust]]                                          | committed |
  | hexagonal-in-rust              | blp-hex, cli-st, todo ⚠U (hexarch: README-only at `522c4a2`, cited as article pointer only) | [[adapter-in-rust]], [[modules-as-interfaces-in-rust]], [[in-process-transport-test-seam]]                 | committed |
  | core-plus-thin-clients-in-rust | jj, helix ⚠C, codex, acp-sdk, crux, flosse ⚠U                                               | [[session-core-rust-architecture]], [[daemon-attach-or-start-handshake]], [[rust-gui-framework-tradeoffs]] | committed |
  | software-architecture-moc      | —                                                                                           | wired from `index.md`; consult table finalized at Close 2026-12-31 (§Close)                                | committed |

### Wave 2 — dataflow and state

  | Note (slug)                 | Sources                   | Must link                                                               | Status    |
  | ---                         | ---                       | ---                                                                     | ---       |
  | pipes-and-filters-in-rust   | paraseq, fastp, nush, ftg | [[pipeline-composition-in-rust]], [[per-connection-queue-backpressure]] | committed |
  | elm-architecture-in-rust    | tui-r, crux               | [[rust-gui-framework-tradeoffs]]                                        | committed |
  | actor-single-writer-in-rust | ractor, kameo             | [[session-core-rust-architecture]], [[command-in-rust]]                 | committed |

Wave-2 cite-framing correction (2026-12-31, authoring): the ftg article's
"filter" is a **verification gate for AI code generation**, not the EIP
Pipes-and-Filters filter — fetched and confirmed. The note cites ftg only for
the pure per-message stage shape (`step`), states the correction in-text, and
makes no EIP claim from the repo name or title.

### Wave 3 — the dependency-rule family

  | Note (slug)                     | Sources                                     | Must link                                | Status    |
  | ---                             | ---                                         | ---                                      | ---       |
  | dependency-rule-family-compared | dddrs, buckpal, cookcc, flosse ⚠U, onion ⚠U | [[prefer-small-single-purpose-crates]]   | committed |
  | layered-in-rust                 | ripgrep, jj                                 | [[modules-as-interfaces-in-rust]]        | committed |
  | clean-architecture-in-rust      | buckpal, cookcc, flosse ⚠U                  | [[command-in-rust]], [[adapter-in-rust]] | committed |
  | onion-in-rust                   | dddrs, onion ⚠U                             | [[prefer-small-single-purpose-crates]]   | committed |

Wave-3 cite corrections (2026-12-31, authoring + gate): martinfowler.com/
eaaCatalog/layers.html does not exist — the living anchor for presentation/
domain/data layering is the bliki pattern *Presentation Domain Data Layering*,
and open-vs-closed layering belongs to Buschmann et al. (POSA 1, 1996), not to a
PoEAA pattern page. blog.cleancoder.com serves the Clean-essay endpoint as a 404
from some networks although its own index links the `.html` href; the gate
flagged the live endpoint UNVERIFIED (content confirmed verbatim via search
caches, not contradicted) and the footnotes carry a transparency clause —
re-check the host (or add an archive permalink) at Close. buckpal-rust
provenance stated as "Inspired by thombergs/buckpal" per its README, not a
Martin port.

### Wave 4 — grouping and protocols

  | Note (slug)            | Sources                       | Must link                         | Status    |
  | ---                    | ---                           | ---                               | ---       |
  | vertical-slice-in-rust | fcf, vslice ⚠U, todo ⚠U       | [[modules-as-interfaces-in-rust]] | committed |
  | sans-io-in-rust        | sio ⚠U, quinn, str0m, asansio | [[parse-dont-validate-in-rust]]   | committed |

Wave-4 cite-framing corrections (2026-12-31, authoring): two README claims did
not survive opening the tree. (1) akachida/vertical-slice-rust announces
"Vertical Slice Architecture … plus a basic CQRS" but at `b037aaa` the tree is
layer-first (`application`/`domain`/`infrastructure`/`presentation` plus
generated `entity`/`migration` crates) with the feature axis nested one level
down; the note cites it as the honorary grade — one file per command/query,
layer gates intact — and says so in-text. (2) The sans-io claim belongs to
**quinn-proto**, not the tokio-based `quinn` crate; the workspace README itself
splits them (proto = no-I/O state machine, quinn = the async driver "used by
most developers"), and the note cites the split rather than calling quinn
sans-io wholesale.

### Wave 5 — extension and history

  | Note (slug)                 | Sources             | Must link                                                                | Status    |
  | ---                         | ---                 | ---                                                                      | ---       |
  | plugin-microkernel-in-rust  | nush, npbio, extism | [[child-process-kill-semantics]]                                         | committed |
  | event-sourcing-cqrs-in-rust | cqrs, codex         | [[session-core-rust-architecture]], [[snapshot-attach-not-event-replay]] | committed |

Wave-5 cite notes (2026-12-31, authoring): (1) martinfowler.com/bliki/
Plugin.html does not exist (404 — same trap as the wave-3 Layers page); the
plugin note anchors on the POSA 1 **Microkernel** pattern (Buschmann et al.,
1996, pp. 171–192; pattern statement verified against the publisher-indexed
description) plus the Extism docs, and cites no dead URL. (2) The Extism
announcement post and the CQRS bliki page carry no visible publication date; the
notes assert none (the CQRS page itself links Greg Young's 2010-02-16 summary).
(3) The event-sourcing row designates `cqrs`; the note also cites **codex**
`cfbdbdc` (`codex-rs/rollout`: JSONL rollout records; "resume and projection use
the same item decoder") as second-repo evidence of the log-as-truth shape
outside business CRUD — cross-row cite, file opened. (4) Nushell's plugin stop
is cooperative by its own comment ("We don't try to kill the process … It should
exit soon after", `nu-plugin-engine/src/persistent.rs`, plus the idle-GC thread
in `gc.rs`); the note frames [[child-process-kill-semantics]] as the gap between
"should exit" and a guarantee, not as a claim that nushell runs the kill ladder.
(5) Gate-found: the first draft fed committed events to "`Query<A>` processors
whose only mutation hook is `fn update`" — `src/query.rs` actually splits
`Query<A>` (`async fn dispatch`, framework-called) from `View<A>` (the
materialized-view `update` hook); corrected in-text and in footnote [^3].
Extism's filesystem claim tightened the same way: withheld at the core ABI,
opt-in WASI mounts via the manifest's `allowed_paths`.

## Close (2026-12-31)

- Consult table finalized: every tool shape in scope has exactly one starting
  row, no wave markers left; the MOC is evergreen and remains the front door.
- Forward-link sweep: every `[[slug]]` in all fourteen notes and the MOC
  resolves; vault-wide duplicate-name check clean.
- Sibling cross-links: [[rust-idioms-moc]] and [[rust-design-patterns-moc]] each
  gained a Related line pointing here (this corpus is the application- structure
  level those two assume and never cover).
- Clean-essay host re-checked (wave-3 obligation): blog.cleancoder.com still
  404s from the author's network and Wayback holds no snapshot of the article
  page; live search indexes serve the page at the canonical `.html` URL with the
  Dependency Rule text verbatim. Both notes carrying that footnote —
  [[clean-architecture-in-rust]] and [[dependency-rule-family-compared]] —
  updated to the re-check wording; the citation stands bibliographic,
  corroborated and never solely sourced (the 2017 book carries the rule).
- Project note [[rust-software-architecture]] now carries the Current answer and
  is evergreen; `index.md` records the project closed. All fifteen backlog rows
  from [[rust-software-architecture-recipe]] are `committed`.

## Notes for wave authors

- Citations: upstream URL + path at the table's commit; open the file, don't
  trust the README ([[rust-software-architecture-recipe]] §Verification
  contract).
- ⚠U repos: structure may be described and paths cited; zero code or prose
  copied.
- Running example: FASTQ filter + QC summary where it fits, honest substitute
  where it doesn't.
- The MOC's consult table (tool shape → recommended starting architecture) is
  the corpus's front door; update it every wave, finalize at Close.

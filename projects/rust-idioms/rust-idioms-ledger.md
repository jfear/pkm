---
status: seed
tags: [research]
updated: 2026-12-29
---

# Ledger: Rust idiom concepts, deduplicated backlog

> TL;DR: the durable state of [[rust-idioms]]. One row per distinct concept;
> claim a row, follow [[rust-idioms-recipe]], move its status. Any session stops
> and resumes here — read the status histogram, pick the lowest-status wave.

## How to use this

- **Wave A** (scan) appends rows: dedupe across sources, set tier, wave, flags.
- **Waves 1–5** (writing) move `status` only:
  `indexed → drafted → verified → committed`. A row is never deleted; `marginal`
  rows are kept as the audit trail of what was seen and deliberately dropped.
- `status` of a `marginal` row is `cut` — recorded with a reason, never written
  up.

## Columns

  | Column  | Meaning                                                              |
  | ---     | ---                                                                  |
  | Concept | note slug once written (kebab-case, vault-unique)                    |
  | Rule    | the imperative title, or the topic if not yet phrased as a rule      |
  | Tier    | `core` / `useful` / `marginal` per the recipe rubric                 |
  | Wave    | 1–5 per the recipe's wave table (tie-break = earliest covering wave) |
  | Sources | `code:<path>` refs into `~/Sources`, `;` separated                   |
  | Flags   | `contested`, `single-source`, `anti-pattern`                         |
  | Status  | `indexed` / `drafted` / `verified` / `committed` / `cut`             |

## Status histogram

  | Status    | Rows |
  | --------- | ---- |
  | indexed   | 0    |
  | drafted   | 0    |
  | verified  | 0    |
  | committed | 0    |
  | cut       | 0    |

## Rows

Populated by the Wave A scan (see [[rust-idioms-tasks]]). Format:

```text
| concept-slug | Rule as imperative title | core | 1 | code:rust-best-practices/site/src/error-and-panic-discipline.md | contested | indexed |
```

## Contested register

Where sources disagree, the note must present both positions. Populated by Wave
A; candidates already noticed during exploration: `unwrap()`/`expect()` in
binary vs library code, `dyn Trait` vs generics for extension points, and
`Rc<RefCell<T>>` acceptability.

  | Concept   | Positions | Sources |
  | --------- | --------- | ------- |
  | *(empty)* |           |         |

## Related

- [[rust-idioms]] — the project
- [[rust-idioms-recipe]] — schema, tiers, waves, verification contract
- [[rust-idioms-tasks]] — checklists per wave

## References

Derived from the eight extraction sources plus cheats.rs as cross-check, per
[[rust-idioms-recipe]] §Source table.

---
status: growing
tags: [running-log]
updated: YYYY-MM-DD
---

# Round-robin proposal: <question as a question>

> TL;DR: <why this question deserves multiple independent model passes>

## Question

<One sentence. If it needs three, split the run.>

## Answered when

- <observable condition — e.g. "we can rank the three candidate causes with
  citations" — one per bullet>

## Lineup

  | Model | Size class | Rationale |
  | --- | --- | --- |
  | <model-id> | large | <why this model adds a distinct perspective> |
  | <model-id> | small | <cheap/diverse pass> |

Capacity: the inference host runs one large or two small models at a time — runs
are sequential unless two smalls fit together.

## Scope guards

- Models see ONLY `prompt.md` — no vault context, no other results.
- Outputs land in `results/` verbatim; critique happens only in `verify.md`.

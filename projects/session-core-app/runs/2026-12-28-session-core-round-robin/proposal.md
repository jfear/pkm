---
status: growing
tags: [running-log]
updated: 2026-12-28
---

# Round-robin proposal: how should a Rust app with one session core and GUI/CLI/agent front ends be architected?

> TL;DR: the design space (GUI framework × RPC protocol × concurrency model) is
> large and every choice carries vendor risk; independent model passes surface
> disagreements worth reading before any code is written.

## Question

What crate-level architecture, JSON-RPC transport/framing, and GUI framework
best satisfy four usage stories (GUI, CLI, agent-driving-live-GUI, headless
agent) for a Rust genomics-visualization application?

## Answered when

- Each model proposes a concrete workspace/crate layout with dependency rules
- Each model specifies the protocol mechanics for async jobs, event streaming,
  and multi-client view state (or argues against them)
- Each model recommends one of the five candidate GUI frameworks with reasoning
  tied to "thousands of custom-drawn 2D objects"
- Disagreements between models are enumerable for `verify.md`

## Lineup

  | Model          | Size class | Rationale                                                              |
  | ---            | ---        | ---                                                                    |
  | `qwen38-flash` | large      | primary deep pass on architecture                                      |
  | `inkling`      | small      | cheap divergent pass; different training mix may challenge assumptions |

A third, independent-family model may be added later as a separate run; it is
not part of this lineup.

Capacity: the inference host runs one large or two small models at a time — runs
are sequential.

## Scope guards

- Models see ONLY `prompt.md` — no vault context, no other results.
- Outputs land in `results/` verbatim; critique happens only in `verify.md`.
- The owner's draft design ([[session-core-architecture]]) is deliberately NOT
  shared with the models — it is the counterparty to their answers in
  `verify.md`.

---
status: seed
tags: [running-log]
updated: YYYY-MM-DD
---

# Model run: <run-id> — <model alias>

- Model: `<served-model-id>` (local inference host)
- Date: YYYY-MM-DD
- Prompt file: `prompt.md` in this run directory, given verbatim in a fresh
  context
- Raw transcript sha256: `<sha256 of the pre-format transcript>`

## Run mechanics

Not part of the answer; recorded because it affects interpretation.

  | Item             | Value                                                         |
  | ---              | ---                                                           |
  | Sampling         | `temperature: X`, `max_tokens: N`, non-streaming              |
  | Server reasoning | enabled / disabled, `reasoning-effort: high` (server default) |
  | Tokens           | prompt N · completion N (reasoning N)                         |
  | Finish reason    | `stop` / `length`                                             |
  | Trimming         | none — full assistant body below                              |

The transcript is verbatim except for `panache format` whitespace (table
padding, rule length, rewrapping); the sha256 above is of the pre-format
original. An empty answer (`finish_reason: length`, `content: ""`) means the
model spent the whole budget on hidden reasoning — raise `max_tokens` and re-run
instead of accepting it.

## Prompt

> <verbatim prompt used>

## Raw output

<the assistant message body, unedited>

## Assessment

Deferred: in a round-robin run, critique happens only in `verify.md`. A
standalone run (no siblings) may fill this in here instead.

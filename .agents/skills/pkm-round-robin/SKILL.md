---
name: pkm-round-robin
description: Multi-model round-robin research runs in the pkm vault — one
  prompt, several local models, then synthesis. Use when asked to run a question
  across models, start/continue a round-robin run, aggregate model outputs, or
  work in projects/<topic>/runs/. Mirrors the OpenSpec artifact lifecycle
  (proposal → tasks → results → verify) with plain files.
---

# PKM round-robin runs

Spec-driven multi-model research, OpenSpec-style: each **run** is a directory of
durable artifacts with checkboxes; you always act on the first missing or
unchecked item. No CLI — plain files, checked by reading.

A run lives at `projects/<topic>/runs/<run-id>/` where `<run-id>` is
`YYYY-MM-DD-<kebab-slug>` (today's date + short question slug). Unique:
`find ~/Projects/pkm -name '<run-id>'` before creating.

## Artifacts (create in this order — do not skip ahead)

  | File                 | Mirrors           | Content                                                                             |
  | ---                  | ---               | ---                                                                                 |
  | `proposal.md`        | openspec proposal | WHY: the question, what "answered" looks like, model lineup, capacity note          |
  | `prompt.md`          | spec contract     | The single verbatim prompt every model receives. Frozen after the owner approves it |
  | `tasks.md`           | openspec tasks    | Checkbox per model run + synthesis task, from `assets/tasks.md`                     |
  | `results/<model>.md` | —                 | Raw output per model, from vault `templates/model-run.md`                           |
  | `verify.md`          | openspec verify   | The synthesis: agreement, disagreement, unique claims, verdict                      |

Templates for these are in this skill's `assets/` directory.

## Phase detection (run this first, every invocation)

1. If the requester named a run, `cd` there; else list in-flight runs:
   `rg -l '\- \[ \]' ~/Projects/pkm/projects/*/runs/*/tasks.md` and confirm
   which to work on (or create a new one via the propose phase below).
2. The phase is decided by what is missing, in artifact order:
   - no `proposal.md` → **propose**
   - no `prompt.md` (or proposal just changed) → **freeze prompt**
   - unchecked task boxes → **run** the next one
   - all model runs checked, no `verify.md` → **synthesize**
   - `verify.md` exists and checked → **close**

## Propose

1. Draft `proposal.md` from `assets/proposal.md`: question in one sentence;
   "answered when" as observable bullets; lineup chosen against the local
   constraint — the inference host runs **one large model or two small at a
   time**, so the lineup is sequential unless two smalls fit.
2. Draft `prompt.md` — self-contained (a model with no other context must be
   able to answer it); include the question, any shared context block, and a
   request for the model to list its sources.
3. Write `tasks.md` from `assets/tasks.md`: one box per model run, one final
   synthesis box. Ask the owner to approve proposal + prompt before any run
   executes; freeze the prompt in git once approved.

## Run (one unchecked box at a time)

1. Ask the owner to load the target model on the inference host (or use the
   homelab swap flow if invoked from `~/Projects/homelab`). Confirm loaded.
2. Send `prompt.md` **verbatim** to that model. Save the raw answer to
   `results/<model-id>.md` from vault `templates/model-run.md` — verbatim body,
   trimming only boilerplate preambles, and note any trimming.
3. Do not critique or edit the output in its result file. Mark the box done
   (`N.M` per tasks.md numbering). Next model = the owner swaps, then re-invoke.

## Synthesize (verify.md)

1. Re-read all `results/*.md`. Write `verify.md` from `assets/verify.md`:
   - **Agree**: claims ≥2 independent models make (strength signal)
   - **Disagree**: contested claims — these are the actual research findings
   - **Unique**: single-model claims worth chasing (verify before trusting)
   - **Confabulated/dead**: citations that do not check — spot-fetch up to 3 per
     model; flag unverifiable as UNVERIFIED
   - **Verdict**: the current best answer, feeding the project's
     `Current answer` section
2. Graduate durable insight into a `notes/` note (run the `pkm-note-author`
   skill; cite runs by wikilink) and update `index.md`/project. Mark the
   synthesis box done.

## Close

1. Run the `pkm-note-review` gate over all changed vault files.
2. Commit: one commit for results (trailer per model, e.g. `model-run: <id>`),
   one for the synthesis (`reviewed-by:` per gate verdict).

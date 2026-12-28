---
name: pkm-round-robin
description: Multi-model round-robin research runs in the pkm vault — one
  prompt, several local models, then synthesis. Use when asked to run a question
  across models, start/continue a round-robin run, aggregate model outputs, or
  work in projects/<topic>/runs/. OpenSpec-style lifecycle (proposal → frozen
  prompt → results → verify) with plain files; state is read from the
  filesystem, never from checklists.
---

# PKM round-robin runs

Spec-driven multi-model research, OpenSpec-flavored: each **run** is a directory
of durable artifacts. There is no task checklist — the directory listing *is*
the state.

A run lives at `projects/<topic>/runs/<run-id>/` where `<run-id>` is
`YYYY-MM-DD-<kebab-slug>`. Unique: `find ~/Projects/pkm -name '<run-id>'` before
creating.

## Artifacts

  | File                 | Mirrors           | Content                                                                    |
  | ---                  | ---               | ---                                                                        |
  | `proposal.md`        | openspec proposal | WHY: the question, what "answered" looks like, model lineup, capacity note |
  | `prompt.md`          | spec contract     | The single verbatim prompt every model receives. Frozen once committed     |
  | `results/<model>.md` | —                 | Raw output per model, from vault `templates/model-run.md`                  |
  | `verify.md`          | openspec verify   | The synthesis: agreement, disagreement, unique claims, verdict             |

Templates live in this skill's `assets/` directory.

## Phase detection (run this first, every invocation)

1. If the requester named a run, use it; else list runs and their state:
   `ls ~/Projects/pkm/projects/*/runs/*/` and confirm which to work on (or
   create a new one).
2. State is what exists, in artifact order:
   - no `proposal.md` → **propose**
   - proposal exists, prompt not yet committed → **freeze prompt**
   - lineup from proposal.md incomplete in `results/` → **run** the missing
     model(s)
   - all results present, no `verify.md` → **synthesize**
   - `verify.md` present → **close** (or closed, if committed)

## Propose

1. Draft `proposal.md` from `assets/proposal.md`: question in one sentence;
   "answered when" as observable bullets; lineup chosen against the local
   constraint — the inference host runs **one large model or two small at a
   time**, so the lineup is sequential unless two smalls fit.
2. Draft `prompt.md` — self-contained (a model with no other context must be
   able to answer it); include the question, any shared context block, and a
   request for the model to list its sources.
3. The owner approves proposal + prompt; **committing the prompt freezes it** —
   never edit `prompt.md` after its first commit (a changed question is a new
   run).

## Run (one model at a time)

1. Ask the owner to load the target model on the inference host (or use the
   homelab swap flow if invoked from `~/Projects/homelab`). Confirm loaded.
2. Send `prompt.md` **verbatim** to that model. Save the raw answer to
   `results/<model-id>.md` from vault `templates/model-run.md` — verbatim body,
   trimming only boilerplate preambles, and note any trimming.
3. Do not critique or edit the output in its result file. Next model = the owner
   swaps, then re-invoke. A result file's existence marks the step done;
   re-running a model means deliberately replacing its file.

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
   skill; cite runs by wikilink), update the project's `Current answer` and
   `index.md`.

## Close

Run the `pkm-note-review` gate over all changed vault files, then commit: one
commit for results (trailer per model, e.g. `model-run: <id>`), one for the
synthesis (`reviewed-by:` per gate verdict). A committed `verify.md` is the
closed marker.

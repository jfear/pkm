---
name: pkm-loop
description: Run the model-answer loop (phase 3) of a pkm research run. Answer
  mode — when a session is opened with "Read and respond to the prompt at
  <path>/prompt.md", research and answer it as the model, writing a dated,
  model-named answer file. Driver mode — report which models have answered a
  run, reprint the handoff line, or note missing answers.
---

# PKM loop (phase 3)

The owner pastes the frozen prompt into fresh sessions, one per model. Run from
the vault root so handoff paths resolve. Two modes; pick by how you were
invoked.

## Answer mode (you are the answering model)

Triggered by a handoff line naming a `prompt.md` path.

1. Read `prompt.md` at that path. Answer exactly what it asks. You have no other
   context and must not seek any — do not read the rest of the vault or the run
   directory beyond that file. (A session opened in the vault may auto-load
   `AGENTS.md` as project instructions; treat it only as house rules, never as
   problem context.)
2. Do the research the prompt calls for (web search, fetching sources). Follow
   its output requirements: reasoning shown, citations given, inference labeled.
3. Write your complete answer to `<run-dir>/answers/YYYY-MM-DD-<model-slug>.md`
   using `.agents/skills/pkm-loop/assets/answer.md` (create `answers/` if
   missing). `<model-slug>`: your current model id in lowercase,
   non-alphanumerics collapsed to `-` (check the `PI_MODEL` environment
   variable; state your served model id in the file header even if it is unknown
   to you). Do not truncate the answer "for brevity" unless the prompt asked for
   brevity.
4. Touch nothing else: never edit `prompt.md`, other answers, or any tracked
   vault file; never commit.
5. Reply to the owner: the path you wrote and a one-line statement of your
   position. Remind them: swap models and repeat with the same handoff line, or
   when done, run **pkm-summarize** on the run.

## Driver mode (owner asks about the loop)

1. `ls .agent-work/`; pick the run (confirm if ambiguous);
   `ls <run-dir>/answers/`.
2. Report which models have answered, one line per file. If none, reprint the
   handoff block (see pkm-prompt step 5; create `answers/` if missing).
3. With ≥ 2 answers, suggest **pkm-summarize**. Re-running a model is the
   owner's call: the later file simply replaces the earlier one's role — say
   which file you are counting.

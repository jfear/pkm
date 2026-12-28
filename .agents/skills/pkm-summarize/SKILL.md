---
name: pkm-summarize
description: Synthesize all model answers of a pkm research run (phase 4)
  against the frozen prompt — agreements, disagreements, spot-checked
  citations, and one coherent final answer that attributes positions to
  models. Use when asked to summarize, validate, compare, or synthesize a
  run's model answers, e.g. after pointing a fresh session at prompt.md and
  the answers directory.
---

# PKM summarize (phase 4)

Run from the vault root. Read-only over the vault; produces a draft `summary.md`
in the run directory. Best run in a fresh context with no stake in any answer,
but any session that can read the run works.

## Gather

1. Locate the run (confirm if ambiguous). Read `prompt.md` and every
   `answers/*.md`. Fewer than two answers → warn that agreement signals are
   meaningless and confirm before proceeding.

## Compare

2. The prompt's numbered questions are the spine. Per question, sort claims:
   - **Agree** — ≥2 models say it independently. Strength signal *only when
     sourced*; unsourced agreement can be shared training bias, so note whether
     each agreement carries citations.
   - **Disagree** — conflicting claims; these are the actual findings. Give each
     side's argument fairly; do not force a winner where evidence is thin.
   - **Unique** — single-model claims worth chasing; carry as unverified.
3. Verify: spot-fetch up to 3 citations per answer file. Contradicted → flag and
   keep the contradiction visible; dead link or unverifiable → mark UNVERIFIED.
   Cite-or-cut applies to your own final answer too: sourced or labeled
   inference, never silent assertion.

## Write

4. Fill `.agents/skills/pkm-summarize/assets/summary.md` at
   `<run-dir>/summary.md`:
   - TL;DR — the best current answer in 1–2 sentences.
   - Per question — one coherent answer, attributing positions inline ("Model-A
     and Model-B hold X; Model-C dissents Y"). Coherent does not mean averaged:
     where one model is better supported, follow the support.
   - Agreements / disagreements / unique-claims tables and the citation-check
     table.
   - Next steps; and a **To graduate** list — which durable insights belong in
     `notes/` at Archive (one proposed note title per insight) and what updates
     the project's *Current answer*.
5. Iterate with the owner until they call it right. Then suggest: "Run
   **pkm-archive** on `<run-id>`."

## Do not

- Edit `prompt.md` or any answer file — you judge, you do not rewrite.
- Write tracked vault files; that is Archive's job.

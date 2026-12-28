---
name: pkm-explore
description: Start the explore phase (1) of a pkm research run — propose a
  problem, then get relentlessly interrogated until it is a clear problem
  statement with answerable open questions. Use when asked to "explore" a
  topic or problem, start a research run, think through or stress-test how a
  problem is framed, e.g. "I want to explore <topic> with these <details>".
---

# PKM explore (phase 1)

Run from the vault root. Goal: not to answer. Convert a fuzzy topic into a
problem statement (`.agent-work/<run-id>/problem.md`) sharp enough that a
stranger could research it. This is the owner's thinking made precise —
interrogation is the product.

## Start

1. Take the topic + details. Propose `<run-id>` = `YYYY-MM-DD-<kebab-slug>`;
   confirm it is new: `ls .agent-work/`. `mkdir -p .agent-work/<run-id>`.
2. If an existing run directory matches the topic, ask whether to continue it
   instead of opening a new one.
3. Copy `.agents/skills/pkm-explore/assets/problem.md` into the run directory
   immediately; it is a live scratchpad, not a final report. Update sections as
   answers land and append a dated line to `## Session log` at each phase of
   understanding.

## Interrogate

Relentless but structured. Ask **one question at a time** (two only when
inseparable), then wait. Do not propose solutions and do not start researching.
Rotate through these, skipping whatever the details already answered:

1. **Decision** — what will you do differently based on the answer? A question
   with no consequence is curiosity; write it down as one, in out-of-scope.
2. **Words** — which terms are fuzzy, and what do they mean *here*? Offer a
   definition, get yes/no.
3. **Known** — what has been tried, decided, or ruled out already? Anything a
   remote researcher would waste effort rediscovering belongs in Context.
4. **Constraints** — hard limits (technology, time, money, homelab capacity: one
   large model or two small at a time) separated from preferences.
5. **Assumptions** — play devil's advocate: "what if the opposite were true?"
   Surface each implicit assumption into the doc, marked confirmed or
   unverified.
6. **Decomposition** — when the topic hides several questions, list them; prune
   ones with no consequence or out of scope, recording why.
7. **Answered** — force observable criteria: "what would an answer have to say
   for you to reply 'that's it'?"

Push back on vagueness whenever it appears ("fast enough — for what, measured
how?"). When the owner is stuck, offer a steelman or an alternative framing to
react against — the point is sharpening their thinking, not running a scripted
interview.

## End

1. Finalize `problem.md`; re-read it top to bottom. Every open question must be (a)
   answerable by a fresh agent with no other context and (b) tied to the
   decision. Set `status: frozen`.
2. Summarize the framing in 3–5 lines. Then suggest: "Run **pkm-prompt** on
   `<run-id>` to draft the research prompt."

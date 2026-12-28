---
name: pkm-prompt
description: Draft and freeze the research prompt (phase 2) of a pkm research
  run from an explored problem.md, plus the handoff line the owner pastes into
  fresh model sessions. Use when asked to "create a prompt", draft or freeze
  the research prompt, or turn exploration into a prompt for research agents,
  typically right after pkm-explore.
---

# PKM prompt (phase 2)

Run from the vault root. Turn `.agent-work/<run-id>/problem.md` into
`prompt.md`: one self-contained prompt every model receives verbatim, plus the
handoff line for the loop phase.

## Draft

1. Locate the run: if none was named, `ls .agent-work/` and confirm which. No
   `problem.md`? If exploration happened in this conversation, offer to draft
   `problem.md` from it first; otherwise point at **pkm-explore**.
2. Copy `.agents/skills/pkm-prompt/assets/prompt.md` to `<run-dir>/prompt.md`
   and fill it:
   - **Mission + Context** copied/adapted from `problem.md`. A model with *no
     other context and no vault access* must be able to answer. Self-test: every
     proper noun, abbreviation, and "as we discussed" in the draft needs a
     referent a stranger could resolve.
   - **Questions** verbatim-numbered from `problem.md`'s Open questions, order
     kept; each independently answerable. Multi-question prompts are fine —
     Archive splits documents by sub-question when warranted.
   - **Output requirements**: show reasoning, not just conclusions; cite sources
     where a claim rests on external or recent knowledge (cite-or-cut) using
     inline footnotes `[^1]` plus a closing `## Sources` list
     `[^1]: <author, title, URL>`; mark inference as inference; say what would
     confirm or refute uncertain points; list what they would investigate next.
   - **Answered looks like** from `problem.md`.
3. Iterate with the owner. Editing is free until freeze.

## Freeze

4. When the owner approves (or says "freeze it"): the file is **frozen** — mark
   it read-only (`chmod 444 .agent-work/<run-id>/prompt.md`). Never edit a
   frozen `prompt.md`; a changed question is a new run (new `<run-id>`, copy
   `problem.md` in, re-run this skill). Announce the freeze in your reply.

## Handoff

5. End with a copy-paste block for the owner to use in each fresh session:

   ```text
   Read and respond to the prompt at
   .agent-work/<run-id>/prompt.md
   Then write your complete answer to
   .agent-work/<run-id>/answers/<YYYY-MM-DD>-<your-model-slug>.md
   ```

   The handoff assumes each fresh session starts in the vault root (project
   root). Create the empty `answers/` directory now. Note the lineup constraint:
   the homelab serves one large model or two small at a time — sessions run
   sequentially, swapping models between them.

## Do not

- Answer the questions yourself, or smuggle your own opinions into the Context
  section.
- Reference vault paths, other run files, or "the attached" material inside the
  prompt — it must travel alone.

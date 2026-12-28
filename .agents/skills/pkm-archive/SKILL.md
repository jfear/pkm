---
name: pkm-archive
description: >-
  Archive a pkm research run (phase 5) — turn the validated summary into durable
  vault artifacts: a synthesis document under projects/<topic>/, supporting docs
  split by sub-question when warranted, notes/ graduations via pkm-note-author,
  MOC wiring, the review gate, then deletion of the run scratch. Use when asked
  to archive a run, promote or save research results into the vault.
---

# PKM archive (phase 5)

The only phase that writes tracked files. First read `AGENTS.md` (vault root) if
not this session, plus `docs/pkm-vault-conventions.md`, `docs/pkm-tags.md`, and
`docs/privacy.md`.

## Plan (confirm before writing)

1. Locate the run; read `problem.md`, `prompt.md` (the question list), and
   `summary.md`. No summary → point at **pkm-summarize**.
2. Pick the topic dir: an existing `projects/<topic>/`, or a new one scaffolded
   from `templates/project.md` as `projects/<topic>/<topic>.md` (slug = dir
   name; run the uniqueness check from pkm-note-author first). Check `index.md`
   so topics do not silently fork.
3. Propose the artifact map and get the owner's yes:
   - **Synthesis** → `projects/<topic>/<slug>.md` (unique slug, no date): TL;DR,
     per-question answers with inline model attribution, agreements and
     disagreements, citation-check outcome, next steps. Model names are public
     and may be named; nothing else from the scratch files survives.
   - **Supporting docs** → when the prompt posed distinct sub-questions whose
     answers each stand alone, split those into their own docs in
     `projects/<topic>/`, one idea each, linking to the synthesis. Default is a
     single synthesis doc — split only on genuine substance, not length.
   - **Graduated notes** → each `## To graduate` insight becomes a `notes/` note
     authored with the **pkm-note-author** skill (that skill owns template,
     tags, links); cite the synthesis by wikilink.
   - **Wiring** → project's *Current answer* and *Evidence & runs* updated to
     the synthesis; `index.md` links new notes; `## Related` cross-links so
     nothing is an orphan.

## Write and gate

4. Vault conventions apply in full: unique kebab slugs —
   `find . -name '<slug>.md' -not -path './.git/*' -not -path './.agents/*' -not -path './.agent-work/*'`
   must return nothing new — plus templates, frontmatter of
   `status`/`tags`/`updated` only, cite-or-cut, ASCII diagrams in `text` fences,
   and `panache format` + `panache lint` clean on every file touched.
5. Privacy pass (public repo): research prose can carry homelab or work
   specifics picked up during explore — genericize to role names per
   `docs/privacy.md`.
6. Run the **pkm-note-review** gate over all changed files; fix and re-gate
   until PASS or PASS-NITS. Commit: one commit for the project dir + synthesis,
   one per graduated note; trailers `agent: <model>` and `reviewed-by: <model>`.

## Discard

7. After a successful commit, confirm with the owner and delete
   `.agent-work/<run-id>/` — the prompt, raw answers, and draft summary are
   deliberately not kept. The synthesis is now the record; it should stand on
   its own.
8. Done marker: the synthesis is committed and the run directory is gone.

---
name: pkm-note-author
description: Write or extend notes in the pkm vault — research notes, source
  notes, project scaffolds, MOC updates. Use when asked to write a note, capture
  research, add a source, or generate any vault content.
---

# PKM note authoring

Authoring workflow for the pkm vault; run from the project root. The vault root
`AGENTS.md` is the single source of truth for conventions; this skill is the
ordered procedure.

1. **Read the law.** If not read this session: `AGENTS.md` (vault root), then
   `docs/pkm-vault-conventions.md` and `docs/pkm-tags.md`.
2. **File it.** Thinking → `notes/`; someone else's artifact → `sources/`;
   expiring question → `projects/<topic>/<topic>.md`; raw capture → `inbox/`. If
   unsure between notes/ and sources/: would you defend its claims as your own?
   Yes → notes/, no → sources/.
3. **Name it.** kebab-case slug; check uniqueness first —
   `find . -name '<slug>.md' -not -path './.git/*' -not -path './.agents/*' -not -path './.agent-work/*'`
   must return nothing new. No dates, no type prefixes (the folder is the type).
4. **Copy the template** (`templates/note.md`, `templates/source.md`, or
   `templates/project.md` as `projects/<topic>/<topic>.md`); keep section order;
   rename headings only where the template says to.
5. **Write.** Title is one idea (needs no "and"); `> TL;DR:` first line; short
   paragraphs; tables for comparisons; diagrams as ASCII box-drawing in
   ```` ```text ```` fences — never mermaid. Link generously with
   `[[bare-slug]]`; `## Related` holds the 3–6 most load-bearing links, each
   with a one-clause reason.
6. **Cite-or-cut.** Every research claim gets a footnote in `## References`. If
   you cannot cite it, phrase it as your inference or drop it. External sources
   of real weight also get their own `sources/<slug>.md`.
7. **Frontmatter.** Only `status` (seed/growing/evergreen), `tags` (must exist
   in `docs/pkm-tags.md`; a new tag is added there in the same change),
   `updated` (today). No other keys.
8. **Format and lint.** Run `panache format <file>` and `panache lint <file>`
   (the vault formatter/linter; markdown-oxide formats nothing); both must be
   clean. Then re-read the file top to bottom once.
9. **Hook it into a MOC.** A note nothing links to is invisible: add it to
   `index.md` or the relevant area MOC, and add a wikilink in the body or
   `## Related` of older notes that the new note clarifies.
10. **Gate.** Before committing, run the `pkm-note-review` skill (ideally a
    different model than the author). Commit messages follow `AGENTS.md`
    (`agent:` / `reviewed-by:` trailers).

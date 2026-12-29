---
status: evergreen
tags: [meta]
updated: 2026-01-03
---

# Vault conventions

> TL;DR: kebab-case unique filenames, bare wikilinks, minimal frontmatter, ASCII
> diagrams, References section on every note.

## Layout rationale

Folders answer only *"whose words are these, and do they expire?"* — because
that is the only classification agents can apply without judgment calls.
Everything topical lives in links (MOCs), following the evergreen-notes
principle of associative ontologies over hierarchical taxonomies
([[pkm-terminology]]).

```text
                 ┌───────────┐   capture   ┌───────────┐
                 │   inbox/  │ ──────────► │  process  │
                 └───────────┘             └─────┬─────┘
                                                 │
        thinking ────────────────────────────────┼──── source material
        ▼                                        ▼
   ┌────────┐   links    ┌──────────┐      ┌─────────┐
   │ notes/ │ ◄────────► │ sources/ │      │ index.md│ (MOC)
   └───┬────┘            └──────────┘      └─────────┘
       │ cited by
       ▼
 ┌───────────────┐
 │ projects/<t>/ │  expiring questions; synthesis docs live here
 └───────────────┘
```

## Filenames

- `kebab-case-slug.md`; the slug is the note's name in links.
- Unique vault-wide (markdown-oxide reports duplicates as errors).
- No dates, no IDs, no type prefixes — folder *is* the type.

## Links

- `[[slug]]` — preferred; folder-independent, rename-safe via LSP.
- `[[slug|alias]]`, `[[slug#heading]]` — allowed.
- Markdown path links and HTML anchors — forbidden.
- External URLs — normal markdown `[text](url)`, and record important ones as a
  `sources/` note.

## Frontmatter

Only three keys: `status` (`seed` / `growing` / `evergreen`), `tags` (from
[[pkm-tags]] vocabulary), `updated` (bump when content meaningfully changes).

## Note anatomy

1. Title = the idea (`# Atomic title`).
2. `> TL;DR:` one-liner.
3. Body: short paragraphs, tables for comparisons, ASCII diagrams.
4. `## Related` — the 3–6 most load-bearing links, each with a clause why.
5. `## References` — numbered footnotes; cite-or-cut for research claims
   (exception: [[rust-idioms]] corpus notes close with `## Sources`,
   chapter-level cites per [[rust-idioms-recipe]]).

## Diagrams

ASCII box-drawing in fenced blocks is canonical (see diagram above). Agents
maintain the ASCII directly; no mermaid source is kept unless requested.

## Commit hygiene

One note per commit when possible; message states what changed and why;
agent-authored commits end with `agent: <model>` and, if reviewed,
`reviewed-by: <model>`.

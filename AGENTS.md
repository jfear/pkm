# PKM — agent guide

A public personal-knowledge-management vault. Markdown + `[[wikilinks]]`,
navigated by humans in neovim (markdown-oxide LSP) and searched by agents with
ripgrep. Content is mostly research on problems the owner is thinking through.

## Filing rule (trivial, memorize it)

- Your own thinking → `notes/` (flat, atomic notes)
- Someone else's artifact (article, repo, paper, talk) → `sources/` (one file
  each)
- A time-bound question being worked → `projects/<topic>/` (one dir per project)
- Raw, unprocessed capture → `inbox/` (process to zero; never link from here)

Everything topical is organized by **MOC notes** (Maps of Content), not folders.
`index.md` is the top-level MOC. When you add a note, link it from the relevant
MOC or create one if none fits.

## Naming and links

- Filenames: `kebab-case-slug.md`, **unique vault-wide** (markdown-oxide errors
  on duplicate note names; hidden tool dirs `.agents/` and `.agent-work/` are
  not vault notes). No dates in note filenames; dates live in git.
- Links: bare wikilinks `[[kebab-slug]]`, aliases `[[kebab-slug|display]]`,
  headings `[[kebab-slug#section]]`. Never relative paths, never HTML `<a>`.
- Backlinks are the LSP's `references`; do not maintain manual backlink lists.
- Every note ends with `## References`: footnote citations `[^1]: <url>`, plus
  `[[source-notes]]` for anything in `sources/`. Bounded exception:
  [[rust-idioms]] corpus notes end with `## Sources` instead (chapter-level
  cites plus an upstream URL), per that project's frozen recipe schema.
  Cite-or-cut: any factual claim from research gets a citation. Every footnote
  needs an inline `[^n]` reference in the body — pandoc renders an unreferenced
  definition as literal text.

## Frontmatter (minimal)

```yaml
---
status: seed | growing | evergreen
tags: [from docs/pkm-tags.md vocabulary]
updated: YYYY-MM-DD
---
```

`status` is a growth stage, not a quality grade. Notes never move between
folders to reflect maturity. Do not invent tags — add new ones to
`docs/pkm-tags.md` in the same change.

## Writing style

- Atomic: one idea per note, title says the idea. A note that needs "and" in its
  title is two notes.
- High readability: short paragraphs, explicit headings, tables over prose for
  comparisons, TL;DR line at top.
- Diagrams: **ASCII box-drawing in fenced code blocks is canonical** (see
  `notes/pkm-tooling-neovim.md` for an example). No mermaid unless the owner
  explicitly asks for graphical rendering.
- Ordered, tidy documents: follow `templates/`. Copy the template, fill it, keep
  section order.

## Formatting

markdown-oxide provides **no formatting** (verified v0.25.12: no formatting
provider, no code actions) — it is navigation/completion/diagnostics only. The
formatter is **panache**: `panache format <file>` after editing (in neovim,
conform runs it on save). Agents: run `panache format` and `panache lint` on
markdown files you touch; its global config controls wrapping — do not fight it
by hand.

## Privacy (public repo — hard rules)

See `docs/privacy.md`. Summary: no real names other than the owner's GitHub
handle, no hostnames/usernames/IPs/local absolute paths, no employer-internal or
confidential material, no secrets of any kind (a gitleaks pre-commit hook will
block; do not bypass it). Homelab specifics (`jfear`, machine names, service
internals) must be genericized to role names.

## Search guidance for agents

- `rg -l "topic" notes/ sources/` first; filenames are already dense keywords.
- `rg -i` with 2–3 synonym variants before concluding something is absent.
- Grep for `[[slug` to find who links a note (backups the LSP).

## Review protocol

Newly generated content gets a second-opinion pass before commit (a different
agent or model): verify links resolve, citations support claims, privacy rules
hold, and the note is atomic. Agent-authored commits end with `agent: <model>`;
if reviewed, also add `reviewed-by: <model>`.

The workflow lives in project skills: `.agents/skills/pkm-note-author` (write
path) and `.agents/skills/pkm-note-review` (gate). Panache lint runs clean on
committed files; `undefined-references` is ignored vault-wide because
`[[wikilinks]]` are the house syntax, not citations.

## Multi-model research runs (five-phase lifecycle)

For hard topics: explore the problem, freeze it into one self-contained prompt,
run that prompt across several models in fresh sessions (homelab serves one
large or two small models at a time; the owner swaps models between sessions),
then summarize with verification and archive the artifacts. One skill per phase;
**the run directory is the state** — no checklists:

  | Phase       | Skill           | Produces                                                                                |
  | ---         | ---             | ---                                                                                     |
  | 1 Explore   | `pkm-explore`   | `.agent-work/<run-id>/problem.md` (interrogated problem statement)                      |
  | 2 Prompt    | `pkm-prompt`    | `prompt.md` — frozen once approved; a changed question is a new run                     |
  | 3 Loop      | `pkm-loop`      | `answers/<YYYY-MM-DD>-<model-slug>.md`, one per model session                           |
  | 4 Summarize | `pkm-summarize` | `summary.md` — agreements, disagreements, spot-checked citations, coherent final answer |
  | 5 Archive   | `pkm-archive`   | synthesis in `projects/<topic>/`, graduated `notes/`, MOC updates                       |

- `<run-id>` is `YYYY-MM-DD-<kebab-slug>` (date the run opened). The run
  directory lives in untracked `.agent-work/` scratch.
- **Only Archive writes tracked files.** The prompt, raw model answers, and
  draft summary are working artifacts and are deliberately not kept in git;
  model names may be attributed inline in the synthesis (public names only).
- Archive ends with the `pkm-note-review` gate; graduated notes follow
  `pkm-note-author`.

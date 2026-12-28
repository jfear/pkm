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
- Raw outputs of a single model run → `projects/<topic>/runs/`

Everything topical is organized by **MOC notes** (Maps of Content), not folders.
`index.md` is the top-level MOC. When you add a note, link it from the relevant
MOC or create one if none fits.

## Naming and links

- Filenames: `kebab-case-slug.md`, **unique vault-wide** (markdown-oxide errors
  on duplicate note names). No dates in note filenames; dates live in git.
- Links: bare wikilinks `[[kebab-slug]]`, aliases `[[kebab-slug|display]]`,
  headings `[[kebab-slug#section]]`. Never relative paths, never HTML `<a>`.
- Backlinks are the LSP's `references`; do not maintain manual backlink lists.
- Every note ends with `## References`: footnote citations `[^1]: <url>`, plus
  `[[source-notes]]` for anything in `sources/`. Cite-or-cut: any factual claim
  from research gets a citation. Every footnote needs an inline `[^n]` reference
  in the body — pandoc renders an unreferenced definition as literal text.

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
conform runs it on save). Agents: run `panache fmt` on markdown files you touch;
its global config controls wrapping — do not fight it by hand.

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
hold, and the note is atomic. Record the reviewer in the commit message
(`reviewed-by: <model>`).

The workflow lives in project skills: `.agents/skills/pkm-note-author` (write
path) and `.agents/skills/pkm-note-review` (gate). Panache lint runs clean on
committed files; `undefined-references` is ignored vault-wide because
`[[wikilinks]]` are the house syntax, not citations.

## Multi-model research runs

For hard topics, run one prompt across several models (homelab runs one large or
two small models at a time; the owner switches models between runs). The full
lifecycle — proposal → frozen prompt → per-model results → `verify.md` synthesis
— is an OpenSpec-style artifact flow defined in
`.agents/skills/pkm-round-robin`; raw outputs use `templates/model-run.md` under
`projects/<topic>/runs/<run-id>/results/`, and the synthesis graduates durable
insight into `notes/` citing runs by wikilink.

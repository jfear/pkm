---
status: growing
tags: [pkm, tooling, neovim, research]
updated: 2026-01-03
---

# Neovim + markdown tooling for a PKM vault

> TL;DR: markdown-oxide (Rust LSP) is the keystone — wikilinks, backlinks, tags,
> and diagnostics; ripgrep covers search; rendering is optional garnish.
> Statuses verified against GitHub 2026-01-03.

This vault is plain text by design, so tooling is swappable. What follows is
what was selected, what was rejected, and why — treat the rejections as "not
yet," not "never."

## The stack

```
┌───────────────────────────── human ─────────────────────────────┐
│  neovim ── markdown-oxide LSP ── navigation, backlinks, tags,   │
│           formatting, diagnostics        (optional: markview)   │
├───────────────────────────── agents ────────────────────────────┤
│  ripgrep (always) ── qmd (later: semantic search over vault)    │
│  AGENTS.md conventions ── templates/ ── review-agent pass       │
├───────────────────────────── publishing (deferred) ─────────────┤
│  quarto or mdbook for web · obsidian as an ad-hoc viewer        │
└─────────────────────────────────────────────────────────────────┘
```

## Keystone: markdown-oxide

[markdown-oxide](https://oxide.md) (Rust, ~2.4k stars, daily activity) is a
PKM-specific markdown language server.[^oxide] It implements exactly the
Zettelkasten primitives as editor-neutral LSP, so agents can reuse the same
semantics any tool can speak:

  | Feature     | LSP surface             | Why it matters here                                                            |
  | ---         | ---                     | ---                                                                            |
  | Wiki links  | definition / goto       | `gd` on `[[slug]]` opens the note; unresolved link → "create file" code action |
  | Backlinks   | references              | `gr` = "who cites this note" — the MOC maintenance workhorse                   |
  | Rename      | rename symbol           | refactor a note name vault-wide; links never rot                               |
  | Tags        | completion, hover       | enforces [[pkm-tags]] vocabulary                                               |
  | Link health | diagnostics             | duplicate note names and dead links flagged as you type                        |
  | Frontmatter | diagnostics, completion | keeps [[pkm-vault-conventions]] honest                                         |

Install: pacman/Nix/brew/apt via cargo-binstall; nvim setup is
`vim.lsp.config('markdown_oxide', {...})` + `vim.lsp.enable` (nvim ≥ 0.11).

**It is not a formatter — verified hands-on (v0.25.12):**
`textDocument/formatting` returns *Method not found*, and code actions over
messy tables and code blocks are empty. Its `executeCommand` list is limited to
navigation and daily-notes commands. So the stack pairs it with **panache** as
the formatter: conform formats `.md` with the panache CLI, while the panache
*LSP* narrowed to `quarto`/`rmd` — one markdown LSP per buffer, no overlap.
Navigation features that were verified working in this vault: wikilink
definitions (`gd`), backlinks as references (`gr` — returned all 5 incoming
links for this note), and dead-link diagnostics.

**Rejected alternatives:**

- *obsidian.nvim* (Lua, 6.2k★ original / 2.3k★ active fork) — duplicates
  markdown-oxide's features without LSP; agents can't introspect a Lua
  plugin.[^obsidian-nvim]
- *vscode-markdown-languageserver* (Microsoft) — generic markdown, no PKM
  features, low activity.[^mdls]
- *remark-language-server* — lint-focused, no wikilinks.

## Search

- **ripgrep** — default. Works because filenames are dense kebab-case slugs and
  every note has a TL;DR + headings. Agent patterns: `rg -l <topic>`,
  `rg -i -e <topic> -e <synonym>`, `rg '\[\[slug'` for links.
- **qmd** (tobi/qmd, Rust+TS, ~32k stars) — local BM25 + vector search with a
  SQLite index, built for exactly this: agent search over markdown knowledge
  bases. Deferred: grep is sufficient while the vault is small and naming is
  disciplined; adopt when synonym-failures appear. See [[qmd]].[^qmd]

## Rendering

- **ASCII diagrams are canonical.** No converter exists that reliably turns
  mermaid into readable ASCII, so the agent maintains the box-drawing directly —
  it diffs cleanly and survives `grep`, `cat`, and LLM context.
- **markview.nvim** (Lua, 3.7k★)[^markview] — optional in-buffer pretty
  rendering (tables, headings, admonitions) for reading sessions.
- **Web rendering deferred.** Quarto and mdbook both exist and handle wikilink
  shims; revisit only if the garden gets an audience.

## Formatting & linting

**panache** (Rust, jolars) formats `.md` via conform on save; its LSP handles
`quarto`/`rmd` where markdown-oxide does not apply. markdownlint-cli2 optionally
in CI/pre-commit; currently advisory-only warnings are tolerated — the house
style in [[pkm-vault-conventions]] is what matters, not MD060 table-pipe
cosmetics.

## Related

- [[pkm-terminology]] — which primitives this stack implements, and why
- [[pkm-vault-conventions]] — the conventions tooling enforces

## References

[^oxide]: markdown-oxide — <https://github.com/Feel-ix-343/markdown-oxide>, docs
    <https://oxide.md>

[^qmd]: qmd — <https://github.com/tobi/qmd>

[^markview]: markview.nvim — <https://github.com/OXY2DEV/markview.nvim>

[^obsidian-nvim]: obsidian.nvim (fork) —
    <https://github.com/obsidian-nvim/obsidian.nvim>

[^mdls]: vscode-markdown-languageserver —
    <https://github.com/microsoft/vscode-markdown-languageserver>

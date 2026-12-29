---
status: growing
tags: [meta]
updated: 2026-01-03
---

# Tag vocabulary

> TL;DR: a deliberately tiny controlled vocabulary. Add tags here (same commit)
> before using them in notes; prefer fewer, broader tags — links do the
> fine-grained work.

  | Tag | Means |
  | --- | --- |
  | `moc` | Map of Content — a hub note organizing other notes |
  | `meta` | About this vault itself (conventions, tools-of-the-system) |
  | `pkm` | Knowledge-management subject matter |
  | `tooling` | Software, editors, CLIs, LSPs |
  | `neovim` | Neovim-specific |
  | `research` | Synthesis of external sources (has References) |
  | `rust` | Rust the language: idioms, patterns, tooling behavior |
  | `running-log` | Append-only chronology (experiments, logs) |

Rules:

- Lowercase, singular, no hierarchies (`rust`, not `lang/rust`).
- A tag must be useful across ≥3 notes; otherwise it's a link, not a tag.
- Status is *not* a tag — it's the `status:` frontmatter field.

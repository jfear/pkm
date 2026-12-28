# pkm

A personal knowledge management vault: plain markdown, `[[wikilinks]]`, and a
deliberately shallow folder structure. Written jointly by a human (neovim +
[markdown-oxide](https://oxide.md)) and AI agents (ripgrep + conventions in
[AGENTS.md](AGENTS.md)). Public — see [privacy rules](docs/privacy.md).

> TL;DR: flat `notes/` of atomic, densely-linked thinking; `sources/` for other
> people's artifacts; `projects/` for expiring questions; MOC notes instead of
> deep folders.

## Layout

```
pkm/
├── index.md      # top-level Map of Content — start here
├── notes/        # atomic thinking notes (flat, the bulk of the vault)
├── sources/      # literature notes: one file per article/repo/paper
├── projects/     # time-bound questions, one dir each (runs/ inside)
├── inbox/        # raw captures, processed to zero
├── templates/    # note / source / project / model-run
└── docs/         # conventions, tags vocabulary, privacy rules
```

## Reading

No viewer required — any text editor works, links are `[[like-this]]`. In
neovim, install the `markdown-oxide` language server for wikilink navigation,
backlinks (as references), tag completion, and diagnostics.
[markview.nvim](https://github.com/OXY2DEV/markview.nvim) adds in-buffer
rendering. Diagrams are ASCII box-drawing, so they render everywhere.

## Entries

- [[pkm-terminology]] — Zettelkasten, second brain, PARA, gardens, MOCs
- [[pkm-tooling-neovim]] — the nvim/LSP/search stack behind this vault

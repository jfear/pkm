---
name: pkm-note-review
description: Second-opinion review of pending changes in the pkm vault
  (~/Projects/pkm) before commit. Use when asked to review notes, audit vault
  changes, gate a commit, or verify content against vault conventions and
  privacy rules.
---

# PKM review gate

Adversarial review of `~/Projects/pkm` changes before they are committed.
Ideally run by a different model than the one that wrote the content. Report
findings; do not silently fix — the author fixes, you re-check.

## Scope

`git -C ~/Projects/pkm status --porcelain` plus
`git -C ~/Projects/pkm diff --name-only` (and `--cached`). No changes staged →
review the named files the requester gives you.

## Checks (in order; file:line every finding)

1. **Filing.** Folder matches content type per vault `AGENTS.md` decision rule.
   Wrong folder is a BLOCK.
2. **Links resolve.** For every `[[slug]]` in changed files:
   `find . -name '<slug>.md'` (or use the markdown-oxide LSP diagnostics if
   available). Dead link → BLOCK. Duplicate note names anywhere in the vault →
   BLOCK.
3. **New note is reachable.** It is linked from `index.md` or some MOC/older
   note. Orphan → nit (BLOCK if the requester's task said "connect it").
4. **Cite-or-cut.** Scan factual/research claims; each needs a footnote or
   explicit inference phrasing. Spot-check up to 3 citations: fetch the URL and
   confirm it actually supports the claim; unverifiable → flag as UNVERIFIED,
   contradicted → BLOCK.
5. **Privacy (public repo).** Run the pattern scan from `docs/privacy.md` over
   changed files, then read every hit in context — the word "password" in a
   security note is fine; any value is not. Also: absolute local paths,
   hostnames, internal project or employer names, anything that reads like a
   secret even in examples (canonical scan patterns live in `docs/privacy.md`).
   Any real value or identity → BLOCK.
6. **Atomicity + shape.** One idea per note; TL;DR present and true; frontmatter
   uses only `status`/`tags`/`updated`; tags exist in `docs/pkm-tags.md`;
   diagrams are ASCII in `text` fences.
7. **Formatting drift.** `panache format --check <files>` — unformatted file →
   nit.

## Verdict

End with exactly one line:

- `REVIEW: PASS` — nothing found
- `REVIEW: PASS-NITS` — nits only, list them
- `REVIEW: BLOCK` — list BLOCK items; the commit must not proceed

If passing, tell the requester to add `reviewed-by: <your model id>` to the
commit message.

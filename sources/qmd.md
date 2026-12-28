---
status: seed
tags: [tooling, pkm]
updated: 2026-01-03
---

# qmd — local search engine for markdown knowledge bases

> TL;DR: tobi's CLI over a vault: BM25 + vector search with a SQLite index,
> aimed squarely at LLM agents searching personal markdown collections.

## In own words

- Collection of markdown files gets indexed into SQLite (`qmd index`); search is
  hybrid — lexical BM25 plus embeddings — with `qmd search` for quick lexical
  hits and higher-quality modes for semantic recall.[^readme]
- Positioning matches this vault's need: "docs, knowledge bases, meeting notes"
  — the failure mode it fixes is an agent grepping for a concept and missing
  notes that use different words for it.
- Cost: an index that must be kept fresh, and an embedding model dependency;
  that's why it's deferred rather than baseline here (see
  [[pkm-tooling-neovim]]).

## Trigger to adopt

Adopt when an agent search fails on synonyms twice despite the `rg -i -e a -e b`
pattern, or when the vault exceeds roughly 500 notes.

## Related

- [[pkm-tooling-neovim]] — where qmd sits in the stack

## References

[^readme]: qmd README — <https://github.com/tobi/qmd> (checked 2026-01-03, ~32k
    stars, active).

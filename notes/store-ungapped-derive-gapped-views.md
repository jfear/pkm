---
status: seed
tags: [research]
updated: 2027-01-02
---

# Store sequences ungapped; make gapped rows live views over a gap transform

> TL;DR: the durable fix for "alignment = sequence + padding dashes" is to store
> every sequence **without gaps** plus a compact gap map, and let gapped rows,
> annotations, and tracks be on-demand transformed views — one truth, no
> duplicated interval state, edits propagate back through the view.

## The problem this solves

An alignment row as a gapped string duplicates information: the ungapped
residues, the gap positions, and — critically — every annotation interval that
must be remembered in *both* coordinate spaces. Editing a gapped row invalidates
one of the two silently. IGV sidesteps this by being view-only ([[igv-desktop]]
alignments: blocks per record, no editing); Geneious is an *editor*, and its
public API is built entirely on one answer.

## The Geneious design

Three rules make the whole model work:

1. **Gaps are only legal inside alignments.** "Gap characters (-) are only
   allowed on sequences within a SequenceAlignmentDocument. Stand-alone
   sequences may not contain gaps."[^1] The standalone sequence is always the
   canonical, ungapped truth.
2. **The row references its ungapped original by identity, and carries only a
   gap map.** An alignment row's referenced document "must contain a sequence
   consisting of residues matching the aligned sequence … with gap residues
   removed"; if an edited row diverges from the original, the reference is
   dropped and a copy is inlined (`hasDiscardedReference()`) — divergence is
   detected, not silently tolerated.[^2] The transform itself,
   `SequenceGapInformation`, "precalculates information about the location of
   gaps ('-') in a CharSequence, and can efficiently calculate … between indices
   in the gapped and ungapped sequence" at **~0.5 bytes per base** for internal
   gaps; end gaps are modeled separately, as counts (every compact sequence
   encoding has a `…WithEndGaps` variant adding only leading/trailing-gap
   lengths).[^3]
3. **Derived views are live and bidirectional.** Geneious's "tracks" are named
   *annotation* lists, and alignment rows never copy them: the javadoc's own
   example — ungapped `GATTACA` with an annotation on bases 2→4, aligned as
   `GA-TTACA` — "any code that calls getTrackManager on the alignment sequence
   will see a track with an annotation covering bases 2->5 … Any changes to this
   track will propagate back to the referenced sequence", via
   `createGapInsertingManager` / `createGapRemovingManager` whose changes
   propagate "automatically … to each other".[^4]

```text
      canonical truth                    derived view (no copies)
  ┌────────────────────────┐         ┌────────────────────────────┐
  │ original doc (by URN)  │  gaps→  │ alignment row "GA-TTACA"   │
  │ residues: GATTACA      │◐───────▶│ track annotation seen 2→5  │
  │ track: annot 2→4       │  ◀─────┐│ edits propagate back       │
  └────────────────────────┘        └┴────────────────────────────┘
        GapMap ≈ 0.5 B/base; end gaps = counts, stored outside residues
```

## Why it's the right default (and where it bites)

Everything else falls out: annotation coordinates exist once (the ungapped
space) and cross through named `adjustAnnotationsForGapInsertion/Removal` hooks;
storage deduplicates (a read mapped twice, or reverse-complemented, still stores
its bases once); "free end gaps" (don't penalize, don't store) is free because
end gaps were never in the data. The honest cost: **two-way live views are
ownership-hostile** — Geneious needs manager objects with two-way propagation
listeners, which is exactly the aliasing+mutation Rust refuses. The Rust
rendering keeps the model and drops the simultaneity:
`Row { original, gap_map }`, all edits go through the owning `AlignmentDoc`,
which mutates the original, recomputes affected gap maps, and bumps a revision;
readers hold immutable snapshots. This is the same conclusion as
[[snapshot-attach-not-event-replay]] applied to in-memory views, and it keeps
the parse-don't-validate win that gap characters can never reach the domain type
([[parse-dont-validate-in-rust]] — `AlignmentRow` and `Sequence` are different
types because the alphabets genuinely differ).

## Related

- [[geneious-prime]] — the source reviewed for this pattern
- [[igv-desktop]] — the contrasting choice: stream gapped records, edit nothing
- [[mate-as-signed-expected-distance]] — the companion Geneious pairing trick
- [[metadata-content-split-urn-identity]] — the URN identity the referenced
  originals hang off
- [[snapshot-attach-not-event-replay]] — derive views from state; heal by
  re-derive, not by dual-write
- [[observer-in-rust]] — two-way propagation listeners are Observer; Rust
  refuses that aliasing shape, hence the owning-document rendering

## References

[^1]: `SequenceDocument` javadoc, Geneious Public API 2027.0.1,
    <https://assets.geneious.com/developer/geneious/javadoc/latest/com/biomatters/geneious/publicapi/documents/sequence/SequenceDocument.html>.

[^2]: `SequenceAlignmentDocument` and
    `SequenceAlignmentDocument.ReferencedSequence` javadocs (reference must
    match "with gap residues removed"),
    <https://assets.geneious.com/developer/geneious/javadoc/latest/com/biomatters/geneious/publicapi/documents/sequence/SequenceAlignmentDocument.ReferencedSequence.html>;
    `AlignmentSequence.hasDiscardedReference()` member listing.

[^3]: `SequenceGapInformation` javadoc (~0.5 B/base, index translation);
    `EndGapsManager` javadoc; `Compact2BitDnaCharSequenceWithEndGaps` family
    member listing in the SDK API jar.

[^4]: `SequenceTrack` javadoc (GATTACA example, "not duplicated inside
    alignments… automatically fetch and insert gaps … propagate back") and
    `SequenceTrack.Manager.createGapInsertingManager` javadoc,
    <https://assets.geneious.com/developer/geneious/javadoc/latest/com/biomatters/geneious/publicapi/implementations/sequence/SequenceTrack.html>.

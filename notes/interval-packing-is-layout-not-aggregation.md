---
status: growing
tags: [research, software-architecture]
updated: 2027-01-02
---

# Interval packing is layout, not aggregation

> TL;DR: feature "packing" in a genome browser assigns overlapping intervals to
> non-overlapping display rows — it merges nothing and dedupes nothing; content
> reduction at low zoom is a separate display mode that packing will never give
> you for free.

## What IGV's `PackedFeatures` actually does

Given hundreds of overlapping annotations in a viewport, IGV's
`PackedFeatures.pack(displayMode, groupByStrand)` runs a greedy interval-graph
row assignment: features are bucketed by start position, each takes the first
row where it doesn't collide (with a minimum horizontal spacing), and the chosen
row index is stamped back onto the feature as `packedRow`.[^1] A
`maxLevels = 1_000_000` guard bounds pathological row counts; on no-progress
detection it logs, shows a "Not all features will be shown" message, and drops
the remainder.[^2] That is the whole algorithm — a layout pass, like rectangle
packing on a canvas.

What it explicitly does **not** do: merge overlapping features, dedupe identical
ones, or summarize density when zoomed out. Ten thousand overlapping exons in a
dense view still produce ten thousand laid-out rectangles; only rows fitting the
track's clip bounds are painted (off-viewport and sub-3px occluded features are
culled at draw time), so the visible result can look like a solid black band.
IGV's answer is a *different display mode* (`COLLAPSED`, which puts everything
on one row when strand grouping is off — two rows when grouped by strand),
chosen by the user — not a side effect of packing.[^1]

```text
 features:   A [====]
             B   [====]
             C       [====]
                    packing (layout only)
 rows:       0: A[====]        C[====]
             1:    B[====]
             -> nothing merged: A, B, C all still drawn
```

## Two invariants a rewrite must respect

First, `packedRow` is **view state written onto domain data**: `packedRow` lives
on `AbstractFeature`/`PackedFeature`, and repacking is triggered only by a
`groupByStrand` change or a COLLAPSED transition; no repack trigger exists for
feature mutation, since IGV does not mutate features after load.[^1] If a
rewrite lets features mutate, re-packing on mutation must become an explicit
invariant — or better, keep the row index out of the domain `Feature` and in a
side table `Vec<Row>`, so staleness is structural rather than procedural.

Second, if the product needs real low-zoom reduction (density view, consensus
transcripts), it is a separate, explicitly-designed aggregation step — the
zoom-keyed summary-tile pipeline is the numeric-track analogue and shows what an
honest aggregation looks like: named semantics, cache-keyed by semantics.[^3]
See [[zoom-keyed-tile-cache-not-pyramid]].

## Geneious cross-check: an independent codebase agrees

Geneious Prime's contig/alignment row assignment, `AlignmentLayout`, is the same
algorithm discovered twice: "Each sequence is assigned to a row number such that
all the sequences in a row do not overlap", with three stock variants that only
change whether mates get linked into the same row (none / nearby / all — the
signed mate distance is what those variants consume, see
[[mate-as-signed-expected-distance]]) — and nothing about it merges, dedupes, or
summarizes.[^4] The variant knob being *mate-linking rather than collapsing* is
telling: collapsing remains a separate display concern there too. Two teams, two
products, same invariant: packing arranges, aggregation informs.

## Related

- [[igv-desktop]] — the source reviewed for this pattern
- [[geneious-prime]] — independent corroboration via `AlignmentLayout`
- [[zoom-keyed-tile-cache-not-pyramid]] — what real aggregation looks like for
  numeric tracks, by contrast
- [[genomic-coordinates-half-open-one-boundary]] — the interval type packing
  operates on
- [[whole-genome-view-kb-scaled-virtual-chromosome]] — sibling IGV view trick:
  presentation-space re-layout, not data reduction
- [[avoid-global-mutable-state]] — `packedRow` is view state on shared domain
  objects

## References

[^1]: `track/PackedFeatures.java:71,75-113,157-243`
    (`pack(Track.DisplayMode, boolean groupByStrand)`, strand/COLLAPSED cases,
    greedy row assignment), igvteam/igv at commit `aa47fe9d`,
    <https://github.com/igvteam/igv/blob/aa47fe9d5bcd1fb6d03b8f63b97ec7840e3f12cf/src/main/java/org/igv/track/PackedFeatures.java#L71>.

[^2]: `track/PackedFeatures.java:31,194-204` (`maxLevels`; no-progress guard
    logs/warns and breaks), same commit,
    <https://github.com/igvteam/igv/blob/aa47fe9d5bcd1fb6d03b8f63b97ec7840e3f12cf/src/main/java/org/igv/track/PackedFeatures.java#L31>.

[^3]: `data/AbstractDataSource.java:21-32,168-172`, same commit,
    <https://github.com/igvteam/igv/blob/aa47fe9d5bcd1fb6d03b8f63b97ec7840e3f12cf/src/main/java/org/igv/data/AbstractDataSource.java#L168>.

[^4]: Geneious `AlignmentLayout` javadoc (row assignment quote; mate-linking
    variants; streaming with bounded column cache) and
    `SequenceListOnDisk.AlignmentData` javadoc (the three stock layouts),
    Geneious Public API 2027.0.1,
    <https://assets.geneious.com/developer/geneious/javadoc/latest/com/biomatters/geneious/publicapi/documents/sequence/AlignmentLayout.html>.

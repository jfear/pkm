---
status: growing
tags: [research, software-architecture]
updated: 2027-01-01
---

# Zoomed-out views: recompute zoom-keyed tiles, don't build a pyramid

> TL;DR: when the source format gives cheap random access, a zoomable viewer
> doesn't need a precomputed resolution pyramid — it needs tiles keyed by
> `(region, zoom, window-function)` that are computed once per zoom level and
> LRU-evicted; the pyramid should only come from the file format itself.

## The IGV pipeline

IGV's numeric data spine (`AbstractDataSource`) is cache-then-compute. At zoom
`z` a chromosome is defined to have `2^z` virtual tiles of 700 bins each; a
summary tile is cached under the key
`chr + "_" + zoom + "_" + tileNo + windowFunction` in a tiny LRU (capacity 10),
and on a miss it reads the raw range and bins it on the fly.[^1] Nothing is
precomputed across zooms — pan back to a visited zoom and the cache may still
hold it; run out of cache and the tile is recomputed from the source. The
**precomputed** multi-resolution path exists only when the file itself is a
pyramid — TDF carries per-zoom, per-window-function tiles, and bigWig zoom
levels carry per-bin min/max/sum/sumSquares (window function applied on read) —
and then the format-specific data source reads them (TDF is its own pipeline,
not `AbstractDataSource`).[^2] In `AbstractDataSource`, the precomputed hook is
tried before the LRU recompute path.[^1]

The window function is part of the cache key because it is part of the *meaning*
of the tile: the fixed ordered set is min, percentile2, percentile10, median,
mean, percentile90, percentile98, max, absoluteMax, none — a user-facing
semantics choice (show me peaks? spread? median?), not an implementation
knob.[^3] Percentiles are computed over a downsampled bucket, which is a
deliberate accuracy/perf trade the fixed set makes visible.[^4]

```text
 viewport (chr, start, end, zoom)
        |
        v
 key = (chr, zoom, tileNo, windowFn) ---- LRU hit ----> SummaryTile --> paint
        | miss
        v
 getRawData(chr, tileStart, tileEnd)   # random access: .bai / .fai / HTTP range
        |
        v
 bin into 700 bins with windowFn  ---- store ----> SummaryTile --> paint
```

The same cell shape serves everything else: the reference sequence is a cache of
fifty 1 MB tiles over `.fai` random access (a FIFO `ObjectCache` with soft
references, not LRU);[^5] alignment loading keeps an interval cache trimmed to
visible frames, **downsamples records while fetching** (when enabled), and
`isReadyToPaint() == false` makes `IGV.repaint` defer the repaint until async
loads finish — loading is pulled by the repaint loop, while completion posts a
`DataLoadedEvent` that triggers repaint.[^6]

## Why it transfers

The pattern is not genomics-specific — the same random-access-plus-zoom trade
appears in slippy maps and image pyramids (my comparison, not an IGV claim) —
and is the right default whenever three conditions hold: random access to raw
data is cheap (indexed files, HTTP range requests), memory is the binding
constraint, and zoom changes are rare relative to frames drawn. A rewrite that
eagerly builds its own pyramid pays a preprocessing tax the format already
solved, and a rewrite that pushes tiles to the renderer replaces IGV's clean
pull with a callback storm. In Rust: `enum Resource<T> { Loading, Ready(T) }`
cells in the view model, one cancellable task per tile key (`CancellationToken`
replaces IGV's `StopEvent` subscriptions), `LruCache` per cache instance — and
generation-stamp keys so a data-source mutation can invalidate without GC.

## Geneious cross-check: the ingest answer

Geneious Prime needs no zoom-keyed tiles, because it has no streaming regime:
the source format is decoded once at import and every scale reads the same
in-model rows (`SequenceListOnDisk` lazy row lists). Its multi-resolution need —
millions-of-reads contigs — is answered at the opposite end of the lifecycle: a
**fixed summary set precomputed during ingest** and XML-inlined into the
document (`SequenceListSummary`: coverage with a *declared* approximation — ask
for residues 70–90, may answer 64–96, i.e. 2^k buckets — plus per-column
pairwise similarity, %GC, distributions).[^7] Same underlying principle as this
note, opposite mechanism, and the API is honest about approximation either way:
**recompute lazily where access is random and the source is remote; precompute
once where the write is one-shot**. Which spine you're on is decided by
[[ingest-vs-stream-genome-data]], not by taste.

## Related

- [[igv-desktop]] — the source reviewed for this pattern
- [[geneious-prime]] — the ingest-spine complement: precompute-once summaries
- [[ingest-vs-stream-genome-data]] — the decision that picks which of the two
  summary strategies you owe the user
- [[whole-genome-view-kb-scaled-virtual-chromosome]] — whole-genome mode is just
  zoom 0 of this same pipeline, in kb units
- [[interval-packing-is-layout-not-aggregation]] — the feature-track analogue at
  low zoom: no aggregation happens there either, only layout
- [[avoid-global-mutable-state]] — IGV mixes global singletons/static caches
  with per-instance tile caches; this pattern needs only per-instance ownership,
  which Rust makes structural
- [[rust-gui-framework-tradeoffs]] — the render-plane workload this pull-based
  caching feeds
- [[prefer-enum-state-machines-over-state-objects]] —
  `Resource<T> { Loading, Ready(T) }` as the view-model cell

## References

[^1]: `data/AbstractDataSource.java:38,152,168-176` (LRU capacity 10; "By
    definition there are 2^z tiles per chromosome, and 700 bins per tile"; cache
    key), `data/AbstractDataSource.java:112-120` (precomputed hook tried first),
    igvteam/igv at commit `aa47fe9d`,
    <https://github.com/igvteam/igv/blob/aa47fe9d5bcd1fb6d03b8f63b97ec7840e3f12cf/src/main/java/org/igv/data/AbstractDataSource.java#L152>.

[^2]: `tdf/TDFDataSource.java:23,146-160` (separate `CoverageDataSource`,
    per-zoom/per-window tiles), `tdf/TDFReader.java:208` (zoom 0 for
    whole-genome), `ucsc/bb/BBDataSource.java:98-135`,
    `ucsc/bb/BBFile.java:536-590` (per-bin min/max/sum/sumSquares; window
    function applied on read), same commit,
    <https://github.com/igvteam/igv/blob/aa47fe9d5bcd1fb6d03b8f63b97ec7840e3f12cf/src/main/java/org/igv/tdf/TDFDataSource.java#L23>.

[^3]: `data/AbstractDataSource.java:21-32` (`ORDERED_WINDOW_FUNCTIONS`), same
    commit,
    <https://github.com/igvteam/igv/blob/aa47fe9d5bcd1fb6d03b8f63b97ec7840e3f12cf/src/main/java/org/igv/data/AbstractDataSource.java#L21>.

[^4]: `util/collections/DownsampledDoubleArrayList.java`, same commit,
    <https://github.com/igvteam/igv/blob/aa47fe9d5bcd1fb6d03b8f63b97ec7840e3f12cf/src/main/java/org/igv/util/collections/DownsampledDoubleArrayList.java>.

[^5]: `feature/genome/SequenceWrapper.java:20,23` (1 MB tiles; FIFO
    `ObjectCache` of 50 with soft references), `util/ObjectCache.java:31-48`,
    same commit,
    <https://github.com/igvteam/igv/blob/aa47fe9d5bcd1fb6d03b8f63b97ec7840e3f12cf/src/main/java/org/igv/feature/genome/SequenceWrapper.java#L20>.

[^6]: `alignment/AlignmentDataManager.java:45,69,266,277-284` (`intervalCache`
    trimmed to view; `DataLoadedEvent`), `alignment/AlignmentTrack.java:516`,
    `ui/IGV.java:1919-1971` (deferred repaint, no placeholder),
    `ui/panel/DataPanel.java:88-93`, same commit,
    <https://github.com/igvteam/igv/blob/aa47fe9d5bcd1fb6d03b8f63b97ec7840e3f12cf/src/main/java/org/igv/alignment/AlignmentDataManager.java#L45>.

[^7]: Geneious `SequenceListSummary` javadoc (ingest-time build, disk-backed
    during construction, XML-inlined; coverage approximation example "residues
    70 through 90 … range 64 to 96") and `SequenceListOnDisk` javadoc, Geneious
    Public API 2027.0.1,
    <https://assets.geneious.com/developer/geneious/javadoc/latest/com/biomatters/geneious/publicapi/documents/sequence/SequenceListSummary.html>.

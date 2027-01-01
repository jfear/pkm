---
status: growing
tags: [research, tooling]
updated: 2027-01-01
---

# IGV Desktop: architecture and data models of a mature genome browser

> TL;DR: IGV is ~1,100 Java files built on one narrow render-facing `Track`
> interface, a cache-then-compute `DataSource` spine, and a shared interval DTO
> (`Range`, 0-based half-open by convention) with hard-won representation
> decisions — kb-scaled whole-genome coordinates, mate-as-position-only,
> packing-as-layout — that are worth mining before designing any genome viewer,
> in Rust or else.

- Author: igvteam (Broad Institute)
- Kind: repo
- Canonical URL: <https://github.com/igvteam/igv>
- Accessed: 2027-01-01 (commit `aa47fe9d`, MIT)

Line citations below are permalinks to that commit; paths are relative to
`src/main/java/org/igv/`. Claims were reviewed in three passes (architecture,
data models, Rust mapping) against the code, not the README.

## Summary (their claims, their framing)

IGV is a desktop viewer for visual exploration of genomic datasets — sequences,
annotations, alignments, variants — engineered so tens of gigabytes of remote
data stay interactive; the 2011 paper attributes this to precomputed indices and
on-demand loading at the visible resolution.[^1]

### Architecture

The spine is the `Track` interface: identity, display mode, `load(viewport)`,
`isReadyToPaint(viewport)`, `repaint()` (pixel drawing itself lives in separate
`Renderer` classes the panel drives) — plus `AbstractTrack` (1,477 lines)
holding shared mutable state (color, height, display mode, data range).[^2]
There is **no plugin registry**: one 1,141-line `TrackLoader.load()` if/else
format dispatch delegates to ~30 private `load*()` helpers that construct the
concrete tracks (`new AlignmentTrack(...)`, `new FeatureTrack(...)`,
`new SegTrack(...)`, ...).[^3] Rendering is viewport-pull: a viewport change
posts a `ViewChange` on a static synchronous event bus ("Ludicrously simple
event bus — its all we need"); the repaint loop re-`load`s tracks answering
`isReadyToPaint() == false` and repaints when the async loads complete — no
placeholder is painted.[^4] Data loading runs on a fixed pool of 5 threads,
handing results back to the Swing EDT explicitly.[^5]

The package arrows are a tangle, not a layering: 24 files in `track` and 23 in
`alignment` import `org.igv.ui.*` — tracks take the Swing host component
(`TrackPanelScrollPane`) as their viewport,[^2] so model and view are mutually
coupled.

```text
  user opens BAM                                  paints when ready
        |                                                  ^
        v                                                  |
  TrackLoader.load() --if/else-->  AlignmentTrack    AlignmentRenderer
        |                                                  ^
        v                                                  |
  AlignmentDataManager                       AlignmentTileLoader (downsamples
        |                                     records; subscribes StopEvent;
        v                                     intervalCache in DataManager)
  BAMReader -> SamReaderPool -> htsjdk decode
        |
        v
  SAMAlignment objects (wraps SAMRecord + derived views)
```

`Session` is the app-state snapshot (viewport, preferences, history,
regions-of-interest) plus a JSON round-trip (legacy XML sessions are read-only);
it also observes view-change events to record navigation history.[^6]

### Data models

**Coordinates.** The shared interval DTO is `Range {chr, start, end}`,
documented "0-based half-open ... please do not add or remove any fields";
feature classes carry their own coordinate fields rather than inheriting it —
`AbstractFeature` and `SAMAlignment` duplicate all three, `VCFVariant` derives
its end, `ReadMate` is position-only.[^7] The main user-facing locus
parser/formatter is `Locus` (0-based half-open internally, `+1`/`-1` at that
boundary), but conversion is not centralized in practice — `SearchCommand`,
`GFFCodec`, `VCFVariant`, and `SAMAlignment` also convert at parse edges.[^8]
Whole-genome mode is a virtual chromosome named `"All"` measured in **kilobase
pairs** — `(cumulativeOffset(chr) + bp) / 1000` — with small contigs filtered by
length at load; alignments are excluded entirely at that scale.[^9] See
[[whole-genome-view-kb-scaled-virtual-chromosome]].

**Reference sequence.** Never the whole FASTA: random access through a `.fai`
line-offset index (or `.2bit`, or block-compressed FASTA with a `.gzi` index),
wrapped in a cache of fifty 1 MB tiles keyed `chr/tileNo`.[^10] Chromosome alias
resolution (`chr1` ↔ `1`) uses a per-genome alias source built at genome-load;
canonicalization is called per lookup (decode/query paths), not baked once.[^11]

**Features/annotations.** `AbstractFeature` carries chr/start/end/strand/type/
attributes; `BasicFeature` adds exons, `parentIds[]`, thick-start/end.[^12] GFF
parent–child structure is **flattened by combiners**: a flat list where the
parent transcript carries its `Exon` list and children carry `parentIds` — not a
tree.[^13] Overlapping features are laid out into non-overlapping rows by greedy
interval packing (`PackedFeatures.pack`), which is **layout only** — no merging
or dedup at any zoom.[^14] See [[interval-packing-is-layout-not-aggregation]].

**Alignments.** `SAMAlignment` wraps the htsjdk `SAMRecord` plus lazily-derived
views (alignment blocks from CIGAR+sequence, clipping counts, insertion lists);
clipping counts and the SA group are memoized on the record, while blocks and
insertions are lazy fields on the alignment.[^15] Pairs are formed at load/pack
time, keyed by read name, gated on
`isPrimary() && isPaired() && mate.isMapped() && same-chr`; `PairedAlignment` is
a *view* over two alignments, and the mate is stored as position only —
`ReadMate.getEnd()` literally throws `UnsupportedOperationException`.[^16]
Coverage is per-position bucket counts with sparse/dense/base-count variants
plus consensus-mismatch detection.[^17]

**Variants.** `Variant extends Feature` with typed alleles and per-sample
`Genotype` objects; genotypes are read directly by `VariantRenderer` rather than
through the general feature-attribute path (`AttributeManager` holds sample
metadata).[^18]

**Multi-resolution.** Zoom-out answers come from **recomputed summary tiles,
keyed by `(chr, zoom, tileNo, windowFunction)`** — 2^z tiles per chromosome, 700
bins each, LRU of 10 — not a built pyramid; precomputed pyramids exist only when
the file format ships one (TDF, bigWig-style).[^19] The window functions are a
fixed ordered set: min, percentile2, percentile10, median, mean, percentile90,
percentile98, max, absoluteMax, none.[^20] See
[[zoom-keyed-tile-cache-not-pyramid]].

**Samples.** `SampleFilter.evaluate()` walks all tracks and sets visibility —
filtering is presentation-layer, executed in the UI, never pushed into the
reader; the live path in this commit is `evaluateSamples()`, with `evaluate()`
currently uncalled.[^21]

## My take (my claims, linked to my notes)

**What IGV is, in corpus terms:** core+thin-clients achieved *without* a crate
edge — the `Track` spine is a genuinely narrow render-facing interface, but the
core↔shell boundary leaks both directions, so it is a flat tangle with a good
seam inside it ([[core-plus-thin-clients-in-rust]],
[[dependency-rule-family-compared]]). The right lesson is not "adopt hexagonal";
it is that IGV's own data-loading pipeline is already sans-I/O at the reader
boundary (htsjdk decode vs byte fetch vs tile cache), and only that boundary
deserves a trait ([[sans-io-in-rust]]). `TrackLoader`'s god-switch argues
*against* a plugin framework, not for one: an enum + `match` in the shell is the
same switch with the coupling removed ([[factory-method-in-rust]],
[[plugin-microkernel-in-rust]]). The viewport is the one value everyone mutates;
IGV papers over it with a static synchronous bus, exactly the global-state
failure the corpus warns about ([[avoid-global-mutable-state]]); the Elm shell
keeps a single writer ([[elm-architecture-in-rust]]).

**Transferable representation truths**, graduated to their own notes:

- [[genomic-coordinates-half-open-one-boundary]] — the internal convention is
  one 0-based half-open shape, but 1-based conversion leaks across several parse
  edges; a single boundary is the design goal, not IGV's reality.
- [[whole-genome-view-kb-scaled-virtual-chromosome]] — kb units + a
  length-filtered keep-set; a unit bug here is 1000× wide.
- [[zoom-keyed-tile-cache-not-pyramid]] — recompute-per-zoom beats building a
  pyramid when random access is cheap; window function = semantics choice.
- [[interval-packing-is-layout-not-aggregation]] — packing arranges rows; it
  never merges content; collapsing is a separate mode.
- Mate-as-position-only and pairing-at-load are worth keeping in any Rust
  alignment model; `AbstractFeature`'s `start = -1` sentinel is not — use
  `Option` ([[parse-dont-validate-in-rust]]).

**For the render plane:** IGV's paint cycle (pull data, deferred repaint while
`isReadyToPaint()` is false, viewport-keyed reload) is the workload the
GUI-framework ranking was built for — thousands of custom-drawn objects woken by
async data landing ([[rust-gui-framework-tradeoffs]]).

## References

[^1]: Robinson et al., "Integrative Genomics Viewer", *Nature Biotechnology* 29,
    24–26 (2011), <http://www.nature.com/nbt/journal/v29/n1/abs/nbt.1754.html>;
    repo README,
    <https://github.com/igvteam/igv/blob/aa47fe9d5bcd1fb6d03b8f63b97ec7840e3f12cf/README.md>.

[^2]: `track/Track.java:30,64,75,93,102,319-321,380` and
    `track/AbstractTrack.java`,
    <https://github.com/igvteam/igv/blob/aa47fe9d5bcd1fb6d03b8f63b97ec7840e3f12cf/src/main/java/org/igv/track/Track.java#L64>.

[^3]: `track/TrackLoader.java` (1,141 lines),
    <https://github.com/igvteam/igv/blob/aa47fe9d5bcd1fb6d03b8f63b97ec7840e3f12cf/src/main/java/org/igv/track/TrackLoader.java#L100>.

[^4]: `event/IGVEventBus.java:8`, `event/ViewChange.java`,
    `ui/panel/ReferenceFrame.java:141-156`, `ui/IGV.java:1919-1971`,
    <https://github.com/igvteam/igv/blob/aa47fe9d5bcd1fb6d03b8f63b97ec7840e3f12cf/src/main/java/org/igv/event/IGVEventBus.java#L8>.

[^5]: `ui/IGV.java:2021` (`Executors.newFixedThreadPool(5)`),
    <https://github.com/igvteam/igv/blob/aa47fe9d5bcd1fb6d03b8f63b97ec7840e3f12cf/src/main/java/org/igv/ui/IGV.java#L2021>.

[^6]: `session/Session.java`, `session/JSONSessionReader.java`,
    `session/JSONSessionWriter.java`, `session/XMLSessionReader.java` (no XML
    writer — legacy XML is read-only),
    <https://github.com/igvteam/igv/blob/aa47fe9d5bcd1fb6d03b8f63b97ec7840e3f12cf/src/main/java/org/igv/session/Session.java>.

[^7]: `feature/Range.java:9-17`,
    <https://github.com/igvteam/igv/blob/aa47fe9d5bcd1fb6d03b8f63b97ec7840e3f12cf/src/main/java/org/igv/feature/Range.java#L9>.

[^8]: `feature/Locus.java:62,84-89`, `ui/action/SearchCommand.java:567-579`,
    `feature/tribble/GFFCodec.java:198-207`, `variant/vcf/VCFVariant.java:371`,
    `alignment/SAMAlignment.java:130-132`,
    <https://github.com/igvteam/igv/blob/aa47fe9d5bcd1fb6d03b8f63b97ec7840e3f12cf/src/main/java/org/igv/feature/Locus.java#L62>.

[^9]: `feature/genome/Genome.java:51,500-502` (`getGenomeCoordinate`),
    `alignment/AlignmentDataManager.java:224` (CHR_ALL exclusion),
    <https://github.com/igvteam/igv/blob/aa47fe9d5bcd1fb6d03b8f63b97ec7840e3f12cf/src/main/java/org/igv/feature/genome/Genome.java#L500>.

[^10]: `feature/genome/SequenceWrapper.java:20`,
    `feature/genome/fasta/FastaIndexedSequence.java`,
    <https://github.com/igvteam/igv/blob/aa47fe9d5bcd1fb6d03b8f63b97ec7840e3f12cf/src/main/java/org/igv/feature/genome/SequenceWrapper.java#L20>.

[^11]: `feature/genome/Genome.java:74,207-222,317` (`chromAliasSource`,
    `getCanonicalChrName`),
    <https://github.com/igvteam/igv/blob/aa47fe9d5bcd1fb6d03b8f63b97ec7840e3f12cf/src/main/java/org/igv/feature/genome/Genome.java#L317>.

[^12]: `feature/AbstractFeature.java:21-22`, `feature/BasicFeature.java`,
    <https://github.com/igvteam/igv/blob/aa47fe9d5bcd1fb6d03b8f63b97ec7840e3f12cf/src/main/java/org/igv/feature/AbstractFeature.java#L21>.

[^13]: `feature/gff/GFF3Combiner.java:87-127`,
    <https://github.com/igvteam/igv/blob/aa47fe9d5bcd1fb6d03b8f63b97ec7840e3f12cf/src/main/java/org/igv/feature/gff/GFF3Combiner.java#L87>.

[^14]: `track/PackedFeatures.java:31,71,157-243`,
    <https://github.com/igvteam/igv/blob/aa47fe9d5bcd1fb6d03b8f63b97ec7840e3f12cf/src/main/java/org/igv/track/PackedFeatures.java#L71>.

[^15]: `alignment/SAMAlignment.java:104-122,326-332,483,530-531`,
    <https://github.com/igvteam/igv/blob/aa47fe9d5bcd1fb6d03b8f63b97ec7840e3f12cf/src/main/java/org/igv/alignment/SAMAlignment.java>.

[^16]: `alignment/AlignmentPacker.java:283-288` (`isPairable`),
    `alignment/ReadMate.java:40-42`,
    <https://github.com/igvteam/igv/blob/aa47fe9d5bcd1fb6d03b8f63b97ec7840e3f12cf/src/main/java/org/igv/alignment/ReadMate.java#L40>.

[^17]: `alignment/AlignmentCounts.java` (+ Sparse/Dense/Base implementations),
    <https://github.com/igvteam/igv/blob/aa47fe9d5bcd1fb6d03b8f63b97ec7840e3f12cf/src/main/java/org/igv/alignment/AlignmentCounts.java>.

[^18]: `variant/Variant.java:15`, `variant/Genotype.java`,
    `variant/VariantRenderer.java:216,312`,
    <https://github.com/igvteam/igv/blob/aa47fe9d5bcd1fb6d03b8f63b97ec7840e3f12cf/src/main/java/org/igv/variant/Variant.java#L15>.

[^19]: `data/AbstractDataSource.java:38,152,168-176`,
    <https://github.com/igvteam/igv/blob/aa47fe9d5bcd1fb6d03b8f63b97ec7840e3f12cf/src/main/java/org/igv/data/AbstractDataSource.java#L152>.

[^20]: `data/AbstractDataSource.java:21-32` (`ORDERED_WINDOW_FUNCTIONS`),
    <https://github.com/igvteam/igv/blob/aa47fe9d5bcd1fb6d03b8f63b97ec7840e3f12cf/src/main/java/org/igv/data/AbstractDataSource.java#L21>.

[^21]: `sample/SampleFilter.java:78-106` (`evaluate()`, uncalled),
    `sample/SampleFilter.java:108` and `track/AbstractTrack.java:1031` (live
    `evaluateSamples()` path),
    <https://github.com/igvteam/igv/blob/aa47fe9d5bcd1fb6d03b8f63b97ec7840e3f12cf/src/main/java/org/igv/sample/SampleFilter.java#L78>.

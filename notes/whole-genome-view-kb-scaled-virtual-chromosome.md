---
status: growing
tags: [research]
updated: 2027-01-01
---

# Whole-genome view is a kb-scaled virtual chromosome

> TL;DR: IGV answers "show me everything" by inventing one virtual chromosome
> named "All" measured in kilobase pairs — `(cumulativeOffset(chr) + bp) / 1000`
> — with small contigs filtered out of the concatenation by length, reusing the
> same interval type in a second coordinate space.

## The trick

Browsers can't show 3.1 Gb at base-pair resolution, so they show a synthetic
chromosome instead. IGV's whole-genome mode is a pseudo-chromosome literally
named `"All"`, and its coordinates are **not base pairs**: the genome coordinate
of a locus is `(cumulativeOffset(chr) + bp) / 1000`, i.e. kilobase offsets along
the concatenation, with the inverse mapping splitting a kb coordinate back into
(chromosome, position).[^1] The data spine follows the scale: whole-genome
"chromosome length" is `getWGLength() / 1000`.[^2]

Which sequences participate is a **length filter computed at genome load**, and
the order is the genome's own config order, not a sort:
`computeLongChromosomeNames()` keeps chromosomes longer than 10% of the mean
length; for genomes with 100+ entries (assembly fragments) it instead sorts by
descending length only to find a 70% size break that defines the keep-set, then
re-emits it in config order.[^3] An explicit `chromosomeOrder` bypasses this
filter; the function runs only when `config.wholeGenomeView` is on, and
`showWholeGenomeView` also needs `chromosomeList != null` and `size > 1`; if
more than 100 long chromosomes remain (`MAX_WHOLE_GENOME_LONG`), whole-genome
view is disabled.[^3] The rewrite lesson: participation is filtered, order is
inherited — don't assume either karyotype order or a length-sorted display.

```text
 bp space:   chr1 [----------------]   chr2 [------------]  chr3 [...]
                            \                \
 genome space (kb):  All    [chr1      ][chr2    ][chr3  ][...]
                     coordinate = (cumulativeOffset(chr) + bp) / 1000
```

Two consequences worth copying: heavy per-base data is excluded at this scale
outright — IGV returns early and fetches no alignments when the frame is
`"All"`;[^4] and data-source coverage at `"All"` is handled in kb units — the
generic summary-tile pipeline for `AbstractDataSource`-backed tracks, plus
format-specific whole-genome paths for TDF/bigWig/Dataset sources
([[zoom-keyed-tile-cache-not-pyramid]]). Alignment-derived coverage is not drawn
at `"All"` at all.[^5]

## What to change in a rewrite

IGV smuggles the second coordinate space through a string sentinel (`"All"`) and
an integer field that means bp *or* kb depending on context. That is a unit bug
with a 1000× magnitude when it fires — IGV's own out-of-range fallback in
`getChromosomeCoordinate` mixes the units, subtracting a base-pair cumulative
offset from a kilobase coordinate (`Genome.java:526`).[^6] In Rust, make the
space part of the type: a `CoordinateSpace { Chromosome, WholeGenome }` enum or
a distinct `WgPosition(u32 /* kb */)` newtype next to `Position(u32 /* bp */)`,
so mixing them is a compile error ([[newtype-in-rust]]).

## Geneious cross-check: the no-whole-genome answer

Geneious Prime has **no whole-genome scale at all** — no virtual chromosome, no
second unit. Its answer to "this sequence is genome-sized" is a threshold on a
single sequence: `GENOME_SEQUENCE_THRESHOLD = 100_000`, above which "sequences …
are serialized differently and have a different set of defaults/preferences in
the sequence view" (the javadoc's own justification: "A String representation of
human chr1 requires 500 MB").[^7] The two designs are answering different
products: IGV compares loci across chromosomes (needs the concatenation scale,
and with it the kb-unit hazard); Geneious works *within* sequences (needs a
memory-strategy switch, and nothing else). If a Rust tool needs both, keep them
orthogonal: a `CoordinateSpace` type for the comparison scale, and a size-class
flag for the storage strategy — neither smuggled through the position integer.

## Related

- [[igv-desktop]] — the source reviewed for this pattern
- [[geneious-prime]] — the counterpoint: no WGV scale, a per-sequence size
  threshold instead
- [[ingest-vs-stream-genome-data]] — why the two products answer "genome scale"
  so differently
- [[genomic-coordinates-half-open-one-boundary]] — the other unit convention
  pinned to one boundary in the same interval type
- [[newtype-in-rust]] — the rendering: kb-scaled vs bp positions as distinct
  types, not a sentinel string
- [[use-newtype-to-distinguish-same-shaped-values]] — kb vs bp is the textbook
  same-shaped-units bug; split them by type
- [[validate-newtypes-at-construction]] — enforce the coordinate-space invariant
  in the constructor
- [[parse-dont-validate-in-rust]] — filter the keep-set once at load instead of
  re-validating per frame

## References

[^1]: `feature/genome/Genome.java:500-528` (`getGenomeCoordinate`,
    `getChromosomeCoordinate`), igvteam/igv at commit `aa47fe9d`,
    <https://github.com/igvteam/igv/blob/aa47fe9d5bcd1fb6d03b8f63b97ec7840e3f12cf/src/main/java/org/igv/feature/genome/Genome.java#L500>.

[^2]: `data/AbstractDataSource.java:71-77` (`getChrLength(CHR_ALL)`), same
    commit,
    <https://github.com/igvteam/igv/blob/aa47fe9d5bcd1fb6d03b8f63b97ec7840e3f12cf/src/main/java/org/igv/data/AbstractDataSource.java#L71>.

[^3]: `feature/genome/Genome.java:51,158-162,173-175,186-189,759-804`
    (`MAX_WHOLE_GENOME_LONG` disabling the view; `chromosomeOrder` bypass;
    `computeLongChromosomeNames` filter and keep-set), same commit,
    <https://github.com/igvteam/igv/blob/aa47fe9d5bcd1fb6d03b8f63b97ec7840e3f12cf/src/main/java/org/igv/feature/genome/Genome.java>.

[^4]: `alignment/AlignmentDataManager.java:224`, same commit,
    <https://github.com/igvteam/igv/blob/aa47fe9d5bcd1fb6d03b8f63b97ec7840e3f12cf/src/main/java/org/igv/alignment/AlignmentDataManager.java#L224>.

[^5]: `alignment/CoverageTrack.java:145-148,215` (alignment-derived coverage
    skipped at `"All"`), `tdf/TDFDataSource.java:374-400`,
    `ucsc/bb/BBDataSource.java:98-107,162-215`,
    `data/DatasetDataSource.java:52-60`, same commit,
    <https://github.com/igvteam/igv/blob/aa47fe9d5bcd1fb6d03b8f63b97ec7840e3f12cf/src/main/java/org/igv/alignment/CoverageTrack.java#L145>.

[^6]: `feature/genome/Genome.java:526`
    (`int bp = (int) (genomeKBP - cumOffset) * 1000;`), same commit,
    <https://github.com/igvteam/igv/blob/aa47fe9d5bcd1fb6d03b8f63b97ec7840e3f12cf/src/main/java/org/igv/feature/genome/Genome.java#L526>.

[^7]: Geneious `SequenceDocument` javadoc (`GENOME_SEQUENCE_THRESHOLD`,
    serialization/view-default switch, chr1-500 MB quote), Geneious Public API
    2027.0.1,
    <https://assets.geneious.com/developer/geneious/javadoc/latest/com/biomatters/geneious/publicapi/documents/sequence/SequenceDocument.html>.

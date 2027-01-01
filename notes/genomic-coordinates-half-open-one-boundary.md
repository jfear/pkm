---
status: growing
tags: [research]
updated: 2027-01-01
---

# Genomic coordinates: one 0-based half-open convention, many 1-based parse edges

> TL;DR: keep 0-based half-open as the one internal interval convention and
> convert 1-based input at explicit parse edges; IGV shows the aim (`Locus`) and
> the failure mode (`SearchCommand`, format codecs, and others each repeat the
> conversion), so the single boundary is a design goal, not enforced reality.

## The convention war this ends

Genomics file formats disagree on coordinates: BED and BAM binary storage count
from 0 with half-open intervals; GFF and VCF count from 1 with inclusive
endpoints, and SAM text stores POS as 1-based inclusive (IGV subtracts 1 on
read).[^1] A viewer that displays user-typed loci (1-based, human convention)
over data from both families must convert somewhere — the design question is
only *how many places*.

## IGV: one convention, a designed boundary — and leaks

IGV carries a common interval DTO, `Range {chr, start, end}`, whose javadoc
states the convention defensively: "Coordinates are intended to be 0-based
half-open. Please do not add or remove any fields (want to keep it very
simple)."[^2] Feature classes carry coordinate state in their own fields rather
than inheriting `Range`: `AbstractFeature` and `SAMAlignment` duplicate
chr/start/end, `VCFVariant` derives its end, and `ReadMate.getEnd()` throws
outright — the convention is enforced by discipline, not by the type.[^2]

`Locus` is the intended user-facing boundary: `chr:10-20` becomes internal
`start = 9, end = 20`, and `getFormattedLocusString` re-adds 1.[^3]
`Range.fromString` parses internal coordinates without conversion.[^4] But IGV
does not actually have one parse boundary: `SearchCommand.getStartEnd` is a
near-duplicate of `Locus.setStartEnd`, and `GFFCodec`, `VCFVariant`,
`SAMAlignment`, `HGVS`, and others convert 1-based input at their own parse
edges.[^4] Even `Range.overlaps` uses a closed `<=`/`>=` test, inconsistent with
half-open semantics at touching endpoints,[^2] and a single-position locus
formats back as a range: `chr1:10` parses to `9..10` and prints
`chr1:10-10`.[^3]

```text
  user string "chr1:10-20"
        |  Locus.parse: start = 10 - 1 = 9; end stays 20 (half-open end)
        v
  [ internal Range: chr1:9..20 - 0-based half-open ]  <-- convention, not type-enforced
        |  getFormattedLocusString: start + 1  (round-trips: "chr1:10-20")
        v
  user-facing display only; paint code reads the Range directly
```

## Why it holds up in a rewrite

The failure mode this prevents is distributed conversion: once three modules
each "know" the input might be 1-based, correctness becomes pairwise reasoning.
IGV is the live demonstration — the leaky sites above are exactly where
off-by-ones hide. In Rust the boundary can be made mechanical: a `Locus` newtype
whose `FromStr` is the *only* place 1-based enters and `Display` the only place
it leaves; internal code never parses coordinate strings at all, which is the
interval-shaped application of parse, don't validate
([[parse-dont-validate-in-rust]]), with 0-based and 1-based positions as
distinct types where both must cross a boundary
([[use-newtype-to-distinguish-same-shaped-values]]).

## Geneious cross-check: two conventions, but typed

Geneious Prime splits the difference differently — and arguably worse, though
more honestly. It runs **two coordinate conventions by purpose**: residue
indices are 0-based half-open, while annotation intervals are 1-based inclusive,
and the public API ships the converter (`asInterval()` bridges "1-based
inclusive max co-ordinates used by SequenceAnnotationInterval" into 0-based
exclusive) rather than unifying the shape.[^5] Its intervals also carry
semantics a per-base model lacks: zero-length between-bases ranges
(`max == min - 1` — cut sites) and orientation-swapped `getFrom()/getTo()`
(direction is per-interval). The lesson sharpens rather than weakens the claim
above: if you must expose both shapes (GenBank-style cut sites make
1-based-inclusive genuinely user-visible), make the **type** carry the
convention and keep exactly one named conversion — which is what Geneious
manages and IGV's five leaky edges do not.

## Related

- [[igv-desktop]] — the source reviewed for this pattern
- [[geneious-prime]] — the two-convention counterpoint: typed boundary, still
  two conventions
- [[whole-genome-view-kb-scaled-virtual-chromosome]] — the second unit change
  hiding in the same interval type: kb-scaled virtual-chromosome coordinates
- [[parse-dont-validate-in-rust]] — the general idiom: reject/convert at the
  edge, trust the type inside
- [[use-newtype-to-distinguish-same-shaped-values]] — 0-based and 1-based ints
  are the same shape; a newtype stops the mix-up
- [[validate-newtypes-at-construction]] — if `Locus` enforces validity in its
  constructor, the parse edge becomes the validator

## References

[^1]: BED file format spec (0-based, half-open), UCSC Genome Browser docs,
    <https://genome.ucsc.edu/FAQ/FAQformat.html#format1>; GFF/GTF spec (1-based,
    inclusive),
    <https://github.com/The-Sequence-Ontology/Specifications/blob/master/gff3.md>;
    SAM/BAM spec (SAM POS 1-based inclusive; BAM binary storage 0-based),
    <https://samtools.github.io/hts-specs/SAMv1.pdf>.

[^2]: `feature/Range.java:9-17,80-81`; parallel coordinate state:
    `feature/AbstractFeature.java:20-22`, `alignment/SAMAlignment.java:81-83`,
    `variant/vcf/VCFVariant.java:40,307-314` (derived end),
    `alignment/ReadMate.java:9-10,40` (`getEnd()` throws), igvteam/igv at commit
    `aa47fe9d`,
    <https://github.com/igvteam/igv/blob/aa47fe9d5bcd1fb6d03b8f63b97ec7840e3f12cf/src/main/java/org/igv/feature/Range.java#L9>.

[^3]: `feature/Locus.java:62,84-89` (`setStartEnd`, `getFormattedLocusString`),
    same commit,
    <https://github.com/igvteam/igv/blob/aa47fe9d5bcd1fb6d03b8f63b97ec7840e3f12cf/src/main/java/org/igv/feature/Locus.java#L62>.

[^4]: `feature/Range.java:117-126` (`fromString`);
    `ui/action/SearchCommand.java:567-579`, `feature/genome/HGVS.java:97-98`,
    `feature/tribble/GFFCodec.java:198-207`, `variant/vcf/VCFVariant.java:371`,
    `alignment/SAMAlignment.java:130-132`, same commit,
    <https://github.com/igvteam/igv/blob/aa47fe9d5bcd1fb6d03b8f63b97ec7840e3f12cf/src/main/java/org/igv/feature/Range.java#L117>.

[^5]: Geneious `SequenceAnnotationInterval` javadoc (`asInterval()`,
    between-bases case, per-interval direction) and `SequenceGapInformation`
    javadoc ("indices used in this class are 0-based"), Geneious Public API
    2027.0.1,
    <https://assets.geneious.com/developer/geneious/javadoc/latest/com/biomatters/geneious/publicapi/documents/sequence/SequenceAnnotationInterval.html>.

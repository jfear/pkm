---
status: seed
tags: [research]
updated: 2027-01-02
---

# Mate pairs are a signed expected distance on each read, not a mate object

> TL;DR: instead of storing a mate pointer/position per read, store per read one
> **signed number** — "the length of the 2 reads plus the distance between them"
> — whose sign encodes which side the mate is on; every paired-end library
> orientation (FF/FR/RF/RR) collapses into the sign, and reverse- complementing
> a read negates its value, so "left mate positive, right mate negative" holds
> forever.

## The two designs

IGV (view-only) models a mate as a position-only value object —
`ReadMate {chr, start, negativeStrand, mapped}`, whose `getEnd()` literally
throws — and forms pairs at load/pack time by read name, gated on primary +
mate-mapped + same-chromosome; the pair is a render-time view over two records
([[igv-desktop]] alignments).[^1] Geneious (an editor) goes further and deletes
the mate object entirely: each read carries its own `expected distance to mate`,
signed, and the interface javadoc spells out the convention table for real
instruments.[^2]

  | library orientation                   | unaligned signs (mate1, mate2) | in alignment, correctly oriented   |
  | ---                                   | ---                            | ---                                |
  | Forward/Forward (Solid)               | `+ , −`                        | order may swap → signs swap        |
  | Forward/Reverse (Illumina short-read) | `+ , +`                        | left read `+`, right read `−`      |
  | Reverse/Forward (Illumina long-read)  | `− , −`                        | left `+`, right `−` after negation |
  | Reverse/Reverse (454/NCBI)            | `− , +`                        | order swaps → left `+`, right `−`  |

The normalization rule, verbatim: "no matter what the sequencing technology
used, when reads are correctly orientated in the alignment, the left-hand read
will have a positive expected distance and the right-hand read will have a
negative expected distance"; placing a read reverse-complemented negates its
stored value.[^2]

```text
  read A ──── +d ────────────────▶ read B        d = len(A) + gap + len(B)
  (left mate always looks right, right mate always looks left)
```

## What it buys, what it costs

Wins: no mate struct to keep in sync when reads are reordered, trimmed, reverse-
complemented, or split across containers; mate-linking for display is a
sign+tie-line over one number; "expected insert size" survives as a real number
the aligner/kit declared, instead of IGV-style flag bits plus inferred insert
size; the library-orientation matrix stops existing as code at all. Costs:
transformation rules (negate-on-revcomp) must be honored at every edit — a
silent wrong sign is a wrong pairing; and a read mapping to multiple locations
must carry per-location mate intents. This is an *intent* encoding (where the
library says the mate should be), complementary to — not a replacement for — the
*observed* mate position from the aligner; a practical model stores both:
observed (`chr, pos, strand` from BAM) for exact linkage, signed expectation for
orientation logic and pairing heuristics.

Both data points converge on the same rule for any Rust alignment model: **do
not model the mate as a first-class object with a span** — IGV's mate has no end
by design (`getEnd()` throws), Geneious's mate has no object at all.

## Related

- [[geneious-prime]] — the source of the signed-distance design
- [[igv-desktop]] — mate-as-position-only, the weaker form of the same rule
- [[store-ungapped-derive-gapped-views]] — the sibling Geneious trick; both
  exist to make read rows cheap views over shared truth
- [[interval-packing-is-layout-not-aggregation]] — the row layout whose
  none/nearby/all variants consume this signed distance for mate linking
- [[parse-dont-validate-in-rust]] — parse library conventions into the sign at
  import; downstream code never sees FF/RF/RR

## References

[^1]: `alignment/ReadMate.java:40-42` and `alignment/AlignmentPacker.java`
    (`isPairable`), igvteam/igv at commit `aa47fe9d`,
    <https://github.com/igvteam/igv/blob/aa47fe9d5bcd1fb6d03b8f63b97ec7840e3f12cf/src/main/java/org/igv/alignment/ReadMate.java#L40>.

[^2]: `PairedReads` javadoc (per-technology sign table; "the mate distance is
    defined as the length of the 2 reads plus the distance between them";
    negation under reverse-complement; orientation normalization quote),
    Geneious Public API 2027.0.1,
    <https://assets.geneious.com/developer/geneious/javadoc/latest/com/biomatters/geneious/publicapi/documents/sequence/PairedReads.html>.

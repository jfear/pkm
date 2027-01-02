---
status: seed
tags: [research, software-architecture]
updated: 2027-01-02
---

# Ingest vs stream: the ingest boundary is a product decision, not an architecture default

> TL;DR: a genome tool must pick a spine — **stream** tiles/records from indexed
> source files forever (IGV), or **ingest** everything once into its own
> document/store model and never read the source format again (Geneious); the
> decision variable is whether the user edits the data or only observes it.

## The two spines

```text
 STREAM (IGV)                         INGEST (Geneious)
 file(.bam/.bigWig/.fai)              file(SAM/BAM/VCF/FASTA…)
   │ random access, forever              │ decode once (bundled htsjdk…)
   ▼                                     ▼
 cache tiles/records                  convert → document model
   │ (zoom-keyed, LRU)                   │ compress rows to disk list +
   ▼                                     │ precompute summary, inline
 paint viewport                       store (repository: XML + index)
   └─ source is source of truth          ▼
                                      lazy-load document; edit in place;
                                      store is source of truth
```

IGV never copies the source: indexed files are read on demand, tile by tile and
zoom by zoom (the BAM index is the access architecture — see [[igv-desktop]]),
and the 2011 correspondence's framing is tools able to "scale to very large data
sets".[^1] Remote BAMs are range-read rather than imported, and there is no
editing story at all. Geneious converts everything at import — its SAM importer
ships htsjdk 3.0.5 and turns BAM into a `SequenceAlignmentDocument` per
reference with qualities as graph objects — and afterwards the file format is
dead to the application; scale is then handled inside the model
(`SequenceListOnDisk` lazy row lists, ingest-time `SequenceListSummary`
aggregates).[^2]

## What each choice buys and forfeits

  | axis                                                                   | stream                                         | ingest                                                             |
  | ---                                                                    | ---                                            | ---                                                                |
  | open huge/remote data                                                  | seconds, zero copy                             | import time + disk                                                 |
  | freshness of source                                                    | always current                                 | snapshot at import                                                 |
  | editing/annotating                                                     | bolted on, awkward                             | native — the whole point                                           |
  | uniform local/remote                                                   | per-format remote readers (htsget, HTTP range) | one `DatabaseService` interface; remote docs are lazy placeholders |
  | cross-format features (coverage of anything, search across everything) | per-format code paths                          | free — one document model                                          |
  | provenance / history                                                   | none                                           | per-document operation log                                         |
  | failure mode                                                           | remote index missing at worst time             | silent staleness vs source                                         |

Geneious even encodes the trade-off in its API shapes: the
`PluginDocument`/`AnnotatedPluginDocument` split plus `SummaryDocument`
placeholders make *remote* documents behave like *not-yet-ingested* ones — lazy
ingest as folder semantics (see [[metadata-content-split-urn-identity]]).

## The design rule

Don't argue which spine is better; locate the decision variable. **Observe-only
tools stream; workbenches ingest.** Mixed products should pick the spine for
their primary workload and demote the other to an adapter: a Rust workbench can
expose a remote BAM as a lazy row list whose rows decode on `get(i)` —
Geneious's `SequenceListOnDisk` is exactly that shape, and it ports to a remote
source without importing the platform's store. Conversely an IGV-style viewer
that wants annotation persistence should not grow a document store; it should
attach sidecar files — ingest is a cliff you walk off deliberately.

The rest of the architecture follows the spine, not the other way around:
cache/zoom strategy ([[zoom-keyed-tile-cache-not-pyramid]] is the *stream*
answer; precompute-once-with-declared-approximation is the *ingest* answer),
where identity lives (streaming tools have file paths; ingest tools need URNs),
and even the data model (streamed records stay format-shaped; ingested data gets
normalized to one representation).

## Related

- [[geneious-prime]] — the ingest pole, in full detail
- [[igv-desktop]] — the stream pole
- [[metadata-content-split-urn-identity]] — identity machinery only ingest tools
  need
- [[zoom-keyed-tile-cache-not-pyramid]] — the streaming spine's answer to
  multi-resolution
- [[store-ungapped-derive-gapped-views]] — normalized-after-ingest
  representation that streaming never forces on you

## References

[^1]: Robinson et al., "Integrative Genomics Viewer", *Nature Biotechnology* 29,
    24–26 (2011) (the correspondence's accessible text calls for tools able to
    "scale to very large data sets"),
    <http://www.nature.com/nbt/journal/v29/n1/abs/nbt.1754.html>; index and
    on-demand access details from [[igv-desktop]].

[^2]: Geneious SDK devkit for Geneious Prime 2027: `SamImporterPlugin` bundles
    `htsjdk-3.0.5.jar` (+ `ngs-java` for SRA); `SequenceListOnDisk` ("loaded
    from disk on demand rather than all stored in memory") and
    `SequenceListSummary` javadocs,
    <https://assets.geneious.com/developer/geneious/javadoc/latest/com/biomatters/geneious/publicapi/documents/sequence/SequenceListOnDisk.html>.

---
status: seed
tags: [research, software-architecture]
updated: 2027-01-02
---

# Split metadata from content, and give documents a URN

> TL;DR: browse-fast/edit-safe data browsers want three separations — an
> identity (URN) independent of location, a **metadata wrapper** that is what
> databases index and tables render, and **lazy content** behind it; Geneious's
> `AnnotatedPluginDocument` + `PluginDocument` + soft-reference loading is the
> mature shape, and garbage collection falls out as URN reachability.

## The three-layer split

```text
  ┌─ AnnotatedPluginDocument ────────────────────────────┐
  │ URN (primary key, location-independent)              │
  │ name · searchable fields · notes · revision          │
  │ provenance history · referenced URNs (strong/weak)   │
  │ ┌─ SoftReference ─┐                                  │
  │ │ PluginDocument  │  content: XML round-trip,        │
  │ │ (lazy, loaded)  │  may externalize bulk to file,   │
  │ └─────────────────┘  may size-check before load      │
  └──────────────────────────────────────────────────────┘
     index & table render the wrapper; content loads on demand
```

The wrapper javadoc makes the discipline concrete: metadata accessors are free;
calling `getDocument()` "will cause the entire document to be loaded from disk
into memory if it is not already loaded. This can be very time-consuming";
content is held by `SoftReference` (the GC can reclaim it, the wrapper reloads);
a memory pre-flight hook (`getSizeRequiredToLoadIntoMemory`) lets the app refuse
rather than thrash.[^1] Identity is a URN per document, "persistent,
location-independent", and is the primary key of every database — move a
document between folders/servers and references keep working; aliases
(`AliasDocument`) are URN-following symlinks the UI resolves while operations
always act on the original.[^2]

Two mechanisms pay for the split:

- **Remote = not-yet-loaded.** A `SummaryDocument` is a wrapper whose content is
  a placeholder plus a source-service pointer; the UI shows a Download button
  and the folder behaves identically local or remote — distributed folders are
  just lazy ingest (see [[ingest-vs-stream-genome-data]]).[^3]
- **GC by reachability.** Databases implementing write access must, by the
  abstract class's contract, reference-count URNs: adding a document increments
  counts of already-stored referenced documents; deleting one parks
  still-referenced content in an invisible region until unreferenced.[^4] The
  repository garbage-collects by URN graph reachability — no path bookkeeping.

And querying gets the payoff: because fields live on the wrapper, "search a
million documents" and "filter by sample" never touch content — Geneious's
Lucene-indexed field queries run entirely against metadata,[^5] the opposite of
IGV, where there is no metadata layer and sample filtering is a
presentation-layer pass in the UI ([[igv-desktop]] samples).

## Rust rendering

`struct MetaDoc { urn: Urn, name, fields, refs, revision }` +
`enum ContentRef { Loaded(Arc<Content>), Placeholder { source: ServiceId }, Unloaded }`
with a byte-budgeted `Lru<Urn, Arc<Content>>` in the repo layer;
`fn load(&self, budget) -> Result<Arc<Content>>` surfaces the pre-flight check.
The wrapper/content split is also the natural serde boundary: metadata
(indexable, small, versioned in the DB) vs content (blob, self-versioning). The
trap to avoid: the two-way live views Geneious builds *on top* of the split
(`getDocument()` returning mutable content that wrappers re-save) is a
borrow-checker fight — hand out `Arc<Content>`, edit by replacement + revision
bump.

## Related

- [[geneious-prime]] — the source reviewed for this pattern
- [[ingest-vs-stream-genome-data]] — placeholders are lazy ingest; the split is
  what makes remote/local uniform
- [[store-ungapped-derive-gapped-views]] — alignment rows reference ungapped
  originals by URN; this identity layer is why that's cheap
- [[snapshot-attach-not-event-replay]] — revision-stamped content, heal by
  re-load
- [[avoid-global-mutable-state]] — per-document revision + explicit load beats
  ambient caches

## References

[^1]: `AnnotatedPluginDocument` and
    `PluginDocument.SizeRequiredToLoadIntoMemoryProvider` javadocs, Geneious
    Public API 2027.0.1,
    <https://assets.geneious.com/developer/geneious/javadoc/latest/com/biomatters/geneious/publicapi/documents/AnnotatedPluginDocument.html>.

[^2]: `URN` javadoc ("persistent, location-independent, resource identifiers")
    and `AliasDocument` javadoc (originals always passed to viewers/operations),
    <https://assets.geneious.com/developer/geneious/javadoc/latest/com/biomatters/geneious/publicapi/documents/URN.html>.

[^3]: `SummaryDocument` javadoc (Download-button placeholder;
    `setSourceService`),
    <https://assets.geneious.com/developer/geneious/javadoc/latest/com/biomatters/geneious/publicapi/documents/SummaryDocument.html>.

[^4]: `WritableDatabaseService` javadoc (reference-count / invisible-region
    contract for add and remove),
    <https://assets.geneious.com/developer/geneious/javadoc/latest/com/biomatters/geneious/publicapi/databaseservice/WritableDatabaseService.html>.

[^5]: `DocumentField` javadoc; local repository Lucene index and per-document
    XML files (`.xml`) evidenced in `LocalDatabasePlugin.jar` constant pool
    (`FSDirectory`, `IndexWriter`, `data.index`, `commit.lock`), Geneious SDK
    devkit for Geneious Prime 2027,
    <https://assets.geneious.com/developer/geneious-devkit.zip>.

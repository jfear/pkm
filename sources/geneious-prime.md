---
status: growing
tags: [research, tooling]
updated: 2027-01-02
---

# Geneious Prime SDK: a microkernel genome workbench, and where it diverges from IGV

> TL;DR: Geneious Prime is a closed-source app whose entire product surface —
> sequence viewer, local database, assemblers, importers — is a set of ~111
> plugins over its plugin API (1,341 classes; first-party plugins also link
> internal shared jars); its data model inverts IGV's at the ingest boundary
> (**documents are ingested and edited, not streamed**) and independently
> reinvents the same representation truths: packing is layout, aggregation is
> declared, and the gap model is its one genuinely novel move — store every
> sequence ungapped, keep gaps as a cheap transform, and let gapped rows be live
> views over ungapped originals.

- Author: Biomatters (Geneious team; GitHub org `biomatters`)
- Kind: repo (Plugin Development Kit: closed-source app runtime + public plugin
  API + devkit docs)
- Canonical URL: <https://geneious.com/api-developers>; devkit
  <https://assets.geneious.com/developer/geneious-devkit.zip>; javadoc
  <https://assets.geneious.com/developer/geneious/javadoc/latest/index.html>
- Accessed: 2027-01-02 (Plugin Development Kit for Geneious Prime 2027, internal
  branch `release/2027_0`, shipped jars dated 2026-11-30; bundled javadoc
  version "PublicAPI 2027.0.1")

Evidence note: the app is closed source. Claims here rest on three layers: (i)
the plugin-facing javadoc (510 class pages; quotable, public — cited by class
URL below); (ii) the 17 example plugins shipped with source; (iii)
structure-level forensics of the jars bundled in the devkit — class listings and
bytecode constant-pool names, no decompilation. The implementation is partially
name-obfuscated, so internal mechanics are stated only at the resolution
obfuscation allows; anything beyond that is flagged.

## Summary (their claims, their framing)

### Architecture

**One plugin API, everything else plugins.** The devkit bundles a full runtime:
the kernel (`iSeek.jar`, ~1,890 classes — the product's 1990s name survives) is
bootstrap, plugin manager, the central document table, licensing, and CLI; the
documented plugin-development classpath is `GeneiousPublicAPI.jar` plus
`jebl.jar` (which bundles the open-source ancestors **jebl**, the Java
Evolutionary Biology Library — Geneious's academic ancestor, by the same
founders — and `org.virion.jam`, its Swing kit) and `jdom.jar`.[^1] The README
says the quiet part out loud: "many parts of the standard Geneious application,
such as the sequence viewer and local database service, are implemented through"
this API.[^2] First-party plugins are not restricted to that classpath, though:
75 of the 111 bundled plugin directories also reference internal classes in
`lib/common.jar` (69) or `lib/PrivateAPI.jar` (31) — including the sequence
viewer (`SequenceViewerPlugin.jar`, 1,285 classes), the local database, and the
htsjdk-based SAM importer — and `CloudPlugin` references a class in another
plugin's jar (`AlignmentPlugin`'s `AssemblyReportDocumentHtmlExporter`).
Dependency arrows still point inward to the platform (no public-API → plugin
edge); the public API is the external contract, while first-party plugins are
privileged insiders. IGV's package tangle (`track→ui`, `alignment→ui`) has no
counterpart here.[^3]

**Registration is manual by design.** A plugin is one `GeneiousPlugin` subclass
named in a two-key `plugin.properties`, distributed as `.gplugin`; extensions
are hand-returned arrays from virtual methods — `getServices()`,
`getDocumentOperations()`, `getDocumentFileImporters()`,
`getDocumentFileExporters()`, `getDocumentViewerFactories()`,
`getDocumentActions()`, `getSequenceAnnotationGenerators()`,
`getSequenceGraphFactories()`, plus `getAssemblers()`,
`getSequenceViewerExtensionFactories()`, `getTreeViewerExtensionFactories()`,
`getDocumentTypes()`.[^4] No annotations, no ServiceLoader, no OSGi. API
compatibility is declared by the extension itself as a version range (`String`
min, full compare; `int` max, major-only).

**Viewers are capability-negotiated.** A `DocumentViewerFactory` declares
`DocumentSelectionSignature[]` ("N documents, of class C…") and a
`ViewPrecedence`; the kernel picks the highest-precedence match, with
first-party fallback factories installed as ordinary plugins (no-viewer,
summary-document, document-from-future-version, license-required fallbacks are
literally classes in the kernel's plugin package).[^5] "Can you open this?" is a
data-shaped chain of responsibility, not a method override.

**Two-object documents.** `PluginDocument` (content) is an XML round-trip:
public no-arg constructor + `toXML()/fromXML(org.jdom.Element)`, with a
downgrade-versioning contract (`OldVersionCompatible` +
`VersionSupportType.{FormatLastChanged, FormatLastExtended, OldestVersionSerializableTo}`)
because plugins — and their formats — can be downgraded independently of the
app.[^6] `AnnotatedPluginDocument` is the metadata + lifecycle wrapper
everything else manipulates: name, searchable fields, notes, provenance history,
revision number, a **URN** (location-independent persistent id — the primary key
of every database), lazy content loading behind a soft reference with a
pre-flight memory-budget hook (`SizeRequiredToLoadIntoMemoryProvider`),
per-document lock object, and weak-reference change listeners.[^7]
`SummaryDocument` is a downloadable placeholder from a remote service;
`AliasDocument` is a symlink the UI follows; databases reference-count documents
by URN and park still-referenced deleted docs in an invisible region — GC
semantics written into the abstract class every database author implements.[^8]

**Threading is a documented contract, not types.** `@MustReturnPromptly`: "under
50 ms, … may be called from the Swing thread … must never wait on network IO"
(services cache + background-refresh instead); `@MayReturnSlowly`: "never …
called from the Swing thread".[^9] Operations and importers run on background
threads and must be thread-safe (example-plugin comments); `ThreadUtilities`
(`invokeLater/invokeAndWait/invokeNowOrWait/invokeNowOrLater`) is the whole
marshalling surface; the document lock's javadoc forbids holding it across slow
calls. There is **no event bus** — per-object Swing listeners
(`addWeakReferenceDocumentListener`) and virion `SimpleListenerManager`
plumbing; cross-viewer messaging goes through named
`DocumentViewerMessageHandler` pairs.[^10]

**Persistence.** The local database is one XML file per document keyed by
repository id inside real folders, plus file indexes, a `commit.lock`, and a
**Lucene 2.9.3** full-text/metadata index (ancient pin = index-format
compatibility kept for a decade+; self-healing: "crashes Lucene… will wipe index
and rebuild").[^11] The remote/local folder model is uniform: any
`DatabaseService` answers `Query` via `RetrieveCallback` pushes; unfetched
remote documents surface as `SummaryDocument` placeholders with a source-service
pointer — lazy distributed folders.

**Rendering.** Swing immediate-mode, viewport-parameterized: the viewer canvas
paints through a `SequenceViewerPainter` handed
`PaintParameters{Graphics2D, clip rect, viewport rect, AffineTransform, Region enum}`;
residue→pixel is the transform, and the canvas is split into regions
(sequence/annotations/graphs) painted in passes.[^12] Plugin-supplied graph
bands (`SequenceGraph`) receive their residues up front and `draw()` viewport
sections — the platform loads, the extension draws. The extension API is rich
precisely here: `SequenceViewerExtension` places components in named locations,
statistics sections, toolbar actions; graphs can opt out by returning null from
the factory.[^13]

### Data models

**Coordinates: two conventions by purpose.** Residue indices are 0-based
half-open (gap math, `countGaps(startInclusive, endIndexExclusive)`); annotation
coordinates are **1-based inclusive** — `SequenceAnnotationInterval` carries the
conversion helper `asInterval()` that crosses "1-based inclusive max
co-ordinates used by SequenceAnnotationInterval" into "0-based exclusive
max".[^14] Intervals also encode things most browsers don't: zero-length
between-bases ranges (`max == min - 1` — cut sites), per-interval **direction**
(`leftToRight/rightToLeft/none/bothWays`, with `getFrom() > getTo()` when
right-to-left), and out-of-sequence intervals (partial views). Circularity is a
sequence property (`isCircular()`), not a coordinate space. There is **no
whole-genome virtual chromosome** — no analogue of IGV's kb-scaled `"All"`;
instead a length threshold, `GENOME_SEQUENCE_THRESHOLD = 100_000`, flips
serialization and viewer defaults ("A String representation of human chr1
requires 500 MB" is the javadoc's own rationale for preferring
`getCharSequence()`).[^15] See [[genomic-coordinates-half-open-one-boundary]]
(Geneious cross-check).

**Sequences: memory-typed by construction.** Nucleotide vs protein is decided by
which interface the class implements ("Geneious relies on these interfaces for
determining the type").[^16] The public hierarchy carries the compact encodings:
`Compact{2BitDna,2BitRna,3Bit,4Bit,5Bit}CharSequence` (bits per residue in the
class name, wider bit-width = wider alphabet; `…WithEndGaps` variants store
terminal gaps as **counts, not data**), and an `ImmutableSequence` family whose
flyweight members —
`ImmutableSequenceBackedByNIntegers{AminoAcid,Nucleotide,NucleotideGraph}`, N =
1..30 — hold a whole short read (residues, end gaps, quality, trims, mapping
quality, mate count) in N machine integers with no arrays, plus builder-level
name-pattern compression.[^17] After an edit the previously-handed-out
`CharSequence` "must not change" — consumers re-fetch; immutability is the
contract.[^18]

**The gap model (the signature decision).** "Gap characters (-) are only allowed
on sequences within a SequenceAlignmentDocument. Stand-alone sequences may not
contain gaps."[^19] An alignment row keeps the **ungapped original in a separate
document referenced by URN** (dropped and inlined if edited diverges), and the
gapped↔ungapped map is a shared precomputed structure, `SequenceGapInformation`
(~0.5 bytes/base for internal gaps; end gaps separately modeled by
`EndGapsManager`, which indexes "for every 256 residues … all possible sequences
that could cover that range").[^20] The mechanism that makes this pay: **tracks
are annotation lists, not residues** (same word, completely different meaning vs
IGV), and aligned rows do not duplicate them — `getTrackManager()` on a row
returns a *gap-inserting live view*: the javadoc example is ungapped GATTACA
with annotation 2→4, aligned as GA-TTACA, seen as 2→5 though "it doesn't store a
copy of the track", and **edits propagate back**
(`createGapInsertingManager`/`createGapRemovingManager`, two-way
propagation).[^21] See [[store-ungapped-derive-gapped-views]].

**Pairs are signed numbers, not objects.** `PairedReads`: each read stores its
expected mate distance **signed** ("the length of the 2 reads plus the distance
between them"), with per-technology conventions (FF/FR/RF/RR — Solid, Illumina
short/long, 454) absorbed into the sign, normalized so that "no matter what the
sequencing technology used, when reads are correctly orientated in the
alignment, the left-hand read will have a positive expected distance and the
right-hand read will have a negative expected distance"; reverse-complementing a
row negates its value.[^22] No mate struct, no orientation special-casing at
render time. See [[mate-as-signed-expected-distance]].

**Row layout is packing, again layout-only.** `AlignmentLayout`: "Each sequence
is assigned to a row number such that all the sequences in a row do not
overlap", with three stock variants that optionally link mates into the same row
(none / nearby / all), streamed on demand with a bounded column cache.[^23]
Corroborates [[interval-packing-is-layout-not-aggregation]] from an independent
codebase.

**Scale lives in on-disk row lists and ingest-time summaries, not tiles.**
`SequenceListOnDisk extends AbstractList`: alignment/contig rows "loaded from
disk on demand rather than all stored in memory", immutable except for cache,
thread-safe, built by a two-pass compressing builder (analyze names → compress
into `ImmutableSequence`s; when rows may have gaps, they are **sorted by
leading-gap count** for fast column access); an `AlignmentData` bundle = on-disk
rows + `EndGapsManager` + `PairedReadManager` + 3 layouts.[^24]
`SequenceListSummary` is computed once during import (disk-backed while
building, then serialized via `XMLSerializable`): coverage with **declared
approximation** (ask 70–90, may answer 64–96 — power-of-two buckets are my
inference), coverage mean/max/stddev, columns-with-gaps BitSet, per-column
pairwise similarity (identical vs non-identical pairs), char frequency, %GC,
length/quality distributions, annotation counts, multi-location mapping
flag.[^25] There are no zoom-keyed tiles because there is no zoom-dependent
aggregation regime — rows are rows at every scale. Contrast
[[zoom-keyed-tile-cache-not-pyramid]] and [[ingest-vs-stream-genome-data]].

**Annotations are one flat record; variants are annotations.**
`SequenceAnnotation` = name + **string** type + qualifier key-values +
intervals; 80 well-known type constants, open vocabulary, grouping by type
(`SequenceAnnotationGroup`: EDITING_HISTORY, PRIMER, STRUCTURE) or by qualifier
(`KEY_ANNOTATION_GROUP`); trims and editing history are annotations too.[^26]
The public API has **no Variant/Allele/Genotype types**: the bundled VCF plugin
parses records into `SequenceAnnotation`s with intervals and qualifiers and
writes them through the shared annotation-importer framework, which attaches
them via `SequenceTrack`s (constant-pool evidence: `VcfParser` references
`SequenceAnnotation{,Interval,Qualifier}`; the `lib/common.jar`
`fileimportexport/annotationimporter` classes reference both
`SequenceAnnotation` and `SequenceTrack`; `VcfDocumentExporter` references
`SequenceTrack`).[^27] The plugin's own `VcfParser$Variant` is a private parsing
helper, not a public model type. Genotypes are qualifier payloads. IGV builds a
typed variant object model; Geneious normalizes everything into one
attribute-bag record.

**Qualities and traces are separate optional axes.** `NucleotideGraph`:
per-residue Phred-like quality *and/or* raw 4-channel trace values with a
monotonic base-call→trace-position mapping ("a base isn't called at every
position"); capability added by interface mixin
(`NucleotideGraphSequenceDocument`), FASTQ being the quality-only degenerate
case (`CompactQualityOnlyGraph`).[^28] No IGV analogue — IGV reads qualities,
never traces.

**Metadata is the query layer.** No sample-filter concept: multi-sample data is
document **fields** (`DocumentField` + typed `Constraint` family — date/
string/numeric comparisons — over `AnnotatedPluginDocument`, Lucene-indexed by
the local repo); filtering is a query executed by the database service, the
opposite of IGV's presentation-layer `SampleFilter` (it walks all tracks,
setting visibility; the live path is `evaluateSamples()`, `evaluate()` itself
uncalled at this commit — [[igv-desktop]] samples).[^29] See
[[metadata-content-split-urn-identity]].

### My take (my claims, linked to my notes)

**What Geneious is, in corpus terms:** the genuine
[[plugin-microkernel-in-rust]] existence proof that IGV pass 3 said wouldn't be
needed — the whole product is an extension set over a frozen API, with ecosystem
addressing (`PluginUtilities.getGeneiousService(id)`,
`getCategoryOperation(Category)` + string-keyed option injection, which is what
makes workflows data rather than scripts). And yet the kernel mechanics are
framework-free: `getXxx()` arrays are `Vec<Box<dyn Extension>>` assembled at
wiring — the strongest evidence seen that a microkernel needs *discipline*, not
a plugin framework. Dependency rule: strict inward (the API crate *is* the
dependency rule), but Swing leaks into the port surface
(`getComponent(): JComponent`) — layered-kernel with a GUI-shaped hole, unlike
[[fcis-in-rust]] pure cores. The threading annotations
(`@MustReturnPromptly`/<50 ms vs `@MayReturnSlowly`) are the best-documented
version of UI-thread discipline anywhere; the Rust translation is to promote the
annotation to types (`Prompt` vs `Slow(Token)`). No global event bus — Geneious
independently avoids the exact failure the IGV review flagged
([[avoid-global-mutable-state]]).

**The ingest-boundary fork.** IGV streams tiles from indexed remote files
forever; Geneious converts everything (even BAM, via bundled htsjdk 3.0.5) into
its own document/repository model once, and never looks at the source format
again. This is not laziness — it is what makes in-app editing, annotation,
provenance (`DocumentHistory` operation graphs powering parent–descendant
viewers), uniform local/remote folders, and offline work possible; and its cost
is no zero-copy remote browsing and re-import for huge datasets. The decision
variable: *does the user edit the data or only observe it* — see
[[ingest-vs-stream-genome-data]].

**Representation truths that replicate across codebases** (the point of this
review): packing is layout and never aggregation (Geneious: `AlignmentLayout`,
corroborated); aggregate summaries must declare their semantics and their
approximation (Geneious serializes a fixed summary set at ingest with a declared
range widening — ask 70–90, may answer 64–96 — where IGV keys tiles by window
function [[zoom-keyed-tile-cache-not-pyramid]]); coordinates want one internal
shape — Geneious instead *types* the two shapes it has (0-based residues vs
1-based inclusive intervals) and ships the converter, which is better than IGV's
leaky-single-convention but still two conventions
([[genomic-coordinates-half-open-one-boundary]]); optionality is often encoded
by absent interfaces/annotations rather than sentinels, though not universally —
`getMateIndex` returns `-1` for "no mate" — so Geneious does not abolish IGV's
`AbstractFeature.start = -1` anti-pattern ([[igv-desktop]]).

**Fresh patterns, graduated:** [[store-ungapped-derive-gapped-views]] (the gap
model — Geneious's most transferable idea, portable even into an IGV-style
streaming viewer), [[mate-as-signed-expected-distance]] (kills the mate object;
subsumes IGV's mate-as-position-only),
[[open-string-vocabulary-annotation-types]] (an open type vocabulary that
accretes constants instead of forcing a type-list release),
[[metadata-content-split-urn-identity]] (identity decoupled from storage and
content), [[ingest-vs-stream-genome-data]] (the spine choice both products
embody). Remaining unknowns are kernel-internal: undo strategy, deep-zoom paint
path, session restore — obfuscated or outside the public API; the review passes
state them as open rather than guessing.

## References

[^1]: Geneious Plugin Development Kit, bundled runtime: `iSeek.jar` class
    listing (`com/biomatters/iseek/{application,plugin,doctable,...}`),
    `lib/jebl.jar` (`jebl/**`, `org/virion/jam/**`), `lib/common.jar`;
    `setup.html` documents the plugin-development classpath as
    `GeneiousPublicAPI.jar`, `jebl.jar`, `jdom.jar`, devkit for Geneious Prime
    2027 (branch `release/2027_0`),
    <https://assets.geneious.com/developer/geneious-devkit.zip>.

[^2]: `READ_ME_FIRST.html`, Plugin Development Kit ("many parts of the standard
    Geneious application, such as the sequence viewer and local database
    service, are implemented through" the public API), same devkit;
    `SequenceViewerPlugin.jar` contents (1,285 classes incl.
    `SequenceViewerPanel`, `SequenceCanvas`, `rendering/SequenceViewerPainter`).

[^3]: Devkit jar bytecode constant-pool inspection (class references only, no
    decompilation): bundled-plugin jars reference `publicapi`/`jebl`/`virion`/
    `jdom` and third-party libs; 75/111 plugin directories also reference
    internal `lib/common.jar` (69) or `lib/PrivateAPI.jar` (31); `CloudPlugin`
    references `AlignmentPlugin`'s `AssemblyReportDocumentHtmlExporter`;
    contrast the IGV import-edge counts in [[igv-desktop]].

[^4]: `GeneiousPlugin` javadoc,
    <https://assets.geneious.com/developer/geneious/javadoc/latest/com/biomatters/geneious/publicapi/plugin/GeneiousPlugin.html>;
    example plugins: every `plugin.properties` has exactly `plugin-name` +
    `short-plugin-name` (e.g. `examples/HelloWorld/plugin.properties`);
    `getMinimumApiVersion()`/`getMaximumApiVersion()` semantics documented at
    `examples/BackTranslationPlugin/src/.../BackTranslationPlugin.java`.

[^5]: `DocumentViewerFactory` javadoc (`getSelectionSignatures`,
    `ViewPrecedence`, `createViewer` called on the Swing thread),
    <https://assets.geneious.com/developer/geneious/javadoc/latest/com/biomatters/geneious/publicapi/plugin/DocumentViewerFactory.html>;
    fallback factory classes (`NoDocumentViewerFactory`,
    `SummaryDocumentViewerFactory`, `DocumentFromFutureVersionViewerFactory`,
    `RequireLicensedViewerFactory`, `LoadDocumentsViewerFactory`) from the
    `iSeek.jar` class listing.

[^6]: `XMLSerializable`, `XMLSerializable.OldVersionCompatible`,
    `XMLSerializable.VersionSupportType` javadocs, e.g.
    <https://assets.geneious.com/developer/geneious/javadoc/latest/com/biomatters/geneious/publicapi/documents/XMLSerializable.VersionSupportType.html>.

[^7]: `PluginDocument`, `AnnotatedPluginDocument`, `URN`,
    `PluginDocument.SizeRequiredToLoadIntoMemoryProvider` javadocs, e.g.
    <https://assets.geneious.com/developer/geneious/javadoc/latest/com/biomatters/geneious/publicapi/documents/AnnotatedPluginDocument.html>.

[^8]: `SummaryDocument`, `AliasDocument`, `WritableDatabaseService` javadocs
    (reference-count + invisible-region contract), e.g.
    <https://assets.geneious.com/developer/geneious/javadoc/latest/com/biomatters/geneious/publicapi/databaseservice/WritableDatabaseService.html>.

[^9]: `MustReturnPromptly` and `MayReturnSlowly` javadocs (quotes verbatim),
    <https://assets.geneious.com/developer/geneious/javadoc/latest/com/biomatters/geneious/publicapi/plugin/MustReturnPromptly.html>;
    `AnnotatedPluginDocument.getLock()` javadoc; `ThreadUtilities` class
    listing.

[^10]: `DocumentListener`,
    `AnnotatedPluginDocument.addWeakReferenceDocumentListener`,
    `DocumentViewerMessageHandler` javadocs;
    `WeakSimpleListenerManager extends org.virion.jam.util.SimpleListenerManager`
    class listing.

[^11]: `LocalDatabasePlugin.jar` class listing
    (`LocalDatabaseService extends WritableDatabaseService`,
    `DirectoryRepositorySearchIndex`, `LuceneQuery`) and constant-pool strings
    (`FSDirectory`, `IndexWriter`, `data.index`, `files.index`, `commit.lock`,
    "Will wipe index and rebuild"); `lib/lucene-core-2.9.3.jar` bundled. (A
    developer handle survives verbatim in one shipped user-facing repository
    error string; genericized here.)

[^12]: `SequenceViewerPlugin.jar` structure:
    `SequenceCanvas.paint(Graphics, Rectangle, SequenceViewerPainter.PaintParameters.Region)`,
    `SequenceViewerPainter$PaintParameters{Graphics2D, Rectangle, Rectangle, AffineTransform, Region}`
    (public/protected member names survive obfuscation; internals do not).

[^13]: `SequenceGraphFactory`, `SequenceGraph`, `SequenceViewerExtension`
    javadocs; `examples/ExampleSequenceGraph2/`,
    `examples/ExampleSequenceViewerStatistics/`.

[^14]: `SequenceAnnotationInterval` javadoc (`asInterval()`: "0-based exclusive
    max co-ordinates rather than 1-based inclusive max co-ordinates used by
    SequenceAnnotationInterval"; between-bases case; direction enum),
    <https://assets.geneious.com/developer/geneious/javadoc/latest/com/biomatters/geneious/publicapi/documents/sequence/SequenceAnnotationInterval.html>;
    `SequenceGapInformation` javadoc ("indices used in this class are 0-based").

[^15]: `SequenceDocument` javadoc (`GENOME_SEQUENCE_THRESHOLD`, `isCircular()`,
    chr1-500MB quote),
    <https://assets.geneious.com/developer/geneious/javadoc/latest/com/biomatters/geneious/publicapi/documents/sequence/SequenceDocument.html>.

[^16]: `SequenceDocument` javadoc (must implement `NucleotideSequenceDocument`
    or `AminoAcidSequenceDocument`; "Geneious relies on these interfaces").

[^17]: `CompactCharSequence` family and `ImmutableSequence` javadocs +
    `GeneiousPublicAPI.jar` listing (`ImmutableSequenceBackedByNIntegers…`, N =
    1..30; `getNumberOfIntegersOfStorage()`; fused
    `getCharAndQualityAtIgnoringEndGaps()`).

[^18]: `SequenceDocument` javadoc immutability contract (original `CharSequence`
    must not change after edits).

[^19]: `SequenceDocument` javadoc (gaps only inside alignments), quote verbatim;
    `SequenceAlignmentDocument.getSequence(int)` javadoc ("normally contain
    gaps").

[^20]: `SequenceAlignmentDocument.ReferencedSequence` javadoc;
    `SequenceGapInformation` javadoc ("~0.5 bytes per base"; gapped/ungapped
    index translation); `EndGapsManager` javadoc (256-residue column hash).

[^21]: `SequenceTrack` javadoc (tracks-as-annotations; GATTACA gap-inserting
    example; two-way propagation) and `SequenceTrack.Manager`
    (`createGapInsertingManager`/`createGapRemovingManager`),
    <https://assets.geneious.com/developer/geneious/javadoc/latest/com/biomatters/geneious/publicapi/implementations/sequence/SequenceTrack.html>;
    cross-sequence track joining by name quoted from the same page.

[^22]: `PairedReads` javadoc (signed expected distances per technology; negation
    under reverse-complement; orientation normalization),
    <https://assets.geneious.com/developer/geneious/javadoc/latest/com/biomatters/geneious/publicapi/documents/sequence/PairedReads.html>.

[^23]: `AlignmentLayout` javadoc (row assignment; mate-linking variants;
    streaming/column cache); `SequenceListOnDisk.AlignmentData` javadoc (three
    stock layouts).

[^24]: `SequenceListOnDisk` javadoc (on-demand loading; immutability;
    `invokeWhileHoldingLock`; interlaced sharing) and
    `SequenceListOnDisk.Builder` javadoc (two-pass name compression; leading-gap
    sort; `shouldCreateContigOnDisk`).

[^25]: `SequenceListSummary` javadoc (build-phase disk backing;
    `XMLSerializable`; coverage approximation example "residues 70 through 90 …
    range 64 to 96"; metric list) and
    `SequenceListSummary.Coverage`/`.PairwiseSimilarity`.

[^26]: `SequenceAnnotation` javadoc (GenBank "features"; type constants; group
    keys), `SequenceAnnotationQualifier`, `SequenceAnnotationGroup` javadocs.

[^27]: `VcfImportPlugin.jar` constant-pool references: `VcfParser` →
    `SequenceAnnotation`, `SequenceAnnotationInterval`,
    `SequenceAnnotationQualifier`; `lib/common.jar`
    `fileimportexport/annotationimporter/*` → `SequenceAnnotation`,
    `SequenceTrack`; `VcfDocumentExporter`/`VcfExportOptions` → `SequenceTrack`
    (no Variant/Genotype classes exist in the public API; grep of the API jar;
    `VcfParser$Variant` is a private parser helper).

[^28]: `NucleotideGraph` javadoc (quality vs chromatogram axes; state numbers
    0=A,1=C,2=G,3=T; monotone `getChromatogramPositionForResidue`),
    `NucleotideGraphSequenceDocument`, `CompactQualityOnlyGraph`.

[^29]: `DocumentField`, `Constraint` javadocs (typed constraint family); Lucene
    indexing from the `LocalDatabasePlugin.jar` constant pool as in \[^11\];
    contrast IGV `SampleFilter` in [[igv-desktop]].

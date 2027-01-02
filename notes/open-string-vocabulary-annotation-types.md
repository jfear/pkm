---
status: seed
tags: [research, software-architecture]
updated: 2027-01-02
---

# Annotation type vocabularies should be open strings with curated constants

> TL;DR: annotate-data types (gene, CDS, primer, SNP, cut site, trim, …) want a
> **string vocabulary with well-known constants**, not a closed enum: the
> vocabulary outgrows any release cadence, importers invent types forever, and
> consumers only ever need the constants they care about — Geneious ships ~80
> constants and keeps the type string open to new kinds.

## The evidence from a long-lived system

Geneious's `SequenceAnnotation` is one flat record — name, **type string**,
qualifier key/values, intervals — and its type is a `String` with ~80 static
constants (`TYPE_CDS`, `TYPE_GENE`, `TYPE_PRIMER_BIND`, `TYPE_POLYMORPHISM`,
`TYPE_TRIMMED`, `TYPE_JUNCTION`, …), conventions layered on as reserved
prefixes: an invisible-type prefix, provenance qualifiers (`createdBy`,
`modifiedBy`), a group-by qualifier whose value joins annotations into viewer
rows, and separate well-known qualifier names (COLOR, editing-history original
bases, expression TPM/FPKM).[^1] Notably, **the feature taxonomy itself is
data**: trims are annotations, editing history is annotations, and VCF variants
are annotations with qualifier payloads — no per-format public model
classes.[^2] Grouping is a first-class concept (`SequenceAnnotationGroup` groups
*types* sharing a viewer row: PRIMER, STRUCTURE, EDITING_HISTORY), so UI
behavior attaches to the vocabulary, not to classes.[^3]

The trade is honest: zero type-safety on the discriminator. A misspelled type is
a runtime invisibility, not a compile error — but the consumers that matter
("give me all primers", "hide invisible types") query constants, and unknown
types degrade gracefully (shown as generic annotations) instead of crashing a
parser. Closed enums fail exactly inverted: they compile-check, then reject or
drop every type invented after the enum was written — which for an importer of
GenBank/GFF/VCF/EMBL from the whole world is most types. Rust's
`#[non_exhaustive]` is the middle ground for an enum you own
([[mark-public-types-non-exhaustive]]); [[avoid-stringly-typed-errors]] is the
counter-rule that keeps error kinds typed — strings are right on this boundary
because importers, not your release cadence, own the vocabulary. (IGV sits
between: string `type` on `AbstractFeature`, but format-specific model classes
beside it — [[igv-desktop]] features.)

## Rust rendering

```rust
#[derive(Clone, PartialEq, Eq, Hash)]
pub struct AnnotationKind(Cow<'static, str>);
impl AnnotationKind {
    pub const CDS: Self = Self(Cow::Borrowed("CDS"));
    pub const PRIMER_BIND: Self = Self(Cow::Borrowed("primer_bind"));
    // constants module, extendable without touching the type
}
```

`AnnotationKind(Cow<str>)` keeps interning possible (`Cow::Borrowed` for
constants) and equality is string equality; hot-path dispatch compares against
the constants (`kind == AnnotationKind::CDS`). Matching the constants as
patterns does not compile for this newtype — `Cow` is not structural-match
(rustc E0158) — so compare, or match on `kind.as_str()`. Keep the vocabulary
itself (constants, reserved prefixes, grouping table) in one module — the
discipline Geneious shows is that the openness lives in the **type**, the
curation lives in a **central list**, and graceful unknown-handling lives in
every **consumer**. This is the same mechanism as
[[capability-flags-not-version-negotiation]]: open identifiers beat closed enums
when the counterparty evolves faster than you ship.

## Related

- [[geneious-prime]] — the source reviewed for this pattern
- [[igv-desktop]] — middle position: string type plus model classes
- [[parse-dont-validate-in-rust]] — unknown types parse fine and degrade; they
  are never a validation failure
- [[capability-flags-not-version-negotiation]] — same open-vs-closed trade in
  protocol design
- [[mark-public-types-non-exhaustive]] — Rust's own middle ground for a closed
  enum that must still grow
- [[metadata-content-split-urn-identity]] — the flat annotation record rides the
  metadata layer, where open vocabularies are indexable

## References

[^1]: `SequenceAnnotation` javadoc ("Annotations are known as features in
    genbank format"; type constants list; invisible-type prefix;
    `KEY_CREATED_BY`, `KEY_ANNOTATION_GROUP`), Geneious Public API 2027.0.1,
    <https://assets.geneious.com/developer/geneious/javadoc/latest/com/biomatters/geneious/publicapi/documents/sequence/SequenceAnnotation.html>;
    `SequenceAnnotationQualifier` javadoc.

[^2]: `VcfImportPlugin.jar` constant-pool references: `VcfParser` references
    `SequenceAnnotation{,Interval,Qualifier}`; the shared
    `fileimportexport/annotationimporter` framework (in `lib/common.jar`) and
    `VcfDocumentExporter` reference `SequenceTrack`; no Variant/Genotype type
    exists in `GeneiousPublicAPI.jar` (`VcfParser$Variant` is a private parser
    helper); devkit <https://assets.geneious.com/developer/geneious-devkit.zip>.

[^3]: `SequenceAnnotationGroup` javadoc (groups of types sharing a viewer row;
    built-in groups),
    <https://assets.geneious.com/developer/geneious/javadoc/latest/com/biomatters/geneious/publicapi/documents/sequence/SequenceAnnotationGroup.html>.

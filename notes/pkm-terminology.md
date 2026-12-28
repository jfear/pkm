---
status: growing
tags: [pkm, research]
updated: 2026-01-03
---

# The PKM method landscape

> TL;DR: six named approaches, one shared insight — links beat hierarchy, and
> structure should live in notes, not folders.

Methods disagree about *workflow* but converge on *representation*: small atomic
units, written in your own words, connected explicitly. Below is the terminology
you'll hit anywhere in this space, and what each term contributed.

## Glossary

  | Term                 | Origin                                             | Core idea                                                                                                                                | Weakness                                                |
  | ---                  | ---                                                | ---                                                                                                                                      | ---                                                     |
  | Zettelkasten         | Luhmann (1950s), popularized by Ahrens[^ahrens]    | Atomic slip-boxes, densely linked; follow links, not categories                                                                          | No story for non-note material; cult of IDs             |
  | Second brain (BASB)  | Tiago Forte[^basb]                                 | CODE: Collect → Organize → Distill → Express; notes feed projects                                                                        | Workflow-heavy; "organizing" can become procrastination |
  | PARA                 | Forte[^para]                                       | Projects / Areas / Resources / Archive, ranked by actionability                                                                          | Ambiguous bucketing; organizes work, not thinking       |
  | Evergreen notes      | Andy Matuschak[^evergreen]                         | Notes that "evolve, contribute, and accumulate across projects"; atomic, concept-oriented, densely linked; associative over hierarchical | Demanding writing discipline                            |
  | Digital garden       | Manske, Appleton[^garden]                          | Public, topically-nurtured notes; latent-space navigation; maturity labels (seedling → evergreen) instead of folders                     | Can stay decorative without capture discipline          |
  | MOC (Map of Content) | introduced in the Obsidian/Luhmann community[^moc] | A hub note that curates links into a topic; a table of contents that is itself a note                                                    | Needs upkeep; MOC sprawl                                |

Supporting vocabulary: **literature note** (one note per source, in your words),
**daily note** (chronological capture), **inbox** (unprocessed queue),
**backlink** (auto-computed reverse link), **wiki link** (`[[name]]`, resolved
by title rather than path — which frees notes from fixed folders).

## The two axes that actually matter

```text
            capture-oriented (inboxes, pipelines)
                        │
              BASB ─────┤
              PARA ─────┤
                        │
 thinking ──────────────┼────────────── presentation-
 oriented               │                oriented
 (Zettelkasten,         │              (digital garden,
  evergreen notes)      │               published MOCs)
```

This vault sits on the thinking axis with a public-facing surface, so it takes:
atomicity + density from the Zettelkasten/evergreen side, maturity-as-metadata
from gardens, and a single tiny inbox from the capture side. PARA was rejected
as a top-level layout because "is homelab an Area or a Resource?" has no stable
answer — agents would misfile, and misfiled files break the one convention that
keeps a vault navigable. See [[pkm-vault-conventions]].

## Zettelkasten vs second brain, in one paragraph

A Zettelkasten is for *developing ideas* — you write to find out what you think,
and the box surprises you with connections.[^zkdiff] A second brain is for
*getting things done with information* — capture, distill, ship. A Zettelkasten
can live inside a second brain as its thinking engine; the reverse is rarely
true. Since this vault's stated purpose is "research related to current problems
I am trying to think through," the Zettelkasten pole is the default posture, and
projects/ borrows the second-brain idea of expiring containers.

## Related

- [[pkm-tooling-neovim]] — how the tooling implements these ideas in plain text
- [[pkm-vault-conventions]] — the conventions this vault distilled from the
  above

## References

[^ahrens]: Ahrens, S. *How to Take Smart Notes* (2017). The standard English
    treatment of Luhmann's method.

[^basb]: Forte, T. *Building a Second Brain* (2022). CODE framework.

[^para]: Forte, T. "The PARA Method." <https://fortelabs.com/blog/para/>

[^evergreen]: Matuschak, A. "Evergreen notes."
    <https://notes.andymatuschak.org/Evergreen_notes> — principles: atomic,
    concept-oriented, densely linked, associative ontologies.

[^garden]: Appleton, M. "A Brief History & Ethos of the Digital Garden."
    <https://maggieappleton.com/garden-history>

[^moc]: "Maps of Content," zettelkasten.de forum thread; popularized in Obsidian
    communities. <https://forum.zettelkasten.de/discussion/1198>

[^zkdiff]: Sascha, "Building a Second Brain and the Zettelkasten Method in
    comparison."
    <https://zettelkasten.de/posts/building-a-second-brain-and-zettelkasten/>

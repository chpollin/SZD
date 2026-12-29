# Variant: one ontology in one namespace

Proposal of 2026-12-29, not in force. It merges the three modules of the present state, `szdo:` 2.2.0, `nachlass:` 0.4.0 and `grounds:` 0.2.0, into one ontology under `https://gams.uni-graz.at/o:szd.ontology`. The present files in the parent folder stay valid until the operator decides. After a yes this variant replaces them and the folder is removed, after a no only the folder is removed.

## Files

- `szd-ontology.ttl` is the draft of version 3.0.0.
- `migration-v3.csv` holds one row with decision and reason for every term of the three modules and for the terms of version 1.0 that stand online.
- `check_variant.py` runs the checks. Its head describes the four parts and their arguments.

## Why one namespace

Only the GAMS address resolves. `https://w3id.org/nachlass#` and `https://w3id.org/grounds#` are not registered. Almost every term of `nachlass:` has a counterpart in `szdo:`, so a reader meets each idea twice, and the search data use neither side address. In the variant the alignment to RiC-O, LRMer, CIDOC CRM and PROV-O starts at the `szdo:` term itself.

## Parts

1. The estate and its objects
2. Works and editions
3. Persons and institutions
4. Events, places and provenance
5. General statements
6. Assertions and what they rest on, the former `grounds:`
7. Simplified statements of the search data, the terms `szd-TORDF.xsl` writes for the GAMS search

## Decisions

- A term stays when the data use it, when version 1.0 online holds it, or when it has a purpose the present checks or assertion files need. Everything else is merged or removed, and the table names the successor.
- The terms of the search data are defined and no longer marked as deprecated, because the data carry them and the search queries read many of them. `rdfs:seeAlso` names the richer term. Many of them had no definition at all.
- `owl:deprecated` marks only the terms of version 1.0 that no data use. They keep their definition and name their successor in `dcterms:isReplacedBy`, or a related term in `rdfs:seeAlso` where the successor would mean something else.
- The decision `inverse` in the table means that subject and object change places. A term without a true successor is `removed`, also where a related term exists.
- `category`, `binding`, `gnd` and `wikidata` are links, as the data use them.
- Genres, kinds of life events and the single collections are no classes. The work index names no genre, and for manuscripts and personal documents the search data give it with `category`. Each collection is an object in GAMS, and `correspondsToPID` names the object at the class of its entries.
- Terms of the assertion part get a longer name where the bare word would be misread beside the estate, for example `about` as `statementAbout` and `certainty` as `statedCertainty`. The meaning is unchanged. The degrees of certainty have a definition now, and evidence and certainty stand only at an assertion.
- German and unusual spellings such as `glossar`, `objecttyp` and `pubDateStmt` stay, because the data in GAMS carry them. Each has a German and an English name, and the glossary concept `szdg:DatumEvidenz` belongs to the glossary and is not touched.

## Against the merge

- The assertion part was separated on 2026-12-27 so that other projects can use it without the estate. Under the SZD address it stays usable, but its address names one project. The proposal Grounds of Uncertainty describes it as a general module.
- The proposal to extend RiC-O (`knowledge/RICO-EXTENSION-PROPOSAL.md`) is written for `nachlass:` as a generic layer. After the merge it has to name the `szdo:` terms or a namespace of its own.
- The findbuch projects are not changed. Their concepts stay linked with `skos:exactMatch` and `skos:closeMatch`.

## Known deviations

The definitions say what `szd-TORDF.xsl` writes, also where the name of a term promises something else. These cases can be corrected in the stylesheet at a later GAMS update, and none of them hinders the search.

- `binding`, `extent` and `language` are mostly links and in a few places text. The text stands for the binding named as a provenance feature of a book, for the extent of a single letter and for languages without a code. OWL DL allows only one of the two. The ontology defines the link, and for languages `languageLabel` exists.
- `hausexemplar` and `numbercollection` carry the remark on a mark, such as "im Stempel", and lose the number where the source has both.
- `dateOfPublication` carries the date of origin for manuscripts and personal documents.
- `provenance` carries the present holder for autographs, and `acquired` the purchase by Zweig for autographs but by the archive for works.
- `category` points to glossary concepts of which the glossary holds only `Biography`, which means the life calendar there.
- `partyInvolved` lists every keyword person of an autograph, beside `relationToPerson`.
- An autograph without a known holder points to the placeholder `context:szd#unknown`.
- Entries of the bibliography after Klawiter are typed as editions, although one entry can describe several.
- `Book` is both a copy of an edition and an object of the estate, because the library catalogue describes it in both ways.

## After a yes

Replace the three modules, map shapes, samples, fixtures, assertion files, the projection query and `scripts/build_klawiter_assertions.py` through the table, adapt `validate.py`, `check_alignment_owlrl.py`, `generate_docs.py` and `generate_graph.py`, regenerate `docs/ontology/`, and correct the documents that name the prefixes. The operator then ingests the file as `o:szd.ontology`. TEI data, the Klawiter delivery and the website stay as they are, because the variant changes no term they use.

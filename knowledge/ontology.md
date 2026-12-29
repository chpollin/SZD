---
title: Estate Ontology of Stefan Zweig Digital (SZDO)
project:
  name: Stefan Zweig Digital
  repository: https://github.com/chpollin/SZD
method:
  name: Promptotyping
  url: https://dhcraft.org/Promptotyping/
status: complete
language: en
created: 2026-03-29
updated: 2026-12-29
---

# Estate Ontology of Stefan Zweig Digital (SZDO)

The ontology defines the terms with which the data of Stefan Zweig Digital describe the estate, in German *Nachlass-Ontologie von Stefan Zweig Digital*. All terms stand under one address, `https://gams.uni-graz.at/o:szd.ontology#` with the prefix `szdo:`, in one file, [szd-ontology.ttl](../ontology/szd-ontology.ttl). Every term has a name and a definition in German and English. The file is the reference for the single term, and https://chpollin.github.io/SZD/ontology/ shows it as a page. This document holds what the file does not say, meaning the reasons for the model, the decisions, the links to the Klawiter bibliography, the deviations of the search data, the checks and the open gaps.

`szd-TORDF.xsl` in the presentation layer writes the search data of GAMS with terms of the same address and binds it to the prefix `szd:`. Both prefixes stand for the same terms.

GAMS serves the ontology as RDF/XML from the datastream `ONTOLOGY` of `o:szd.ontology`. [build_gams_xml.py](../ontology/build_gams_xml.py) writes this file from the Turtle file (`python ontology/build_gams_xml.py <output file>`), adds identifier, title and licence in Dublin Core for GAMS and fails when a triple is lost. The page GAMS builds from it lists only the addresses of the terms, so names and definitions are read on the page above.

## Parts

The parts are the headings of the Turtle file, in its order.

| Part | Content | Basis |
|------|---------|-------|
| The estate and its objects | Estate, collection, bundle, single object, carrier, facsimile, extent, enclosure | Records in Contexts (RiC-O 1.1) |
| Works and editions | Work, expression, edition, copy, secondary literature | IFLA Library Reference Model (LRMer) |
| Persons and institutions | Persons, organisations, holders, the roles they have, authority files | RiC-O, CIDOC CRM 7.1.3 |
| Events, places and provenance | Life events, places, changes of owner, marks in books | CIDOC CRM |
| General statements | Title, description, language, date, identifier | |
| Assertions and what they rest on | Statements with producer, evidence, status and kind of not-knowing | W3C PROV-O |
| Simplified statements of the search data | Terms `szd-TORDF.xsl` writes in shortened form for the search | |
| Terms of version 1.0 that the search data do not use | Published once, kept with a pointer to the present term | |

## Distinctions of the model

- A record is the single object as the catalogue describes it, content and carrier together. Where a carrier is described for itself, for example the facsimile, it is an instantiation (`szdo:Instantiation`). The hand of a scribe belongs to the carrier. RiC-O 1.1 defines `rico:hasCreator` on an instantiation as a contribution to its production, so a secretary is not inferred to be the author of the text.
- A bundle, an ensemble and a collection are record sets, so none of them is inferred to be a single record.
- The types of records are not disjoint, because they mix form (notebook, galley proof) and technique (manuscript, typescript), and one object can fall under several.
- A work (`szdo:WorkIndexEntry`, one entry of the work index) is kept apart from the manuscript that witnesses it and from the edition that prints it. `szdo:Work` is the term of the search data for objects of the works collection and does not mean the work.
- The holder of an object (`szdo:Location`) is an agent and no place, because RiC-O requires that, and the list of holders includes private persons.
- `szdo:partyInvolved` covers those who took part in the making, `szdo:affectedPerson` those the object is about. `sender`, `receiver`, `author` and the other active roles are subproperties of the first.
- `szdo:author` and `szdo:translator` have no superproperty in LRMer. The data use them at records and editions as well, and the LRMer domains would type those as work or expression.
- A mark in a book, such as a stamp, is a physical feature. Who made or owned it is an assertion.
- `szdo:previousOwner` and `szdo:subsequentOwner` stand only where ownership changed. A mere change of custody is a `szdo:ProvenanceEvent` without them.
- The properties are subproperties and not equivalents of their counterparts in RiC-O, because the wider domains and ranges there would otherwise be read back into the estate.
- Library of Congress addresses name the languages (`szdo:language`). A language without a code has `szdo:languageLabel`.

## Assertions

The description of the estate says what the holdings contain. Where a statement needs grounds of its own, such as a dating, an identification, a contradiction between catalogues or a link to an external bibliography, it is a `szdo:Assertion`. It names the object (`szdo:statementAbout`), the property (`szdo:statedProperty`) with the value, the run that produced it, its evidence and its status. A `szdo:Gap` states that a value is not known and why, either because nobody looked (`notChecked`), because somebody looked without result (`noResult`) or because the absence is attested (`absenceStated`). Certainty and evidence stand only at an assertion. `szdo:refersTo` keeps the date of writing and the postmark apart.

Only a person sets the status `status-confirmed` or `status-rejected` or releases an assertion, and never against another person's opposite verdict. A rule program sets a status of its own, `status-confirmedByRule`, and only when a person has validated it (`szdo:validatedBy`), meaning that the person ran it over the real data and checked it against known cases. An LLM agent may propose and review, and its review leaves the status unchanged. The verdict of a review concerns the proposed value, while a correction of its qualification, such as the relation kind, goes into `szdo:suggestedRelationKind`. [assertion-shapes.ttl](../ontology/assertion-shapes.ttl) states these rules in SHACL. The verdict of a person also stands above a rule, so an assertion confirmed by rule that a person rejects is reported (recommended by an agent and taken over with the operator's order to finish the ontology, 2026-12-29). Only `status-confirmed` can be released, while [materialise-confirmed.rq](../ontology/materialise-confirmed.rq) copies both confirmed statuses into the data.

[materialise-confirmed.rq](../ontology/materialise-confirmed.rq) copies confirmed assertions into the data as plain statements, except date ranges, which have no single value. A confirmed assertion leaves the data only when a confirmed later one supersedes it. The concepts for status and not-knowing are linked to their counterparts in the Findbuch core model with `skos:exactMatch` or `skos:closeMatch`.

## Naming

- Identifiers are English and ASCII, classes in UpperCamelCase and properties in lowerCamelCase. `szd-shapes.ttl` checks ASCII and the case of the first letter, not the language. Exceptions in the case are `pubDateStmt`, `creationStmt`, `ForewordWrittenBy` and `AfterwordWrittenBy`, which the search data or version 1.0 carry and `validate.py` exempts. German names of version 1.0 stay as deprecated terms, for example `hatSchreibstoff` and `originalSignatur`.
- Where the search data have a term, that term is used, also where another word would be nearer (`signature` for the shelfmark, `when` for the date, `page` for the page count). `glossar`, `objecttyp` and `Enclosur` stay for the same reason, each with a German and an English name.
- A term of the assertions has a longer name where the bare word would be misread beside the estate, for example `statementAbout` and `statedCertainty`.
- The glossary concepts (`szdg:`, [szd-Glossary.xml](../data/Glossary/szd-Glossary.xml)) keep their identifiers for now, for example `szdg:DatumEvidenz`. They belong to the glossary, and whether they are renamed with it is an [operator question](plan.md#data-questions).

## Addresses of the entries

| Entity | Pattern | Example |
|--------|---------|---------|
| Estate | `gams:{context-pid}` | `gams:context:szd` |
| Collection | `gams:{collection-pid}` | `gams:o:szd.werke` |
| Object with facsimile | `gams:{object-pid}` | `gams:o:szd.270` |
| Catalogue or index entry | `gams:{collection-pid}#{id}` | `gams:o:szd.werke#SZDMSK.6`, `gams:o:szd.personen#SZDPER.1560` |
| Publication after Klawiter | `gams:o:szd.klawiter#{id}` | `gams:o:szd.klawiter#SZDKLA.3.1` |
| Page of the bibliography | `klawiter:wiki-{id}` | `klawiter:wiki-6769` |

`gams:` stands for `https://gams.uni-graz.at/` and `klawiter:` for `https://chpollin.github.io/klawiter-rescue/id/`. Turtle files write an address with `#` in full, because Turtle reads the sign in a prefixed name as the start of a comment. In the search data persons and organisations point to GND with `szdo:gnd` and persons to Wikidata with `szdo:wikidata`. They hold no link to GeoNames.

## Data sources

| TEI file | Object in GAMS | Class in the search data | More precise class |
|----------|----------------|--------------------------|--------------------|
| `Work/SZDMSK.xml` | `o:szd.werke` | `Work` | `Manuscript`, `Typescript`, `Notebook`, `Ensemble`, `GalleyProof` |
| `Correspondence/SZDKOR.xml` | `o:szd.korrespondenzen` | `BundleOfCorrespondence` | |
| `Correspondence/konvolute/*.xml` | `o:szd.korrespondenzen.*` | `Correspondence` | |
| `Autograph/SZDAUT.xml` | `o:szd.autographen` | `Autograph` | |
| `Library/SZDBIB.xml` | `o:szd.bibliothek` | `Book` | |
| `PersonalDocument/SZDLEB.xml` | `o:szd.lebensdokumente` | `PersonalDocument` | |
| `Aufsatzablage/SZDESS.xml` | `o:szd.aufsatzablage` | `Essay` | |
| `Biography/SZDBIO.xml` | `o:szd.lebenskalender` | `BiographicalEvent` | |
| `Index/Person/SZDPER.xml` | `o:szd.personen` | `Agent` | `Person` |
| `Index/Organisation/SZDORG.xml` | `o:szd.organisation` | `Organisation` | |
| `Index/Location/SZDSTA.xml` | `o:szd.standorte` | `Location` | |
| `Index/Werke/SZDWRK.xml` | `o:szd.werkindex` | `WorkIndexEntry` | |
| `Klawiter/SZDKLA.xml` | `o:szd.klawiter` | `Manifestation` | |
| theme pages | `o:szd.thema.*` | `Collection` | |

The more precise classes belong to the model. The search data do not use them, except `Person` for contributors of the Klawiter bibliography ([rdf-mapping](rdf-mapping.md#klawiter-bibliography)).

The terms the search data use are listed in [search-terms.txt](../ontology/search-terms.txt), which `check_search_data.py` writes. How the stylesheet derives them is described in [rdf-mapping](rdf-mapping.md), the collections in [collections](collections.md).

## Deviations of the search data

The definitions say what `szd-TORDF.xsl` writes, also where the name of a term promises something else. These cases can be corrected in the stylesheet at a later GAMS update, and none of them hinders the search.

- `binding`, `extent` and `language` are links, but text stands for the extent of every single letter, for the binding named as a provenance feature of a book and for languages without a code. OWL DL allows only one of the two, and the ontology defines the link.
- `hausexemplar` and `numbercollection` carry the remark on a mark, such as "im Stempel", and lose the number where the source has both.
- `dateOfPublication` carries the date of origin for manuscripts and personal documents.
- `provenance` carries the present holder for autographs, and `acquired` the purchase by Zweig for autographs but by the archive for works.
- `category` points to glossary concepts of which the glossary holds only `Biography`, which means the life calendar there.
- `partyInvolved` lists every keyword person of an autograph, beside `relationToPerson`.
- An autograph without a known holder points to the placeholder `context:szd#unknown`.
- `Book` is both a copy of an edition and an object of the estate, because the library catalogue describes it in both ways. `editor`, `illustrator`, `writerForeword` and `writerAfterword` therefore have a domain that admits both.
- Pages of the bibliography without a publication of their own have no class.
- Works and holders carry `gnd:gndIdentifier` of the GND vocabulary, persons and organisations `szdo:gnd`. The GND ontology defines `gndIdentifier` for a literal, while the search data write a link. Other terms of foreign vocabularies are `gams:isMemberOfCollection` and the coordinates of places.

## Klawiter integration

The bibliography adds the history of publication and reception. In the search data every publication is a `szdo:Manifestation`, writings about Zweig included, and pages without a publication have no class. The model also provides `szdo:ScholarlyEvent` for symposia and `szdo:SecondaryLiterature` for writings about Zweig. A film is a work of its own, linked to the work by Zweig with `szdo:isAdaptationOf`, as LRMer relates an adaptation to its source work. A reading is an expression of the work, because it performs its text (recommended by an agent and taken over with the operator's order to finish the ontology, 2026-12-29). Klawiter's historical studies are editions of works by Zweig (operator decision of 2026-11-29 in klawiter-rescue).

A page of the bibliography can describe several editions and is not the edition itself. A work links to the page with `szdo:hasBibliographicRecord` and to a single publication with `szdo:hasManifestation`.

`scripts/reconcile_klawiter.py` matches pages to the work index by title only (exact, normalised, fuzzy) and writes `scripts/reconciliation_results.json` and `scripts/reconciliation_report.md`. Its normaliser strips parentheses and cuts titles at a colon or dash, which produces false matches. The links are therefore proposals. `scripts/build_klawiter_assertions.py` states them in `ontology/klawiter-assertions.ttl` as one assertion per link, generated by the matcher run of 2026-03-29 (`333484e3`), with the score as sorting value and a review by an LLM agent of 2026-12-11 from `ontology/klawiter-link-review-2026-12-11.csv`. The matcher typed the historical studies as secondary literature, so these links have the relation kind `about`, and the review suggests `manifestation`. A work the matcher searched without a match is a gap of kind `noResult`, a work added to the index later one of kind `notChecked`. The matcher has not been validated and no link is confirmed by a person, so nothing enters the data.

Three conditions apply to a full semantic integration of the bibliography. They were taken over from project notes on 2026-12-23. How the present RDF of `o:szd.klawiter` maps entries and roles is described in [rdf-mapping](rdf-mapping.md#klawiter-bibliography).

- Expression level. SZDO follows LRM with work, expression, manifestation and item, while the Klawiter data link a work directly to a publication. Where the same translated text was reprinted in many editions, an expression between work and publication is needed to keep the translated text apart from the single edition.
- Level of the match. The printed volumes number single editions and contributions, while the wiki dump of 2021 mostly has pages that collect several editions. Equivalences between the sources and the reconciliation with SZDWRK therefore have to start from the single publication (`#entry=<id>&pub=<n>`) and not from the page.
- Roles. Secondary literature and works by others that Zweig edited, introduced or translated need an explicit role in place of a general `schema:author`, in line with the participation roles of SZDO.

### Comparing candidate sets for publication history

To reproduce the [selection comparison](journal.md#2026-12-12-selection-by-bibliographic-relation), join every item in `matches` in [the stored results](../scripts/reconciliation_results.json) to [the review](../ontology/klawiter-link-review-2026-12-11.csv) by `work_id` and the numeric suffix of `klawiter_id` matched to `klawiter_page`. Require unique keys and identical key sets. Restrict the comparison to `1934 <= klawiter_year <= 1942` and compare the sets of keys selected independently by each criterion.

- The original matcher assigned `matcher_relation = manifestation`.
- The LLM agent recorded both `verdict = supports` and `suggested_relation = manifestation`.
- A retrospective rule excludes `klawiter_type` values `film`, `secondary-literature` and `symposium`.

The first selection includes the 1941 film [*Volpone*](https://chpollin.github.io/klawiter-rescue/#entry=3678) linked to `SZDWRK.175`. The other two include the 1938 French translation of [*Magellan*](https://chpollin.github.io/klawiter-rescue/#entry=3036) linked to `SZDWRK.3` in its place. The unit is a work and page pair. A page may list several editions and the year filter uses only the stored year. For a history of printed translations, check each publication against the entry before counting it. Repeat the comparison without the year filter to test whether agreement extends beyond this interval. Assessing accuracy requires independent scholarly judgement on each candidate.

### Interview sketch for the Jornal do Brasil

The [manuscript catalogue](../data/Work/SZDMSK.xml) links `SZDMSK.327` to `SZDWRK.206` and qualifies publication in 1941 as probable. The [matcher](../scripts/reconcile_klawiter.py) compared the normalised work title with the title of `klawiter:wiki-6769`. For `fuzzy_title` it multiplied the `SequenceMatcher` ratio by 0.9 and rounded to three decimal places. The [stored result](../scripts/reconciliation_results.json) calls this ranking score `confidence`. Its value of `0.868` gives no probability that the newspaper printed the surviving text.

In [klawiter-assertions.ttl](../ontology/klawiter-assertions.ttl), `a:klawiter-SZDWRK.206-wiki-6769` proposes `szdo:hasBibliographicRecord`. The agent supported the link after comparing descriptions. To determine which passages appeared in print, compare the manuscript with the newspaper itself.

## Competency questions

`ontology/validate.py` asks the design questions at `sample-instances.ttl` after OWL 2 RL inference, `ontology/check_search_data.py` asks questions of the search at the search data of all holdings. Of the design questions below, numbers 8, 10, 11, 12, 14, 15 and 17 have no query of their own yet, and number 13 is covered only by the query for the editions of a work.

Archive
1. Which collections does the estate comprise?
2. Which manuscript witnesses exist for a work?
3. What is the provenance chain of a library book?
4. Which scribal hands appear on a manuscript?
5. Where is an object held and under which shelfmark?

Work
6. Which published editions exist for a work? (Klawiter)
7. Into which languages was a work translated? (Klawiter)
8. How did a text develop from notebook to print?
9. Which secondary literature exists on a work? (Klawiter)

Biography
10. Which life events are linked to a place?
11. Which correspondence partners did Zweig have in a period?
12. Which works were written in a phase of his life?

Linking
13. Can a Klawiter entry be assigned to an SZD work index entry?
14. Which GND entity connects a Klawiter author with an SZD person?
15. Are there SZD manuscript witnesses for first editions recorded by Klawiter?
16. Can active participants be told apart from persons an object is about?
17. Can the evidence of a date be qualified?

## Versions

| Version | Change |
|---------|--------|
| 0.x | Implicit in `szd-TORDF.xsl` |
| 1.0.0 to 1.2.0 | Formal ontology with German identifiers, from 1.2.0 with a generic part `nachlass:` |
| 2.0.0 | English identifiers. [migration-v2.csv](../ontology/migration-v2.csv) maps the German ones |
| 2.1.0 | OWL 2 DL repaired, LRMer addresses, SHACL shapes and validation |
| 2.2.0 | Alignment to RiC-O 1.1, LRMer and CIDOC CRM 7.1.3, holders as agents, bundles as record sets, assertions as a module `grounds:` |
| 3.0.0 | One ontology under one address. The three modules are merged, unused terms removed, the terms of the search data defined |

GAMS serves version 1.0 as `o:szd.ontology` until the operator ingests the present file.

The operator decided on 2026-12-29 that one ontology under one address replaces the three files. An LLM agent worked out the rules below. On the same day the operator had the ontology finished for the ingest, without a remark on a single definition. The definitions were read once more by an independent agent, whose corrections are in the file. They stay the work of agents until the operator, who ingests the file, judges them.

- One address, because only that of GAMS resolves. `https://w3id.org/nachlass#` and `https://w3id.org/grounds#` were never registered, almost every term of `nachlass:` had a counterpart in `szdo:`, and the search data used neither.
- A term stays when the data use it, when version 1.0 online holds it, or when a check or an assertion file needs it. Everything else is merged or removed. [migration-v3.csv](../ontology/migration-v3.csv) gives decision and reason for every term.
- `owl:deprecated` marks only terms of version 1.0 that no data use. They keep their definition and name their successor in `dcterms:isReplacedBy`, or a related term in `rdfs:seeAlso` where the successor would mean something else. `origin` has neither, because `provenance` is only loosely related.
- Genres, kinds of life events and the single collections are no classes. The work index names no genre, for manuscripts and personal documents the search data give it with `category`, and each collection is an object in GAMS.
- `category`, `binding`, `gnd` and `wikidata` are links, as the data use them.

The merge has a price. The assertion part was separated on 2026-12-27 so that other projects can use it without the estate. It stays usable, but its address names one project. The [RiC-O extension proposal](RICO-EXTENSION-PROPOSAL.md) was written for the generic part and needs either the `szdo:` terms or an address of its own.

## Known gaps

| Gap | Possible approach |
|-----|-------------------|
| The scope of an uncertainty note is not modelled. In AK.31 the note stands beside the sender and not in it ([experiment of 2026-12-12](journal.md#2026-12-12-source-recovery-experiment)) | an archival decision on what such a note covers |
| Address structure is not modelled | `schema:PostalAddress` |
| Works contained in a collected work are only provided for in the ontology | instance data from the work index |
| Klawiter links are unconfirmed proposals of a title matcher | candidate review in the klawiter-rescue reconciliation, confirmation by a person |
| The glossary uses the non-standard `skos:Schema`, which `szd-static.xsl` requires, and has a dangling `skos:hasTopConcept` `#Standorte` | coordinated update of the stylesheet |

## Validation

`python ontology/validate.py` runs eight stages.

| Stage | Checks |
|-------|--------|
| 1. Syntax | valid Turtle for ontology, shapes and samples |
| 2. Names and mapping | every term has one name and one definition in German and one in English, every term used is defined, every successor in `migration-v3.csv` exists |
| 3. SHACL | domains, ranges, naming, conditions on instances with `szd-shapes.ttl`, without inference, because RDFS would type a wrong object as the expected class. Each instance shape meets at least one node, and each wrong case of `instance-negative-fixtures.ttl` is rejected |
| 4. OWL 2 | DL profile, no identifier that a mapping table replaced, and an OWL 2 RL closure over the samples with a planted contradiction as self-test |
| 5. Categories | category boundaries, for example that an extent is no record |
| 6. Competency questions | questions of the section above as SPARQL |
| 7. Assertions | the assertion files conform to `assertion-shapes.ttl`, each wrong case of `assertion-fixtures.ttl` raises the violation it names, the projection yields exactly the expected statements, and nothing unconfirmed enters the data |
| 8. Glossary | non-blocking warnings |

`python ontology/check_alignment_owlrl.py` closes the ontology under OWL 2 RL together with the full vocabularies of RiC-O 1.1, LRMer and CIDOC CRM 7.1.3. `--fetch` downloads them into a cache outside version control and verifies pinned checksums.

`python ontology/check_search_data.py data --rdf <dir>` reads the search data that `local-test-build/build-rdf.mjs` builds. It fails when the data use a term the ontology lacks or uses as another kind, when a statement contradicts a domain, a range or a disjointness, or when a question of the search has no answer. With `reason` it closes the ontology with one real entry per class and file. Both read the vocabularies from the cache of the alignment check.

OWL 2 RL is incomplete for OWL 2 DL, so a clean closure is evidence of consistency and not a proof, and classes without instances are not tested by it.

A missing shelfmark is a warning, because books in private ownership have inventory numbers but no shelfmark.

## Documentation site

`ontology/generate_docs.py` builds the page of all terms, the JSON-LD file and the data of the graph `visualize.html`. Section names, colours and introductions stand in `ontology/graph-config.json`. The workflow `.github/workflows/deploy-ontology-docs.yml` runs `validate.py` and rebuilds the site when one of the files it lists changes. The sample instances, the fixtures and the migration tables are not among them, and the alignment and search data checks run only locally ([testing](testing.md)).

## References

- [Nachlass Ontology, RiC-O extension proposal](RICO-EXTENSION-PROPOSAL.md)
- Records in Contexts (RiC-O) 1.1, https://www.ica.org/standards/RiC/ontology
- IFLA LRM, https://repository.ifla.org/handle/20.500.14598/40, and its element set LRMer, http://iflastandards.info/ns/lrm/lrmer
- CIDOC CRM, https://www.cidoc-crm.org/
- PROV-O, https://www.w3.org/TR/prov-o/
- SKOS, https://www.w3.org/TR/skos-reference/
- TEI P5, https://tei-c.org/guidelines/
- Regeln zur Erschließung von Nachlässen und Autographen (RNA), in use from 1997 to 2018, and the successor RNAB, https://koop-litera.onb.ac.at/rnab

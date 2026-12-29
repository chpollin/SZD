---
title: RDF mapping
project:
  name: Stefan Zweig Digital
  repository: https://github.com/chpollin/SZD  # the served files it describes are in https://zimlab.uni-graz.at/gams/projects/szd/gams-www
method:
  name: Promptotyping
  url: https://dhcraft.org/Promptotyping/
status: complete
language: en
created: 2026-06-15
updated: 2026-12-29
authors: [Christopher Pollin]
generated-with: Claude Code (Claude Opus 5.5)
related: [data, search-architecture, testing, deployment-architecture]
---

# RDF mapping

How `szd-TORDF.xsl` in gams-www turns the TEI of an SZD object into the `szd:` RDF that GAMS loads into Blazegraph at ingest and on which the content search runs. A fix here changes the search and takes effect only with a renewed ingest of the affected objects, so every change is checked as [testing](testing.md#rule) requires.

## Structure of the stylesheet

The stylesheet branches at the top on the PID of the TEI header (`//t:fileDesc/t:publicationStmt/t:idno[@type='PID']`) in one central `<xsl:choose>` and calls one named template per PID, each modelling one entity type. A PID without a branch falls into the `otherwise` branch, which writes an error text. The letter edition `o:szd.SZDBRI.1` has no branch since `07ba5d4`, and `o:szd.nli` has none either.

## Namespaces

| Prefix | Namespace | Use |
|---|---|---|
| `szd:` | `…/o:szd.ontology#` | project ontology, classes and most properties |
| `gams:` | `…/o:gams-ontology#` | `gams:isMemberOfCollection`, `gams:textualContent` |
| `dcterms:` | Dublin Core terms | `dcterms:replaces` |
| `foaf:` | FOAF | `foaf:page` (Wikipedia page of a person) |
| `rdfs:` | RDFS | `rdfs:seeAlso` |
| `gnd:` | GND | `gnd:gndIdentifier` |
| `wgs84_pos:` | WGS84 | `wgs84_pos:lat` and `wgs84_pos:long` (repository coordinates) |

The glossary is written with full URIs. SKOS lives in the separate glossary object.

## Classes

Every main resource has the URI `https://gams.uni-graz.at/` + PID + `#` + `@xml:id`, for instance `https://gams.uni-graz.at/o:szd.werke#SZDMSK.42`.

| Class | PID | Iteration root |
|---|---|---|
| `szd:Book` | `o:szd.bibliothek` | `listBibl/biblFull` |
| `szd:Autograph` | `o:szd.autographen` | `listBibl/biblFull` |
| `szd:Work` | `o:szd.werke` | `listBibl/biblFull` |
| `szd:PersonalDocument` | `o:szd.lebensdokumente` | `listBibl/biblFull` |
| `szd:Essay` | `o:szd.aufsatzablage` | `listBibl/biblFull` |
| `szd:BundleOfCorrespondence` | `o:szd.korrespondenzen` (Konvolut entries) | `listBibl/biblFull` |
| `szd:Correspondence` with `szd:PhysicalDescription` | `o:szd.korrespondenzen.*` (pieces) | `listBibl/biblFull` |
| `szd:BiographicalEvent` | `o:szd.lebenskalender` | `listEvent/event` |
| `szd:Agent` (person) | `o:szd.personen` | `listPerson/person` |
| `szd:Location` | `o:szd.standorte` | `listOrg/org` |
| `szd:Organisation` | `o:szd.organisation` | `listOrg/org` |
| `szd:Collection` | `o:szd.thema.<n>` | theme object |
| `szd:WorkIndexEntry` | `o:szd.werkindex` | `listBibl/bibl` |
| `szd:Manifestation` | `o:szd.klawiter` | `text/body/listBibl/biblStruct` |

Value objects with their own URI (base URI plus a suffix) are `szd:Extent` (`EX`), `szd:PublicationStmt` (`PU`), `szd:ProvenanceCharacteristic` (`PC`), `szd:OriginalShelfmark` (`PCOS`), the enclosures (`EN`, `EN2`, `EN3` and so on, written as `szd:Enclosur`), `szd:pubDateStmt` (`pubDate`), `szd:creationStmt` (`creation`) and `szd:PhysicalDescription` of a letter (`.physical`). `szd:Binding` is shared by all books with the same binding and is named after its English text.

## Mapping from TEI

- `titleStmt/title` to `szd:title` (de, en, or without language as in the TEI), `title[@type='original'|'Einheitssachtitel']` to `szd:originaltitle`, the uniform title (`Einheitssachtitel`) with its language. The uniform title and the collective title (`Gesamttitel`) are not written as `szd:title`, because all diaries share one uniform title and could not be told apart in the hit list. Only when the title of the entry has no language and repeats the uniform title do the German and English uniform titles stand as `szd:title`
- a title without language matches neither page language in the queries (`?a`), so the hit shows the title and takes its extent from the first row the query returns, which may be in the other language
- `titleStmt/author|editor[@role]` to role-specific person properties (`szd:author`, `szd:editor`, `szd:composer`, `szd:illustrator`, `szd:translator`, `szd:writerForeword`, `szd:writerAfterword`, `szd:partyInvolved`). The contributor (`editor[@role='contributor']`) carries its reference on the `editor` in works and personal documents, on the `persName` in essays and on the `orgName` for a corporate body
- `sourceDesc/msDesc/msIdentifier/idno` to `szd:signature`, `…/repository` to `szd:location`. An autograph takes `szd:location` from `history/provenance/*/orgName/@ref` instead, or `context:szd#unknown` without one
- `physDesc/objectDesc/supportDesc/extent` to an `szd:Extent` resource with one display text per language. The text of a work or personal document joins description, format, foliation and binding and leaves out a missing part, the text of a bundle names the number of pieces and the enclosures
- `physDesc/accMat/list/item[@ana='szdg:Enclosures']` to one `szd:Enclosur` per enclosure, linked by `szd:enclosures`. An enclosure that is an entry of its own is named by `ref/@target` and becomes `szd:hasContentRelation` or `szd:hasPhysicalRelation` to that entry
- `physDesc/…/material[@ana='szdg:WritingMaterial'|'WritingInstrument']` to `szd:writingMaterial` and `szd:writingInstrument`
- `physDesc/handDesc/ab` to `szd:secretarialHand`, a literal in the language of the source, because the TEI names no person index entry for the hand
- `physDesc/additions`, `altIdentifier` and stamps to `szd:ProvenanceCharacteristic` and `szd:OriginalShelfmark`, with property names built from `substring-after(@target,':')`
- `history/origin/origDate/@when` to `szd:dateOfPublication`, `history/provenance` to `szd:provenance`, `history/acquisition` to `szd:acquired`
- `profileDesc/textClass/keywords/term[@type='person'|'work'|'classification']` to `szd:relationToPerson`, `szd:relationToWork` and `szd:category`, for the autographs relative to each entry. The pieces of a Konvolut carry the person reference on the `term`, its `persName` or the `name` in it. `szd:relationToWork` arises only from a `#SZDWRK.n`, because the essays also name works of other authors by GND, which the work index does not hold
- `term[@type='person_affected']/@ref` to `szd:affectedPerson` (autographs and personal documents, read by the person search)
- `correspDesc/correspAction[@type='sent'|'received']` to `szd:sender` and `szd:receiver`, for the pieces with `szd:sentLocation` and `szd:sentDate`, the latter from `date/@when`, the German one first, because in some letters the English one fills an unknown day or month with 01. A piece without `@when` has no `szd:sentDate`
- pieces of a Konvolut, `altIdentifier/idno[@type='PID']` to `szd:pid` (the facsimile object as literal) and the PID of the TEI header to `szd:isPartOfKonvolut`
- persons (`listPerson/person`), every GND in `persName/@ref` to `szd:gnd`, `idno[@type='wikidata']` to `szd:wikidata`, `birth/death/@when` to `szd:birth` and `szd:death`, `@corresp` to `foaf:page`
- events (`listEvent/event`), `head/span/date/@from|@when` to `szd:when`, `ab[@xml:lang]` to `szd:content`, `ab/name/@ref` to a `szd:relationTo` resource chosen by the identifier prefix (SZDPER, SZDMSK, SZDLEB, SZDBIB, SZDAUT)
- repositories (`listOrg/org`), every `orgName` to `szd:name` in the language of the source, `settlement` to `szd:settlement`, `orgName/@ref` to `gnd:gndIdentifier`, `location/geo` to `wgs84_pos:lat` and `wgs84_pos:long`
- language to `szd:language` with the Library of Congress vocabulary `http://id.loc.gov/vocabulary/iso639-2/…`

An empty element of the TEI yields no triple. Two texts of the autographs are the exception, `szd:content` and the extent text, which are written in both languages even when the TEI has only the German one. The queries mark a row as belonging to the page language only if title, extent and content have that language.

## Reference resolution

`GetPersonlist`, `GetStandortelist` and `GetOrglist` load the index objects with `document()` and normalise every person, repository or organisation reference, GND or SZD identifier, to a stable internal URI (`#SZDPER.n`, `#SZDSTA.n`, `#SZDORG.n`). `GetStandortelist` also matches a repository by its name. Every token of a multi-valued person or organisation `@ref`, separated by blanks, semicolons or commas, gets its own triple, and a GND is compared without scheme and trailing slash, so `http` and `https` forms resolve alike. Persons and organisations are looked up through the keys `PersonByGND` and `OrgByGND` on the bare GND identifier, which must match in full. Two persons that share a GND both get a triple. A GND without an index match produces nothing.

`GetOrglist` is called for `correspAction[@type='sent'|'received']/orgName` as `szd:sender` and `szd:receiver` (Konvolute and pieces), for `titleStmt/author|editor[not(@role)]/orgName` as `szd:author` and `szd:editor` (library, autographs) and for `titleStmt/editor[@role='contributor']/orgName` as `szd:partyInvolved` (works, personal documents). Holding places stay `szd:location` on `o:szd.standorte`. An actor role never points to `o:szd.standorte`, and `szd:location` never to `o:szd.organisation`. `term[@type='organization']` in the correspondence is not mapped.

Further helpers are `createLiterals` (one literal per element in its language, none for an empty one), `fn:entry-uri` (`#SZDMSK.12` to the URI of the entry), `FulltextSearchData` (fills `gams:textualContent`), `PlainTextData` (the same without additions, for persons and letters), `printEnDe` and `fn:localized` (the text in one language) and the category mapping, which maps German GND subject groups ("Romane", "Tagebücher" and others) to glossary URIs (`#Novel`, `#Diary` and others).

### Index hosts

The resource URIs always use `https://gams.uni-graz.at/`. The index objects are read from a host that depends on where the stylesheet runs. Persons and repositories come from `$INDEX_HOST`, the host of `static-base-uri()` when that is an http URL and production otherwise. The organisation index comes from the first of `$INDEX_HOST`, production and staging that serves `o:szd.organisation`, tested with `doc-available()`. The language catalogue always comes from production.

The fallback rests on an inference from the staging ingest of `o:szd.bibliothek` on 2026-09-24. With a clean `TORDF` reference, its RDF resolved every person by GND but none of the corporate editors, although `o:szd.organisation` existed on staging and production answered 404 for it. The ingest therefore runs the stylesheet without an http base URI, `$INDEX_HOST` is production, and `document()` on the missing object yielded nothing without failing the ingest. Two consequences follow. A staging ingest resolves persons and repositories against the production indexes, which can differ from the staging copies. A production ingest while `o:szd.organisation` was missing in production resolved corporate bodies against the staging index, with URIs that still point to production. Production has had the object since 2026-10-09, so the fallback to staging is no longer needed and can go with the next change of the file.

## Organisations

The organisation index `o:szd.organisation` (in the data repository `data/Index/Organisation/SZDORG.xml`, built by the scripts in `scripts/organisationen_index/`) is recognised by its PID, because `o:szd.standorte` is a `listOrg` as well. Every `org` becomes one `szd:Organisation` with the URI `https://gams.uni-graz.at/o:szd.organisation#SZDORG.n`.

| Property | Source | Remark |
|---|---|---|
| `szd:name` | `orgName[not(@type='variant')]` | de and en through `printEnDe` when `@xml:lang` is set, otherwise one literal without language. Variants reach only the full text |
| `szd:gnd` | `orgName/@ref` | object property on the GND URI as for `szd:Agent` |
| `rdfs:seeAlso` | `@corresp` | website of the institution |
| `szd:settlement`, `szd:country` | `settlement`, `country` | |
| `rdfs:seeAlso` | `idno[@type='SZDSTA']` | link to the repository entry of the same body, `…/o:szd.standorte#SZDSTA.n` |
| `dcterms:replaces` | `idno[@type='SZDPER'][@subtype='superseded']` | `…/o:szd.personen#SZDPER.n`, the person entry the migration removed |
| `gams:textualContent` | `FulltextSearchData` | all text nodes including variants and identifiers |
| `gams:isMemberOfCollection` | fixed | `https://gams.uni-graz.at/o:szd.organisation` |

## Theme pages

The template `Collection` maps every object `o:szd.thema.<n>` to one `szd:Collection` whose URI is the object URI without fragment, `https://gams.uni-graz.at/o:szd.thema.<n>`.

| Property | Source | Remark |
|---|---|---|
| `szd:title` | first `teiHeader//titleStmt/title` | one literal without language tag |
| `szd:connectedWithDocument` | `div/head/title/@ref`, split at blanks | taken over unchanged, which produces relative URIs such as `#SZDLEB.2` |
| `szd:connectedWithPerson` | every `text//name/@ref` with an `SZDPER` reference, with or without `@type="person"` | `https://gams.uni-graz.at/o:szd.personen#SZDPER.n`, once per person |
| `gams:textualContent` | title and all text nodes of `text` | basis of the full-text search |
| `gams:isMemberOfCollection` | fixed | `https://gams.uni-graz.at/context:szd` |

`szd:connectedWithPerson` is the bridge to the person search, which queries `?re ?hasrole <…/o:szd.personen#SZDPER.n>`. A new theme page also needs its `FROM` line in the queries, see [search-architecture](search-architecture.md#query-objects).

## Klawiter bibliography

The template `Klawiter` maps every `biblStruct` of `o:szd.klawiter` to one `szd:Manifestation` with the URI `https://gams.uni-graz.at/o:szd.klawiter#SZDKLA.<page>.<n>`. The bibliography describes publications, not items SZD holds, so the class follows the ontology, which names Manifestation as the bridge to the Klawiter entries, and the holding vocabulary (`szd:location`, `szd:signature`, provenance, `szd:PublicationStmt`) stays out. The TEI profile is described in the repository of the bibliography (https://github.com/chpollin/klawiter-rescue, `knowledge/tei-profile.md`).

| Property | Source | Remark |
|---|---|---|
| `szd:title` | `analytic/title` of a contribution, otherwise `monogr/title` | one literal without language tag, because the titles are transliterated; an empty title gives no triple. The container title of a contribution reaches only the full text |
| `szd:translator`, `szd:editor`, `szd:illustrator`, `szd:partyInvolved` | `persName` and `orgName` in `respStmt` of `analytic` and `monogr`, by `@role` (`translator`, `editor`, `illustrator`), every other role except `author` to `szd:partyInvolved` | a typed blank node (`szd:Person` for `persName`, `szd:Organisation` for `orgName`) with `szd:name`, the name as the source gives it |
| `szd:author` | the role `author` in `respStmt`, and `author/@ref` of `analytic` and `monogr`, resolved in `standOff/listPerson` | an entry on an author's page names its author only by this reference. A typed blank node with `szd:name`. A language after a slash in the page heading ("Lafer, Celso / Spanish") is left out, a second form of the name stays, and "Editor" makes the person `szd:editor` |
| `szd:dateOfPublication` | `imprint/date/@when` | `xsd:gYear` when castable, a date without `@when` gives no triple |
| `szd:pubPlace`, `szd:publisher` | `imprint/pubPlace`, `imprint/publisher` | literals |
| `szd:language` | `textLang/@mainLang` of `analytic` and `monogr` | `cmn` maps to ISO 639-2 `chi`; ISO 639-1 maps to ISO 639-2 and ISO 639-2 matches directly through the language catalogue of `context:szd`; a code without an ISO 639-2 form (`sh`) keeps the language name of `textLang` as a literal |
| `gams:textualContent` | `FulltextSearchData` | all text of the `biblStruct`, its identifier and the names from `listPerson` it refers to |
| `gams:isMemberOfCollection` | fixed | `https://gams.uni-graz.at/o:szd.klawiter` |

An entry from which no publication was read, such as a symposium, an adaptation or a note, becomes an `rdf:Description` with the URI `https://gams.uni-graz.at/o:szd.klawiter#src-wiki-<page>`. It has `szd:title`, `gams:textualContent` with title, Klawiter's text, categories and identifier, and `gams:isMemberOfCollection`. It gets no class, because nothing in the data says what it describes. Empty category pages are left out. The template exists since gams-www `1c99105`, and production holds these entries only after the next GAMS update and the ingest that follows it ([plan](plan.md#production-ingest)).

No triple asserts an identity. The TEI carries authority links on places, publishers and contributors. LLM agents proposed them. A rule has confirmed a part of the links to Wikidata, and one link is confirmed by a person, the person `SZDPER.1153` the operator assigned on page 212 (in the file in production since 2026-12-29, [plan](plan.md#production-ingest)). The stylesheet reads none of these links, so places and publishers stay literals instead of the object properties `szd:hasPublicationPlace` and `szd:hasPublisher` of the ontology, and a contributor is a typed blank node (`szd:Person` or `szd:Organisation` since 2026-12-28) instead of an authority URI, which also avoids a new identifier scheme. Since `szd-ontology.ttl` v2.1.0, `szdo:name` is an active canonical `owl:DatatypeProperty` and `szd-shapes.ttl` Shape 7 accepts `szdo:surname` or `szdo:name` on `szdo:Person`, resolving the Shape 7 tension for `041254c`; as a GAMS v0.x search projection, `041254c` still diverges from strict v2.1.0 OWL 2 DL and Shape 15 on uncoded `szd:language` literals (`sh`, instead of `szdo:languageLabel`), `xsd:gYear` on `szd:dateOfPublication` (outside the W3C OWL 2 Datatype Map), and deprecated literal `szd:pubPlace`/`szd:publisher`. The authors of the author pages, which the publications name only by reference to `standOff/listPerson`, are resolved to `szd:author` or `szd:editor` and stand in the full text since 2026-12-28. The person search still finds no Klawiter entry, because the contributors carry no `#SZDPER` URI. Producer (`@resp`), passage (`@source`) and statement state (`@ana`) of every value stay in the TEI, because the RDF has no property for them and `szd:certainty` stands for TEI `@cert`, which the bibliography does not use. Every value reaches the RDF whatever its state, as the page shows it, after the operator decision of 2026-10-30 that the page in SZD shows no provenance. The object is in production since 2026-12-19. Its identifiers `SZDKLA.<page>.<n>` are frozen in the register of klawiter-rescue, and a publication found later takes the next number of its page.

## Search basis

At ingest, the `szd:` RDF of every object is loaded into Blazegraph as a named graph whose URI is the PID.

- Full text uses `gams:textualContent` as its index. The transformation enriches it at ingest with the SZD identifier and the written-out language names. It also adds the name variants of every author, read from `note[@type='variants']` of the person index by `#SZDPER.n` or GND.
- The person search works because every person reference, including every token of a multi-valued `@ref`, is normalised to a `#SZDPER.n` URI, and organisation references to `#SZDORG.n`.
- The repository search matches `szd:location` with a `#SZDSTA.n` URI.
- The category search matches glossary URIs, the work search `szd:relationToWork`.

The queries themselves are described in [search-architecture](search-architecture.md).

## Character of the model

The SZD ontology is a standalone, application-specific ontology. It is anchored externally through GND, Wikidata, WGS84 coordinates, the Library of Congress language codes and the SKOS glossary `szdg:`. Persons, repositories, organisations and works are separate index objects, and their relations hold only in Blazegraph through the shared SZD identifiers.

## Open findings

A fix of these findings changes the RDF and therefore the search. It needs its own comparison and a renewed ingest of the affected objects. The RDF model questions among them wait for one operator pass, see [plan](plan.md#operator-questions).

- The element of the enclosure is named `szd:Enclosur`.
- The genre "Erzählung" is mapped to `#Movie`, "Vorträge" to `#Narration`. No current entry has one of these subject groups.
- Correspondence pieces receive the fixed repository `SZDSTA.1`.
- `szd:connectedWithDocument` produces relative URIs such as `#SZDLEB.2` for the theme page `o:szd.thema.1`.
- `szd:birth` and `szd:death` are literals without a datatype.
- An autograph names the persons of its keywords twice, as `szd:relationToPerson` and as `szd:partyInvolved`.
- A piece of a Konvolut with two titles in the same language stops the transformation of its file.

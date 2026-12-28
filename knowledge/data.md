---
title: Data
project:
  name: Stefan Zweig Digital
  repository: https://github.com/chpollin/SZD  # the served files it describes are in https://zimlab.uni-graz.at/gams/projects/szd/gams-www
method:
  name: Promptotyping
  url: https://dhcraft.org/Promptotyping/
status: complete
language: en
created: 2026-06-15
updated: 2026-12-28
authors: [Christopher Pollin]
generated-with: Claude Code (Claude Opus 5.5)
related: [project, rdf-mapping, architecture, search-architecture]
---

# Data

The GAMS objects of Stefan Zweig Digital, their TEI sources and the datastreams that the ingest derives from them. The mapping from TEI to the `szd:` RDF of the search is described in [rdf-mapping](rdf-mapping.md), files, PIDs and encoding of each collection in [collections](collections.md) and data gaps and checkup results in [data-quality](data-quality.md). Stylesheets, scripts, styles and assets named in code formatting without a link lie in gams-www (https://zimlab.uni-graz.at/gams/projects/szd/gams-www).

## Sources

The curated TEI sources are maintained in this data repository [chpollin/SZD](https://github.com/chpollin/SZD) under `data/` and ingested into GAMS with Cirilo. gams-www holds no TEI source. The harness in [local-test-build/](../local-test-build/README.md) reads the data of this repository (or of `SZD_DATA_ROOT`) and renders a gams-www checkout found at `../ZIMLAB/szd` or in `SZD_WWW`, see [testing](testing.md#fixtures). Corrections of the data belong in the data repository.

## Objects

Primary data are TEI `listBibl` files, one object per holding. Their files and encoding are in [collections](collections.md#collection-overview).

| Object | Content |
|---|---|
| `o:szd.werke` | works (manuscripts and typescripts) |
| `o:szd.lebensdokumente` | personal documents, structured like the works |
| `o:szd.autographen` | autographs |
| `o:szd.aufsatzablage` | Aufsatzablage, Zweig's essay files |
| `o:szd.bibliothek` | Zweig's library |
| `o:szd.nli` | holdings of the National Library of Israel, rendered like the works, without a source file in this repository, last seen on staging and not in production |
| `o:szd.korrespondenzen` | correspondence index |
| `o:szd.korrespondenzen.<person>` | one Personen-Konvolut per correspondence partner |
| `o:szd.<number>` | METS object of one digital facsimile |

Secondary data are the indexes and the curated context.

| Object | Content |
|---|---|
| `o:szd.personen` | person index, `listPerson` |
| `o:szd.standorte` | repository index, `listOrg` |
| `o:szd.organisation` | organisation index, `listOrg` |
| `o:szd.werkindex` | work index, `listBibl` with `bibl` entries |
| `o:szd.lebenskalender` | Lebenskalender, `listEvent` |
| `o:szd.klawiter` | Klawiter bibliography of publications by and about Zweig, `listBibl` with `biblStruct` entries |
| `o:szd.glossar` | glossary as SKOS, the controlled vocabulary `szdg:` |
| `o:szd.thema.<n>` | theme pages, TEI |
| `o:szd.ontology` | the `szd:` ontology |
| `o:szd.SZDBRI.1` | prototype of the full-text letter edition |
| `context:szd` | start page, About, Imprint, search help and the news entries as datastreams |
| `context:szd.facsimiles.*` | the facsimile galleries |
| `query:szd.*` | the five search objects, see [search-architecture](search-architecture.md) |

The `xml:id` prefixes of the entries are listed in [data-model](data-model.md#identifiers), the parts of a correspondence shelfmark in [correspondence-gallery-architecture](correspondence-gallery-architecture.md#three-konvolut-levels).

## Derived datastreams

GAMS derives the RDF of an object from its TEI with `szd-TORDF.xsl` of gams-www, the search basis in Blazegraph described in [rdf-mapping](rdf-mapping.md). The METS of the facsimile viewer comes from a stylesheet inside Cirilo. [gams/README.md](../gams/README.md) describes it together with the project's own mapping to Dublin Core and its spreadsheet export, which no datastream uses. The object metadata (Dublin Core, content model, memberships) come from the Fedora ingest itself and lie in the Mulgara resource index, independently of these stylesheets, see [architecture](architecture.md#gams-concepts).

A catalogue entry reaches its facsimile through `szd:facsimile` in the RDF or through `altIdentifier/idno[@type='PID']` in the TEI.

## Timeline lane files

`data/lebenskalender/` in gams-www holds the derived data of the multi-holding timeline, four lane files (`biography.json`, `correspondence.json`, `personal-documents.json`, `autographs.json`) and `index.json` with the generator state. The generator [scripts/lebenskalender_lanes/build_lanes.py](../scripts/lebenskalender_lanes/README.md) of this repository derives them from the TEI, and [lebenskalender-lanes](lebenskalender-lanes.md) describes sources, schema, dating and the merging of duplicates. An update copies the matching generator state as a whole, so the timeline shows later TEI changes only after the files have been generated and copied again.

The timeline view is switched off since 2026-10-09, see [specification](specification.md#lebenskalender), and no page loads these files while the switch is off.

## Known data issues

- The person index, the library, the works, the Lebenskalender, the glossary and theme page 5 write part of their names in decomposed Unicode (NFD) beside precomposed forms. The index sort compensates through `fn:filing-key`, other string comparisons do not. Normalising the sources to NFC is a decision for the data repository.
- An import had set the `@when` of some Konvolut letters in the twenty-first century, corrected since 2026-12-24, see [data-quality](data-quality.md#century-error-in-two-digit-years).
- The data gaps and checkup results recorded on the data side are in [data-quality](data-quality.md), the open corrections in the [plan](plan.md#data-side).
- The `dc:title` values of the Konvolut objects follow several patterns, see [correspondence-gallery-architecture](correspondence-gallery-architecture.md#metadata-quirks).
- The vertical view of the Lebenskalender groups by the machine-readable date of the leading head line, so an event whose German head line has no `<date>` element is missing there, while the lane derivation includes it. The last such entry, `SZDBIO.5`, received its element on 2026-12-24.

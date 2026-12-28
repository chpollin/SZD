---
title: Plan
project:
  name: Stefan Zweig Digital
  repository: https://github.com/chpollin/SZD
method:
  name: Promptotyping
  url: https://dhcraft.org/Promptotyping/
status: active
language: en
created: 2026-09-24
updated: 2026-12-28
authors: [Christopher Pollin]
generated-with: Claude Code (Claude Opus 5.5)
related: [specification, journal, governance, deployment-architecture]
---

# Plan

The accepted open technical work on the data repository and on the presentation layer in gams-www, and the questions that need a decision by the operator or the archive. A finished item leaves this list, and its outcome goes into the [journal](journal.md). Standing decisions live in the [specification](specification.md). The work is grouped into a data side, a presentation side and the operator questions of both. The presentation side also lists the Cirilo reference readings of staging.

## Data side

### Staging ingest

The ingest runs from a package that `scripts/staging_package/build_staging_package.py --out <folder>` writes outside the repository from the current `HEAD`, in the order indexes, holdings, Konvolute, because `szd-TORDF.xsl` resolves persons, repositories and corporate bodies against the index objects at ingest time. The operator ingests each folder with Cirilo ([deployment-architecture](deployment-architecture.md#ingesting-tei-with-cirilo)).

The package of the data state of 2026-09-24 went in completely that afternoon, and Cirilo created the Konvolute missing on staging. Indexes and Konvolute on staging match the repository. Still open:

- Set the references the package README lists per object, read live from staging. Most existing Konvolute and several holdings carry a `TORDF` reference that ends in an illegal character, so their RDF is not regenerated, and the Konvolute created by the ingest carry the generic `tei.xsl` as `STYLESHEET` instead of `szd-Konvolut.xsl`. The presentation side records the same staging reading in [Staging, reading of 2026-09-24](#staging-reading-of-2026-09-24).
- Then ingest the folders `2-bestaende` and `3-konvolute` again. The holdings went in before the organisation fallback of `szd-TORDF.xsl` was on the mirror, so the RDF of library, correspondence and personal documents still lacks the corporate bodies resolved by GND. Their `RDF` datastreams show afterwards whether the ingest reaches the staging organisation index.

On staging after the ingest:

- Delete `o:szd.375`, `o:szd.263`, the two sister Konvolute, `o:szd.publikation` and `o:szd.korrespondenzen.ferencak-mirko-m.`, and carry signature and date into `o:szd.2939` (decisions of 2026-09-22 and 2026-09-23).
- Re-ingest the prepared book sources of `scripts/iiif_structure_labels/prepared/` into `o:szd.174`, `o:szd.67`, `o:szd.939`, `o:szd.2935`, `o:szd.2409` and `o:szd.2291`, then check that each manifest is valid JSON.
- The fix of the autograph RDF in `szd-TORDF.xsl` is on the mirror. `o:szd.autographen` still points its `TORDF` to the dead path `trunk/www` and gets its corrected RDF with the renewed ingest of `2-bestaende` once the reference is set.
- Re-ingest `o:szd.korrespondenzen`, `o:szd.thema.1` and `o:szd.thema.2`, whose dead object references were repointed on 2026-10-13 ([scripts/referenzen_2026_10_13/](../scripts/referenzen_2026_10_13/README.md)), first on staging, then on production.
- Re-ingest `o:szd.thema.1`, `o:szd.thema.4`, `o:szd.thema.6`, `o:szd.thema.7`, `o:szd.lebensdokumente`, `o:szd.werke` and the Konvolute `freud-sigmund`, `kaemmerer-maria`, `mees-friedrich-siegbert` and `unidentified`, corrected on 2026-10-13 ([scripts/audit_2026_10_13_teil2/](../scripts/audit_2026_10_13_teil2/README.md)), and upload the corrected `webpage/ABOUT.xml` when the operator decides to.
- Theme page 2 links the notebook image `SZ_AAP_W45_081` (H1/2 of example 1, German and English) to the Beilage `o:szd.234`, as its pre-2022 PID did, while the other notebook images link `o:szd.233`. Whether the link should go to the notebook, editorial.

The Klawiter bibliography `o:szd.klawiter` (`data/Klawiter/SZDKLA.xml`) went to production directly on 2026-12-19, without a staging ingest. The updated file of 2026-12-24 (`65befa5f`, LF SHA-256 `8f8b95f63ed933576ccaad0b837af5fba417fa524066a06638b2470e78540d0e`) is in production since 2026-12-28, with the RDF of the new `szd-TORDF.xsl`. Deploying the local `gams-www` `develop` commit `041254c` (`szd-TORDF.xsl`: typed `szd:Person`/`szd:Organisation` blank nodes and `cmn` to ISO 639-2 `chi`) before RDF regeneration is required for `klawiter-rescue`'s `szd_preflight.py --readback` to pass `pilot:AgentNodeShape` (`szd-ontology.ttl` v2.1.0 and `szd-shapes.ttl` Shape 7 now satisfy `041254c`'s `szdo:Person` + `szdo:name` emission, while `041254c` as a GAMS v0.x search projection still diverges from strict v2.1.0 OWL 2 DL / Shape 15 on uncoded `szd:language` literals for `sh`, `xsd:gYear` on `szd:dateOfPublication` and literal `szd:pubPlace`/`szd:publisher`). The operator's steps, with the RDF and the updated `gams/query/fulltext_search.sparql` (`FROM <o:szd.klawiter>` and `szd:dateOfPublication`) in the production datastream `QUERY` of `query:szd.fulltext`, stand in the plan of [klawiter-rescue](https://github.com/chpollin/klawiter-rescue/blob/main/knowledge/plan.md) under D4.

Staging is not reachable for development since 2026-10-13, as the presentation side records.

### Production ingest

Staging is out of use. The operator decided on 2026-12-28 to test everything locally and to ingest directly into production, and checks the corrections there himself instead of the archive approving them on staging. The Klawiter bibliography goes first, the rest follows with the frontend.

The package comes from `scripts/production_package/build_production_package.py`, with complete facsimile folders beside it from `scripts/facsimile_repair_2026_12_28/`. It holds only what differs from production.

1. Done on 2026-12-28: the GAMS update with `main` `7f936ad`, and after it the ingest of all TEI files of the package in one run from the folder `ALLE-TEI`, which holds the content of the folders 1 to 5 with a digit in front of each name for the order. The log reports every object as refreshed, none as new and no error. The RDF of `o:szd.klawiter` on GAMS has the same triples as the local build.
2. Open: the facsimiles (`6b-faksimiles-mets`, the older `6-faksimiles` created the duplicates `o:szd.3533` to `o:szd.3549`, which are deleted in Cirilo once the 17 old objects are updated), the news page (`7-website-texte`, datastream `MISCELLANEOUS` of `context:szd`), the query (`8-suchabfrage`, for `query:szd.fulltext`) and the glossary (`9-glossar`, datastream `ONTOLOGY` of `o:szd.glossar`).
3. Open: the next Klawiter file (`10-klawiter-neu`, object `o:szd.klawiter`). It comes from klawiter-rescue `f8421e8` and stands in `data/Klawiter/SZDKLA.xml` since 2026-12-28 (LF SHA-256 `b27417d6b9fce52117b9456aa7358071e10a00fc7591867f3d86307be0bcf36b`). It adds the publications on the pages of secondary literature by author and corrects the kinds of errors the first measurement found. All identifiers of the file in production are kept. The files `1-klawiter` and `ALLE-TEI/2_SZDKLA.xml` of the package are older and must not be ingested again.

The full-text and person search of production answers HTTP 500, before and after the update of 2026-12-28, and so did a query object of another project. The fault lies in GAMS. `/cocoon/queryToHTML` stops in the step `serverpages` of `gams3/sitemap.xmap` with `Cannot find a 2-argument function named Q{org.apache.cocoon.components.language.markup.xsp.XSLTExtension}escapeJava()`. The logicsheet of Cocoon calls a Java function that the installed Saxon does not offer, presumably since a change of the Saxon version, so the request fails before `szd-Suche.xsl` runs. The GAMS operators have to repair it. Until then the search finds nothing, neither the bibliography nor any other holding.

Partner review and publication of the timeline are pending, see [lebenskalender-lanes](lebenskalender-lanes.md#delivery-state). The production readings of October 2026 are in [Production](#production) on the presentation side.

The corrections of 2026-12-23 and 2026-12-24 ([register_2026_12_23](../scripts/register_2026_12_23/README.md), [gnd_2026_12_24](../scripts/gnd_2026_12_24/README.md), [richtung_2026_12_24](../scripts/richtung_2026_12_24/README.md)) are in production since the ingest of 2026-12-28.

355 entries of `SZDKLA.xml` describe no publication (`describes`). The page shows them with title and Klawiter's text since 2026-12-28 ([Klawiter bibliography](rendering-architecture.md#klawiter-bibliography)), but the search data do not hold them. That needs a change of `szd-TORDF.xsl` and a new ingest of Klawiter, best together with the next corrected export of the bibliography. A gold standard for the correctness of the extraction, drawn before any further correction, is proposed to the operator and is work of the repository klawiter-rescue.

A reading of the pages on *Die Welt von Gestern* on 2026-12-28 found defects that stay uncorrected until the gold standard has measured the extraction, and serve it as known cases. The German editions of `src-wiki-56` agree with Klawiter's text.

- Wrong: `SZDKLA.4486.1` (Cassell, 1943) has the edition statement "3rd edition" and Harry Zohn as author of the introduction. Klawiter gives both for later editions listed under `Subsequent editions`, which have no record of their own.
- Translator named by Klawiter but not recorded: `SZDKLA.844.6`, `884.1`, `1836.1`, `1914.1`, `2791.1`, `4135.1`. Where he names several, as in `844.1`, only the first is recorded.
- Publisher named but not recorded: `SZDKLA.811.1`, `882.1`, `1530.1`, `1814.1`, `1836.1`.
- Extent given but not recorded: `SZDKLA.884.3`, `915.2`, `915.3`, `4135.1`, `4135.2`.

### Missing scans

The scans missing on GAMS as well as in the local archive are listed in [facsimile_repair_2026_12_28](../scripts/facsimile_repair_2026_12_28/README.md#not-built-the-scan-is-missing-locally-as-well), among them text pages of `o:szd.2430`, `o:szd.1618` and `o:szd.231` and a damaged file in `o:szd.2291`. The archive has to supply them.

### Konvolute

- Three production objects are defective and stay out of the staging package and of every ingest, because their files do not name their own PID. `o:szd.korrespondenzen.judischer-jugendverein` and `o:szd.korrespondenzen.judischer-jugendverein-dusseldorf` are two objects for one body, and both name the obsolete PID `o:szd.korrespondenzen.judischer-jugendverein-(dusseldorf)`. `o:szd.korrespondenzen.rascher-und-cie` carries the content of `alberts-margot` and no PID of its own. Operator question, which of the two Jugendverein objects stays, and where the correct content of the Rascher Konvolut can be recovered from.
- Left untouched by `scripts/checkup_2026_09_konvolute/fix_konvolut_defects.py` because the correct value is not established. Specht Richard `SZ-SEF/B9.1` (recipient Richard Specht or Lotte Altmann, archive at the original). `SZ-SAM/B18.1–3` (which date belongs to which piece, archive). `SZ-LAS/B3.33–35`, carried by both `fleischer-max` and `fleischer-victor` with diverging content (which object is canonical, operator). The remaining `needs-archive` and `needs-operator` items of the archive-internal operator report.
- `correspDesc/@type="thirdParty"` for letters between third parties is in the data since 2026-12-28 (`set_direction.py --third-party --apply`). Pieces without recipient, letters by unknown writers, `SZDKOR.reichner-herbert.B.41` and `SZDKOR.meyer-richard.1` stay open and need a reading of the facsimile ([open_cases.csv](../scripts/richtung_2026_12_24/open_cases.csv)).
- `SZDKOR.meyer-richard.1` names no sender, although its title names Richard M. Meyer. The sender needs the facsimile. The letter gets `toZweig` once the name stands in the record.
- `SZDKOR.cohen-betty.1` describes the letter as a typescript, while the facsimile of `o:szd.1437` shows a letter by hand (read by an agent on 2026-12-24). The typescript may refer to the enclosed poems. Archive or operator.
- `SZDKOR.zweig-lotte.8` duplicates `SZ-SAM/B10.12` without a PID. The primary record is `SZDKOR.meingast-anna.B.120` (`o:szd.1134`). Operator decision whether the duplicate is removed.
- Many Konvolut records hold a postmark date in `placeName type="postmark"`, for example "11 6 08" in `SZDKOR.csokor-franz-theodor.1`. A date belongs in a date element, and which one takes it is an encoding decision that also concerns the [CSV mapping](konvolut-csv-mapping.md).
- Whether the `SZ-LAS` pieces with the provenance "Ankauf Christie's London 2014" belong to the same purchase as `SZ-AAP`, archive.
- Thalhuber `SZ-SAM/B17`. The defect lies in the correspondence index `SZDKOR.xml`, which the Konvolut script does not write. Technical, a correction with evidence in the index scripts.
- `SZDKOR.reitter-eugenie.65` is dated 29 February 1934, a day that does not exist. Only the original can give the date.
- Konvolut files that no index entry links, among them pairs of production objects that hold the same letters under two PIDs, such as `moeller-rudolf` and `moller-rudolf` or `weisflog` and `weisflog-heinrich` (list in [data-quality](data-quality.md#unlinked-and-duplicate-konvolute)). Operator decision, which object of each pair stays, whether the other is deleted on GAMS and whether an unlinked single object gets an index entry.
- `SZDKOR.696` counts 66 pieces of `SZ-SAM/AK` from unknown senders, while `unidentified` holds 51 pieces of that group. Which count is right, archive.
- `SZDKOR.35`, `SZDKOR.67`, `SZDKOR.281`, `SZDKOR.320`, `SZDKOR.333`, `SZDKOR.344` and `SZDKOR.379` are titled "1 Korrespondenzstück AN Stefan Zweig" although their TEI counts pieces in both directions. Whether the title or the count is right is a question for the archive.
- The `dc:title` values of the Konvolut objects follow several patterns ([correspondence-gallery-architecture](correspondence-gallery-architecture.md#metadata-quirks)). The header titles of the Konvolut files are their source.

### Timeline lanes

The lanes are generated from the complete Konvolute, and the corpus tests pin that state. The run messages leave editorial work in the Konvolut data.

- Facsimile groups whose records conflict and therefore stay separate, listed in `CONFLICTING_FACSIMILES` of the test. Most are coarser dates in `reichner-herbert` and `meingast-anna` against the day dates of the partner's record. Different places stand for one letter in `fleischer-max` and `zweig-friderike` (`SZ-LAS/B3.75`, Wien and Salzburg) and in the pair `glucksmann-heinrich` and `gluecksmann-heinrich`. `o:szd.3317` stands at two records with different signatures and dates.
- Konvolut files that reuse the `xml:id` values of another Konvolut, which the run lists and the lanes resolve with a file suffix. The largest group is `friedenthal-richard`, `masereel-frans` and `reichner-herbert`, the others involve `czech-suzanne`, `suzanne-czech`, `international-copyright-bureau-ltd.-the`, `heilbron-george`, `fleischer-max`, `fleischer-victor` and `max-und-victor-fleischer`, and the pairs `judischer-jugendverein` and `judischer-jugendverein-dusseldorf`, `meulenhoff` and `meulenhoff-johannes-marius`, `muller` and `muller-einigen-hans`, `weisflog` and `weisflog-heinrich`. Correcting the ids in the Konvolut files is editorial work.

### Ontology

- Register `https://w3id.org/nachlass` and `https://w3id.org/grounds` with a redirect to the documentation pages, by a pull request to `perma-id/w3id.org`. Until then neither namespace resolves. The operator files the request.
- Build `ontology/nachlass-vocab.ttl` with the SKOS profiles for literary archives and retire the redundant wrappers of RiC-O classes in `nachlass:` 0.5.0 ([RiC-O extension proposal](RICO-EXTENSION-PROPOSAL.md#2-disposition-of-nachlass-030)).
- Ground the RiC-O extension proposal with a survey of published RiC-O 1.x extensions beyond BoDi 1.0.1 and M3GIM 0.2, and read Giagnolini et al. (2025) in full before it is cited.
- Measure on the anchor cases of `ontology/szd-anchor-assertions.ttl` what is lost between TEI, RDF and the Correspondence Metadata Interchange Format (CMIF).
- The German prose on `docs/ontology/nachlass-ontology.html` and `grounds.html` was written by an agent and is not yet reviewed by the operator.

### Person index

- `scripts/checkup_2026_09_index/find_unlinked_persons.py` classified 45 persons as "Kandidat gefunden" and 68 as "nur Nachname" in the run of 2026-09-24. The review list is archive-internal and stays outside the repository. A person is linked only where the text hit identifies the index entry unambiguously.
- Operator decisions on the colour-coded archive list. The entries "Filed as …", "Unidentified signatures" and "Zweig Family", the names marked bold, and whether unlinked names the archive wants removed leave the index beyond the certainly unreferenced persons removed on 2026-09-24. Also with the operator are the divergent forenames between holdings and index (Altmann, Miller, Bischoff), persons named only in titles and running text, and Kuro Masu and Králík, whose envelope already points to another entry.
- Archive question, whether the entry for Neumann means the writer or the architect of that name.
- `SZDPER.1026` (Neydisser) has been a name variant of `SZDPER.818` (Lernet-Holenia) since `a108c6f3`, while the library still names the pseudonym's own GND. `SZDPER.1304` never existed, and the body it means, the Selbsthilfevereinigung der jüdischen Blinden in Deutschland, has no entry in the organisation index.
- Archive question on two persons whose GND stands only in the correspondence, so neither page nor RDF resolves the sender. `SZDPER.1767` (Fritz) 1265140413 and `SZDPER.1933` (Grund) 118698540 carry no number, because nothing identifies the writer. 118698540 is the architect Peter Grund (1892–1966), and nothing in `SZDKOR.167` shows that he wrote the letter of 1939. The other entries of this kind received their number on 2026-12-23 ([register_2026_12_23](../scripts/register_2026_12_23/README.md)).
- Persons of the library whose record names a GND that their index entry lacks (`SZDPER.38`, `SZDPER.142`, `SZDPER.858` and others) stay without it. The numbers are undifferentiated name records of the DNB, which stand for no single person, and page and RDF resolve these persons through `#SZDPER.n`.
- Persons whose index entry carries no number because the GND holds no certain record, `SZDPER.2345` (Klaus Fromme), `SZDPER.2346` ([Maria?] Schierning), `SZDPER.2347` (Erich Ami Kaemmerer, written to at Kobe in 1936 and so not the Hamburg lawyer Ami Kaemmerer, who died in 1926) and `SZDPER.2348` (Mrs Miller). `SZDKOR.296` does not say which Alfred Neumann wrote.
- "Trading" (`SZDKOR.959`) is an organisation without index entry, because the letter copies do not give the full name of the firm.
- Senders the facsimile does not settle. `SZDKOR.baer.119` seems to be signed "Baur", the first part of the name is covered, and its text mentions a Dr. Baer. The name before "Otto" on `SZDKOR.lilien-ephraim-mose.117` was not read with certainty. The sender of `SZDKOR.zweig-friderike.43` signs with a forename, possibly "Rosl". `SZDKOR.winternitz-alix.14` is Stefan Zweig's draft for the divorce, its German title names Friderike Zweig and its record Alix Winternitz.
- `SZDKOR.unidentified.105` (o:szd.1532), a cut-out in pencil addressed to a "Du". It speaks of Friedenthal and Rieger in the third person, so the Konvolut of Richard Friedenthal, which also holds it, does not settle writer or addressee. `SZDKOR.geiringer-josef.3` is unsigned, its sender Emmerich Singer rests on the record alone.
- Records whose organisations or participants are missing. `meulenhoff` and the three cards to Max and Victor Fleischer in `fleischer-max` and `fleischer-victor` name no sender or recipient, `reichner-herbert` and `zweig-lotte` hold empty `orgName` elements, and `SZDKOR.431` to `.436` have no sender name and so stand in no group of the index page.
- SZ-LAS/B3.51 is dated 13 December 1913 in `fleischer-victor` and 27 December 1913 in `zweig-friderike`.
- Two cards stand in the Konvolut of another sender, the card of Otto Zarek (`SZDKOR.lilien-ephraim-mose.117`) and the one of Ephraim Mose Lilien (`SZDKOR.judischer-jugendverein.3`). Sender and index line are right, the records were not moved, because a move changes their address.
- The Wikidata number and the life dates of `SZDPER.2171` (Warren P. Munsell, born 1915) probably belong to a son of the same name. The writer of `SZDKOR.international-copyright-bureau.6` acted for the Theatre Guild in 1939.
- `SZDPER.213` (118972731) for the translator Candido de Carvalho in `SZDBIB.1106`, `SZDPER.2341` (Josef Maria Frank) for the undated letter `SZDKOR.141` and 127851461 for Edward Bing rest on the name only.
- `SZDPER.1553` (Alfred Zweig, died 1926) has no reference since all of them name Stefan Zweig's brother `SZDPER.2319`. Whether the entry leaves the index is an operator decision. The Wikidata number of `SZDPER.2220` (Vogt) denotes the surname and not a person.
- Numbers beside a participant given as "Unbekannt/Unidentified", for instance Camill Hoffmann beside "Melli" in the Konvolut `brody-armand`. They probably belong to a second signatory whose name was lost. The letters decide.
- Life dates of the index that differ from the DNB record for some persons, for instance `SZDPER.2068`. Neither side is right throughout, so each needs a look.
- Index entries that share one GND, `SZDPER.124` and `SZDPER.125` with `SZDPER.1680`, `SZDPER.306` with `SZDPER.1921`, `SZDPER.1189` with `SZDPER.2309`, and `SZDPER.2165` with `SZDPER.2262`. A reference by GND cannot decide between them, so the pages print the name without a link until the index holds one entry per GND.
- `SZDPER.1680` carries two GND numbers on one `persName`, separated by " / ".
- Identifications of 2026-12-23 that rest on name and period only. The numbers are entered, and a look at the letters or a hint from the archive has to confirm them.
  - `SZDPER.1817` 129160784, `SZDPER.2331` 127371354 and `SZDPER.2333` 135246024, the last with life dates (1880-07-31 to 1946-12) taken from this uncertain record.
  - `SZDPER.1884` 128492600 (Paul Colin, 1890–1943) fits the letter of 1920 in `SZDKOR.77`, and `SZDPER.1709` 1012761371 (Alfred Wolf, rabbi, 1915–2004) fits the letters of 1937 to 1939 in `SZDKOR.469`. The index entries hold no life dates to confirm either.
  - The sender of `SZDKOR.348` with 128463848.

### Organisation and location index

- Entries still without country or place after the GND reconciliation, because their GND record gives no geographic code, names several places (Herbert Reichner Verlag, `SZDORG.24`) or is missing.
- `SZDSTA.xml` has had no `geo` elements since the data update of June 2021 (`1ed133c2`), so the location RDF carries no coordinates.

### Reconciliation

- A reconciliation script adds Wikidata identifiers through the GND (Wikidata property P227) and writes only unambiguous hits, each with its provenance. It checks the existing GND numbers against the German National Library (DNB) or lobid for existence and redirects and reports contradictions to Wikidata. Persons without GND receive only a suggestion list. Corporate bodies carry no Wikidata identifier yet, and `szd-TORDF.xsl` has no `szd:wikidata` output for them (presentation layer).
- A place list with GeoNames identifiers as the first step of a places index, starting with the autographs (proposed 2026-09-18, not begun).
- The Klawiter links in `ontology/klawiter-assertions.ttl` are proposals of a title matcher, reviewed by an LLM agent alone. Open are the decision whether future proposals come only from the klawiter-rescue reconciliation, and the confirmation by a person.

### Scripts and documentation

- The harness, several scripts and `CLAUDE.md` expect the gams-www checkout at `ZIMLAB/szd` beside this repository. A checkout under the name of the repository, `gams-www`, is not found and needs `SZD_WWW`. Either the documented path stays or the default changes in all these places.
- `reconcile_klawiter.py` and `generate_instances.py` with `reconciliation_report.md` and `reconciliation_results.json` stay at the top level of `scripts/`. `generate_instances.py` is outdated (emits `xsd:date` and only 5 collections) and must not be run against the hand-curated `ontology/sample-instances.ttl` without being rewritten (`curate review`, 2026-12-24); operator decision whether to retire or rewrite it.
- `scripts/staging_package/build_staging_package.py` still names retired index includes (`szd-Organisationen.xsl`, `szd-Personenliste.xsl`, `szd-Standortliste.xsl`) instead of `szd-Index.xsl` and still lists `ref whitespace` as undecided (`curate review`, 2026-12-24).
- `scripts/staging_package/` and `scripts/datenkorrektur_2026_09_29/` have no README.
- The release metadata in `CITATION.cff` (version and release date) names the state of the last Zenodo deposit and needs the operator's confirmation with the next one.
- `scripts/check_data.py` runs before every staging package. Its check for NFC only warns until the operator decides the normalisation. The check for correspondence dates after 1950 still warns as well, although the century corrections are done. Its one finding is the publication date in the header of `SZDKOR.xml`, so the check can move into the enforced set once it reads the letters alone. Two of the [import errors](data-quality.md#import-errors-in-the-konvolut-records) could be checked without network and are not yet, a title that names other correspondents than `correspAction`, and a person name that differs from the index entry its reference leads to (proposal, agent, 2026-12-24). The known exceptions of the enforced checks are the open findings listed in this plan.
- `scripts/checkup_2026_09_konvolute/fix_konvolut_defects.py --verify` finds, for several of its entries, neither the old nor the new value any more. For `SZDKOR.reichner-herbert.B.271`, `.B.272`, `SZDKOR.moller-rudolf.1` and `.2` the corrections of 2026-12-24 touched the same records and probably replaced the text. The others, among them `SZDKOR.reichner-herbert.B.50`, `SZDKOR.hirschfeld-eugenie.B.19` and `SZDKOR.fleischer-victor.B.201` and `.B.202`, are not traced.
- The Python tooling of the repository (`pyproject.toml`, `uv`, `ruff` configuration, pre-commit) is an operator decision. Until then the scripts touched in September 2026 are checked with the `ruff` rule set of the house style from the command line, and the formatter has not been run over the holdings.
- `scripts/SZ-AAL-Pipeline/` holds a second, diverging `szd_pipeline.py` beside `scripts/Processing Pipeline/` and has no README. Which one stays?

## Presentation side

### Pending frontend release

The state of the former branch `frontend-final` (`9352e81`), the RDF corrections, the frontend improvements and the refactoring of 2026-12-28 are on `main` of gams-www ([first entry](journal.md#2026-12-28-integriert-rdf-corrections-frontend-release-and-clean-up), [refactoring](journal.md#2026-12-28-integriert-refactoring-of-the-presentation-layer)). Production shows them since the GAMS update of 2026-12-28. A second update of the same day delivered `main` `fc0124e` with the slimmer Klawiter page (one-line notice, no rules) and the entries without a publication. The four compared stylesheets, styles and scripts on the server equal `main`, and four live views hold the same entries as the local build.

### Cache and image download deployment

The asset-version and download fixes must reach production as one release after local verification. The GAMS operators still need to apply and verify the response policy in [deployment architecture](deployment-architecture.md#asset-releases-and-cache-headers). Check the download on the SZD domain after release, because other hosts do not expose its cross-origin failure.

### GAMS objects and references

These items need the operator, because they are Cirilo settings or ingests, see [governance](governance.md#who-does-what). The target values are listed in [deployment-architecture](deployment-architecture.md#cirilo-references).

#### Production

`local-test-build/check-instance.py --instance production --data` reads every reference, query and `RDF` datastream and compares every `TEI_SOURCE` with the data repository. Its checklist is the current list of open operator steps. The state of 2026-10-13, during the operator's re-ingest:

- The operator set the `TORDF` references of `o:szd.werke`, `o:szd.lebensdokumente`, `o:szd.standorte`, `o:szd.bibliothek` and `o:szd.lebenskalender` from the retired host glossa to `https://gams.uni-graz.at/szd/szd-TORDF.xsl` and re-ingested indexes, holdings and theme pages. The RDF of works, personal documents, organisation, locations, work index, biography, Aufsatzablage and all theme pages matches the local build. The library RDF and the indexes were refreshed afterwards. The Konvolute whose `TEI_SOURCE` still predates the data repository stay as they are for now, by operator decision of 2026-10-13. By the same decision the datastreams `STARTSEITE`, `ABOUT` and `MISCELLANEOUS` of `context:szd` and the `ONTOLOGY` of `o:szd.glossar` are not replaced from the data repository, so `check-instance.py` keeps listing them. The data repository version of `STARTSEITE` would also add a `figure` with `STARTBILD` to the rendered text, and that of `MISCELLANEOUS` holds the corrected news numbering and the repointed Dostojewski facsimile, so the live news page keeps the duplicate id `miscellaneous.2` until a release brings the stylesheet of 2026-12-23, which gives the id only to the first item with a number. The production versions of `STARTSEITE`, `ABOUT` and `MISCELLANEOUS` still declared CC BY-NC-SA 4.0 on 2026-10-09 ([project](project.md#7-licences)).
- `o:szd.werkindex`, `o:szd.personen` and `o:szd.standorte` reference their include files `szd-Werkliste.xsl`, `szd-Personenliste.xsl` and `szd-Standortliste.xsl`. They serve the current output since the operator's update after 2026-10-09, but GAMS apparently caches a transformation by its top-level file, see [deployment-architecture](deployment-architecture.md#stylesheet-references). The operator sets the three `STYLESHEET` references to `https://gams.uni-graz.at/szd/szd-Index.xsl`, and afterwards the four include files can be deleted.
- Several `STYLESHEET` references use `http://gams.uni-graz.at/szd/` and work through a redirect. The target is `https`.
- `o:szd.korrespondenzen.berger-gisela`, `o:szd.korrespondenzen.ferencak-mirko-m.`, `o:szd.korrespondenzen.oppeln-bronikowski-friedrich` and `o:szd.collection.1` exist only in production and are superseded. The operator deletes them. `o:szd.korrespondenzen.warren-p.-munsell` has no entry and no RDF.
- `o:szd.nli` exists only on staging and has no source in the data repository, although [data](data.md) and the object manifest list it.
- A refresh of a TEI file whose graphic is referenced with `file:///img/…` uploads the image as a datastream and rewrites the reference. For theme page 8 on 2026-10-09 this step failed with "Invalid byte 2 of 3-byte UTF-8 sequence" while it succeeded for theme pages 2 to 7 on 2026-10-13, so the cause is not the encoding of the file. Referencing the existing datastream (`info:fedora/<PID>`) avoided it.
- In `gams-www`, local `develop` commit `041254c` (`szd-TORDF.xsl`, Klawiter contributor blank-node typing and `cmn` to `chi` language mapping, satisfying Shape 7 in `szdo:` v2.1.0 while retaining the v0.x search-projection departures on `sh` language literals and `xsd:gYear`) awaits push to ZimLab over Uni-VPN and release to `main`/production, together with the resolution of the author-page authors, which the operator commissioned on 2026-12-28. In production, `query:szd.fulltext` awaits copying of the updated `gams/query/fulltext_search.sparql` (`FROM <o:szd.klawiter>` and `szd:dateOfPublication`).

#### Staging, reading of 2026-09-24

Staging is not reachable for development since 2026-10-13. This reading is kept as the last known state.

- The data repository builds the ingest package with `scripts/staging_package/build_staging_package.py`. Its README gives the order (indexes, holdings, Konvolute) and lists per object the references still missing, read live from staging. The package is regenerated after every data change and never while an ingest from it runs.
- Many references end in a trailing illegal character (HTTP 400, "Illegal character in path"). References typed by hand, such as the `TORDF` of `o:szd.bibliothek` and of the index objects, were clean, which points to the way the other references were entered. The pages render, but an object with an unusable `TORDF` keeps RDF that differs from the local build.
- The `TORDF` reference of `o:szd.werkindex`, `o:szd.nli` and `o:szd.autographen` points to the dead path `trunk/www`.
- Konvolute created by the ingest reference the generic `tei.xsl` inherited from `cirilo:TEI.szd` instead of `szd-Konvolut.xsl`.
- `o:szd.publikation` and `o:szd.korrespondenzen.ferencak-mirko-m` exist only on staging and are to be deleted.
- The `QUERY` datastreams of `query:szd.standort_search` and `query:szd.category_search` lack `FROM <o:szd.organisation>`, that of `query:szd.work_search` lacks `FROM <o:szd.aufsatzablage>` (read on 2026-09-23). The production queries equalled the templates in [gams/query/](../gams/query/README.md) after the 2026-10-09 update; `query:szd.fulltext` now awaits the updated template (`FROM <o:szd.klawiter>` and `szd:dateOfPublication`).

### Browser review of the release of 2026-09-24

The release of 2026-09-24 reached production with the go-live of 2026-10-09. These details have no recorded review in a browser yet, in both languages:

- the permalink button and box of the Lebenskalender
- the glossary with jump bar, subcategory dropdowns and category search links
- the gold arrow of the introduction on theme page 1 (`o:szd.thema.1`)

### Refactoring

Derived on 2026-09-29 from six read-only analyses (JavaScript, CSS, XSLT architecture, RDF and search, test harness, data repository). Phase 0, the test net, is done. The settings decided for it are in the [specification](specification.md#refactoring-settings-operator-decision-of-2026-09-29). Every step uses the scope-specific gate in [testing](testing.md#rule) and, where nothing visible may change, a snapshot comparison against the commit before it.

#### Phase 1, defects with visible effect

Done on 2026-10-21, see the [journal](journal.md#2026-10-21-integriert-refactoring-phase-1-in-part-and-native-data-basket): `relationToWork` of the library, organisation hits in `szd-Suche.xsl`, the English plural, English "Blatt" and the missing `PID` in the library entries.

The remaining four corrections of the RDF, languages of the scribe, provenance of the autographs, both language forms of repository names and the name variants of an author in the full text, followed on 2026-12-28, see the [journal](journal.md#2026-12-28-integriert-rdf-corrections-frontend-release-and-clean-up).


#### Phase 2, dead code and module split

Done on 2026-12-28, see the [journal](journal.md#2026-12-28-integriert-refactoring-of-the-presentation-layer). `szd-Templates.xsl` is split into six modules behind the unchanged include ([rendering-architecture](rendering-architecture.md#the-template-library)), the page stylesheets are written anew on them, and dead code is gone. The lookup of the jump anchors runs once per page, which shortened the build of the large lists. The step went beyond the original plan of byte-identical output where a page contained an error, and the commits in gams-www name every visible change.

#### Phase 3, dependency removal

The order is fixed. Every step keeps the [global functions](rendering-architecture.md#global-functions) and passes the harness as [testing](testing.md#rule) requires.

1. JavaScript. Own disclosure and dropdown handling, a `dialog` lightbox instead of fancybox, with unchanged class names. The search form and the data basket work without jQuery since 2026-12-28.
2. The data basket without DataTables, Buttons and pdfmake is done, see the [journal](journal.md#2026-10-21-integriert-refactoring-phase-1-in-part-and-native-data-basket) and [rendering-architecture](rendering-architecture.md#project-scripts). The six library files it no longer needs were deleted on 2026-12-28. `js/jszip.js` stays for the IIIF download.
3. The Bootstrap CSS. Dead rules and duplicates are gone and colours stand in tokens since 2026-12-28. An own reset, layout, utilities and components layer replaces the import, verified by computed styles at several widths. The computed-style comparison used in September, the script `css-equivalence.cjs` kept untracked under `local-test-build/build/` of a working copy, becomes a test under `local-test-build/test/` with Playwright as development dependency. Breakpoints are unified as a deliberate visible change.
4. The icons, an SVG sprite with an `icon` template.

#### Phase 4, data repository

The script defects, the shared helpers in `_szd_io.py`, the read-only check `check_data.py` before every staging package and the deterministic corrections were done in the data repository on 2026-09-29, see the [journal](journal.md#2026-09-29-integriert-data-repository-clean-up-refactoring-phase-4). The century corrections followed on 2026-12-24 ([gnd_2026_12_24](../scripts/gnd_2026_12_24/README.md)), NFC normalisation of the sources remains as an [operator question](#data-questions).

### Known findings without a planned fix

- The open findings in [rdf-mapping](rdf-mapping.md#open-findings) need a golden comparison and a renewed ingest each.
- Thirteen jump targets of the correspondence index have no section in the gallery, because the index and the facsimile metadata write the name differently (`altmann-manfred`, `kahn-martha`, `podbielski` and `podbieliki`, `galatti-r.` with a full stop and others). `local-test-build/test/stack-link.smoke.mjs` lists them, and the names have to be aligned in the metadata.
- The facsimile metadata of `context:szd.facsimiles.korrespondenzen` hold a date `02-29.1931` (SZ-SAM/B7.14), a shelfmark `Z-AP2/W-H122a` and recipients in reversed order where a piece has several.
- Bootstrap sets a minimum width of 992 px for print, so pages print scaled down. Lifting it gives larger text and about twice as many pages.
- The findings in the [search renderer](search-architecture.md#open-findings-in-the-renderer) and the [assessment of the queries](search-architecture.md#assessment-of-the-queries) wait on the operator question on the search queries.

## Operator questions

### Data questions

- Ontology identifiers. The namespace `https://w3id.org/nachlass#` keeps its German name, and `szd:glossar`, the hybrid `szd:objecttyp` and glossary concepts such as `szdg:DatumEvidenz` keep German-derived identifiers, because they belong to the live GAMS vocabulary and the glossary. Rename them together with the glossary and the presentation layer, or keep them?
- Einheitssachtitel. The former repository rules required `title[@type="Einheitssachtitel"]` in German and English, while the renderer groups a language-neutral one correctly in both languages ([collections](collections.md#rendering-contract-grouped-lists)). Is the bilingual form an editorial obligation?
- Rights. Every TEI header states CC BY 4.0 in `availability`, while the [README](../README.md#licence) says the rights of the archival research data remain with the archive. Which statement applies for the archive data? The operator decision of 2026-10-09 publishes all content of the portal, data and texts, under CC BY 4.0 ([specification](specification.md#licences)).
- WEMI `Book`/`Item` vs `Manifestation` domains (`curate review`, 2026-12-24). Should physical library books (`szdo:Book`) be dual-typed as `szdo:Item` (requiring widened domains on `editor`, `illustrator`, `writerForeword`, `writerAfterword` and `dateOfPublication` to avoid an OWL disjointness clash with `Manifestation`), or linked via an explicit property instead?
- Glossary. `data/Glossary/szd-Glossary.xml` uses non-standard `skos:Schema` (required while `szd-static.xsl` matches `//skos:Schema[1]/@rdf:about`) and carries a dangling `skos:hasTopConcept` `#Standorte`, both reported as non-blocking warnings by `ontology/validate.py`.
- Editorial rulings from the archive checkup. Whether an index entry counts an archival bundle or a correspondence relationship, what bracketed title dates mean, one notation for unidentified senders, and the classification vocabulary of the Aufsatzablage.
- Archive questions on missing scans and on dates only the originals can supply.
- NFC. The person index writes a large part of its names decomposed, and a few further files carry single decomposed characters. Should the data repository normalise all its TEI sources to precomposed Unicode (NFC), or leave the form as delivered? The presentation side asks the same question, because the index sort compensates through `fn:filing-key` while other string comparisons do not ([data](data.md#known-data-issues)).
- Project ODD. The annotation rules that [szd-teiCrafter](https://github.com/DigitalHumanitiesCraft/szd-teiCrafter/blob/main/knowledge/annotation.md) follows for persons, organisations, places and dates were set by the operator on 2026-10-31. The edition team still has to decide the following points.
  1. Whether places refer to GND, GeoNames or a place index of the project. The editor keeps GND and GeoNames side by side until this is decided.
  2. When `hand`, `reason` and `extent` are recorded on `add`, `del`, `unclear` and `gap`, and with which values.
  3. Whether the headers of the holdings follow the rule of the annotated letters that titles such as Dr. stay outside `persName`.
  4. Which values `revisionDesc/@status` takes on acceptance. The editor uses `draft` and `approved` provisionally.
  5. How the two Konvolut files are handled that the audit of 2026-10-30 found invalid against TEI All 4.12.0. The audit note does not name the files.
- Project lead. The former data-repository knowledge named the Literaturarchiv Salzburg as project lead, the former presentation-layer knowledge, following the About and Imprint datastreams, DHCraft since 2022 ([project](project.md#10-participants)). Which statement holds? This question arose from the merge of the two knowledge bases on 2026-10-28.

### Presentation questions

- Uncertain identifications. The index entries whose number rests on name and period only are listed under [Person index](#person-index) and look like every other entry on the pages. Should readers see that they are uncertain, and if so in the index alone or at the letters as well?
- Konvolut direction of the correspondence gallery. Three ways are open, each analysed in [correspondence-gallery-architecture](correspondence-gallery-architecture.md#three-konvolut-levels).
  1. Couple to the curation. Extend the gallery query by the Konvolut PID per piece and group by Personen-Konvolut with titles and links from the objects. Exact and solves the postcards, but needs a GAMS change and yields roughly the person view.
  2. Keep the B view and split the postcards by sender. Local to gams-www, but coarser than the curation for the collective B shelfmarks.
  3. Drop the switch, since the person view with its stack links already leads to the Konvolute.
- Collapse threshold and person jump navigation. How should the collapsing of gallery groups beyond eight cards interact with the person-based jump navigation in the header, whose targets may lie in a collapsed part?
- Timeline. The integrated timeline is switched off since 2026-10-09, and its prototype `local-test-build/proto/zeitleiste-lanes.*` still runs in `npm run test:proto`. Should the prototype stay, and under which condition is the timeline published?
- Autographs without author. `szd-Autographen.xsl` renders a section `#withoutAuthor`, but the jump bar omits the link "o.V." for `o:szd.autographen`. Should the autographs receive the link?
- Groups SCH and ST in the register of the Aufsatzablage. Should they stay groups of their own?
- English title of the work index. Menu "Index" and menu "Estate" both show "Works" for two different pages. Should the work index become "Index of Works" in menu, heading and page title?
- Search queries. Does "the queries stay unchanged" of 2026-09-23 mean the datastreams running on staging or the templates in [gams/query/](../gams/query/README.md), formerly `query/` of gams-www? The templates differ from the running queries beyond the `FROM` gaps listed above.
- RDF model questions, collected for one pass: `szd:Enclosur`, the category mapping against the actual values, every correspondence piece fixed to `SZDSTA.1`, the base of `connectedWithDocument`, date typing of birth and death, the Wikidata block, `partyInvolved` on autographs. The full list of open findings is in [rdf-mapping](rdf-mapping.md#open-findings).

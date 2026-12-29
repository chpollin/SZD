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
updated: 2026-12-29
authors: [Christopher Pollin]
generated-with: Claude Code (Claude Opus 5.5)
related: [specification, journal, governance, deployment-architecture]
---

# Plan

The accepted open technical work on the data repository and on the presentation layer in gams-www, and the questions that need a decision by the operator or the archive. A finished item leaves this list, and its outcome goes into the [journal](journal.md). Standing decisions live in the [specification](specification.md). The work is grouped into a data side, a presentation side and the operator questions of both.

## Data side

### Production ingest

Staging is out of use. The operator decided on 2026-12-28 to test everything locally and to ingest directly into production, and checks the corrections there himself instead of the archive approving them on staging. What goes online is his decision alone, and no approval by the archive is asked for ([governance](governance.md#roles)).

The package comes from `scripts/production_package/build_production_package.py`, with METS packages for the facsimiles beside it from `scripts/facsimile_repair_2026_12_28/`. The folder `ingest_produktion_2026-12-29` was put together by hand and holds the two waiting files only. The option `--base` takes the commit of the last ingest (`cd6d950f` holds the state after the ingest of 28 December, `5f6389dc` the Klawiter file ingested on 29 December). Konvolute and theme pages are included when they changed since then, and indexes, holdings, the news page and the query always. It writes the current Klawiter file as `1-klawiter` and does not write the glossary. The folder `10-klawiter-neu` of the package of 28 December was added by hand.

Production holds the ingests of 28 and 29 December ([journal](journal.md#2026-12-29-integriert-rebuilt-klawiter-file-and-frontend-release-in-production)). Its Klawiter file comes from klawiter-rescue `4d2a1ce` and stands in Git at `5f6389dc`. What the measurements by LLM agents found in two earlier versions of it stands in the [status of klawiter-rescue](https://github.com/chpollin/klawiter-rescue/blob/main/knowledge/status.md#what-is-known-about-the-correctness). No person has checked the data.

Two files wait for the ingest by the operator, in `PROJECTS/szd/ingest_produktion_2026-12-29`. They do not depend on each other.

- `1-klawiter/SZDKLA.xml` for `o:szd.klawiter`, from klawiter-rescue `8179f0c` (LF SHA-256 `aa2bf2e2e08e8965ff2f3ba14ab925f69adeb5727fbf2e90d30a644082931cf8`), the same as `data/Klawiter/SZDKLA.xml`. It keeps every publication and identifier of the file in production. What it adds stands in the [status of klawiter-rescue](https://github.com/chpollin/klawiter-rescue/blob/main/knowledge/status.md#file-waiting-for-ingest). It goes in through the [dialog for TEI documents](deployment-architecture.md#ingesting-tei-with-cirilo). The RDF must then hold the 73,139 triples of the local build.
- `2-ontologie/szd-ontology.xml` for the datastream `ONTOLOGY` of `o:szd.ontology`. No document describes the dialog for this object, which has a content model of its own, so its steps are recorded at the ingest. Afterwards the datastream must name version 3.0.0, and GAMS renders the page of the object from it.

After the ingest one command compares both files with what GAMS serves, with three requests ([deployment architecture](deployment-architecture.md#reading-back-an-ingest)). The expected RDF lies ready in `PROJECTS/szd/pruefung_2026-12-29`.

```bash
python scripts/production_package/read_back.py compare --package <PROJECTS>/szd/ingest_produktion_2026-12-29 --work <PROJECTS>/szd/pruefung_2026-12-29 --fetch --part klawiter --part ontology
```

`--part website` with two further requests shows after a GAMS update whether the correction of the permalink is served. Until the comparison is done, `data/Klawiter/SZDKLA.xml` keeps the file named above, although klawiter-rescue has built a newer one ([next delivery](https://github.com/chpollin/klawiter-rescue/blob/main/knowledge/status.md#next-delivery)). That file names the author of a volume in `monogr/author`, which `szd-klawiter.xsl` does not show yet. The page needs this change, tested and released in gams-www, before the newer file is ingested.

The 17 facsimile objects with missing pages or an unreadable manifest stay as they are, by operator decision of 2026-12-29. The duplicates `o:szd.3533` to `o:szd.3549` are deleted since the same day. The state of the 17 objects in production and the package that would repair them are described in the [README of the repair](../scripts/facsimile_repair_2026_12_28/README.md#decision-of-29-december-2026).

The log of Cirilo does not decide whether an ingest succeeded ([Ingesting TEI with Cirilo](deployment-architecture.md#ingesting-tei-with-cirilo)). `1-klawiter` in the package of 28 December holds the file of 24 December and must not be ingested again. The current file stands in the folder named above.

The full-text and person search of production answers HTTP 500, before and after the update of 2026-12-28, and so did a query object of another project. The fault lies in GAMS. `/cocoon/queryToHTML` stops in the step `serverpages` of `gams3/sitemap.xmap` with `Cannot find a 2-argument function named Q{org.apache.cocoon.components.language.markup.xsp.XSLTExtension}escapeJava()`. The logicsheet of Cocoon calls a Java function that the installed Saxon does not offer, presumably since a change of the Saxon version, so the request fails before `szd-Suche.xsl` runs. The GAMS operators have to repair it. No document records that they know of it. Until then the search finds nothing, neither the bibliography nor any other holding.

The production readings of October 2026 are in [Production](#production) on the presentation side.

189 entries of `SZDKLA.xml` describe neither a publication nor a person. The page shows them with title and Klawiter's text since 2026-12-28 ([Klawiter bibliography](rendering-architecture.md#klawiter-bibliography)), and `szd-TORDF.xsl` writes 185 of them into the search data with title, text and categories. The other four are empty category pages, which the page leaves out as well. Production holds these data since 2026-12-29. Errors of the bibliography, among them those found in a reading of the pages on *Die Welt von Gestern*, are corrected and measured in [klawiter-rescue](https://github.com/chpollin/klawiter-rescue/blob/main/knowledge/plan.md).

Left over from the decisions made for staging. Whether production holds `o:szd.375` and `o:szd.263` was not read. Further objects to delete stand under [Production](#production).

- Delete `o:szd.375` and `o:szd.263` and carry signature and date of the latter into `o:szd.2939` ([decisions of 2026-09-22](journal.md)). The two superseded Konvolute of the same decision stand under [Production](#production). The sheet of `SZ-AP2/W-H206`, which `o:szd.2939` shows, also lies as the first two images in `o:szd.220` (noted on 2026-09-22, not read again since).
- Upload the corrected `webpage/ABOUT.xml` when the operator decides to ([scripts/audit_2026_10_13_teil2/](../scripts/audit_2026_10_13_teil2/README.md)).
- Theme page 2 links the notebook image `SZ_AAP_W45_081` (H1/2 of example 1, German and English) to the Beilage `o:szd.234`, as its pre-2022 PID did, while the other notebook images link `o:szd.233`. Whether the link should go to the notebook, editorial.

### Missing scans

The scans missing on GAMS as well as in the local archive are listed in [facsimile_repair_2026_12_28](../scripts/facsimile_repair_2026_12_28/README.md#not-built-the-scan-is-missing-locally-as-well), among them text pages of `o:szd.2430`, `o:szd.1618` and `o:szd.231` and a damaged file in `o:szd.2291`. The archive has to supply them.

### Konvolute

- Three production objects are defective and stay out of every ingest, because their files do not name their own PID. `o:szd.korrespondenzen.judischer-jugendverein` and `o:szd.korrespondenzen.judischer-jugendverein-dusseldorf` are two objects for one body, and both name the obsolete PID `o:szd.korrespondenzen.judischer-jugendverein-(dusseldorf)`. `o:szd.korrespondenzen.rascher-und-cie` carries the content of `alberts-margot` and names the wrong PID `o:szd.rascher-und-cie`. Operator question, which of the two Jugendverein objects stays, and where the correct content of the Rascher Konvolut can be recovered from.
- Left untouched by `scripts/checkup_2026_09_konvolute/fix_konvolut_defects.py` because the correct value is not established. Specht Richard `SZ-SEF/B9.1` (recipient Richard Specht or Lotte Altmann, archive at the original). `SZ-SAM/B18.1–3` (which date belongs to which piece, archive). `SZ-LAS/B3.33–35`, carried by both `fleischer-max` and `fleischer-victor` with diverging content (which object is canonical, operator). The remaining `needs-archive` and `needs-operator` items of the archive-internal operator report.
- Direction of a letter. Pieces without recipient, letters by unknown writers, `SZDKOR.reichner-herbert.B.41` and `SZDKOR.meyer-richard.1` stay open and need a reading of the facsimile ([open_cases.csv](../scripts/richtung_2026_12_24/open_cases.csv)).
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

The timeline is not published, and under which condition it goes online is an open [presentation question](#presentation-questions) for the operator. Its state is in [lebenskalender-lanes](lebenskalender-lanes.md#delivery-state).

The lanes are generated from the complete Konvolute, and the corpus tests pin that state. The run messages leave editorial work in the Konvolut data.

- Facsimile groups whose records conflict and therefore stay separate, listed in `CONFLICTING_FACSIMILES` of the test. Most are coarser dates in `reichner-herbert` and `meingast-anna` against the day dates of the partner's record. Different places stand for one letter in `fleischer-max` and `zweig-friderike` (`SZ-LAS/B3.75`, Wien and Salzburg) and in the pair `glucksmann-heinrich` and `gluecksmann-heinrich`. `o:szd.3317` stands at two records with different signatures and dates.
- Konvolut files that reuse the `xml:id` values of another Konvolut, which the run lists and the lanes resolve with a file suffix. The largest group is `friedenthal-richard`, `masereel-frans` and `reichner-herbert`, the others involve `czech-suzanne`, `suzanne-czech`, `international-copyright-bureau-ltd.-the`, `heilbron-george`, `fleischer-max`, `fleischer-victor` and `max-und-victor-fleischer`, and the pairs `judischer-jugendverein` and `judischer-jugendverein-dusseldorf`, `meulenhoff` and `meulenhoff-johannes-marius`, `muller` and `muller-einigen-hans`, `weisflog` and `weisflog-heinrich`. Correcting the ids in the Konvolut files is editorial work.

### Ontology

- Version 3.0.0 joins the three former files under `https://gams.uni-graz.at/o:szd.ontology` (operator decision of 2026-12-29, [ontology](ontology.md#versions)). It waits for its ingest ([Production ingest](#production-ingest)), and until then version 1.0 is served. Data, stylesheets and queries stay as they are.
- Decide whether the [RiC-O extension proposal](RICO-EXTENSION-PROPOSAL.md) is continued. It describes the former generic part, whose terms now stand under the address of the project, and needs either those terms or an address of its own.
- If it is continued, ground it with a survey of published RiC-O 1.x extensions beyond BoDi 1.0.1 and M3GIM 0.2, build the SKOS profiles for literary archives, and read Giagnolini et al. (2025) in full before it is cited.
- Doubts from the comparison with the published definitions of 2026-12-29 (LLM agent). No source contradicts these mappings, and whether they fit is the operator's judgement.
  - `hasProvenanceFeature` falls under `crm:P56`, whose domain is the physical object, so a `rico:RecordResource` that bears a mark is inferred to be one.
  - `Enclosure` falls under `rico:RecordPart`, which RiC-O defines by its contribution to the intellectual completeness of the record. An envelope may not meet that.
  - `supersedes` falls under `prov:wasRevisionOf`, although an assertion with an entirely different value is hardly a revision.
  - `isPartOf` admits every `rico:RecordResource`, while `rico:isOrWasIncludedIn` has only record and record set.
  - `isAdaptationOf` includes film, which the definition of `lrm:R22` does not name.
- Measure on the anchor cases of `ontology/szd-anchor-assertions.ttl` what is lost between TEI, RDF and the Correspondence Metadata Interchange Format (CMIF).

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

- Websites that no longer answer. `szd-Standortliste.xsl` and the holdings link the address in `org/@corresp`. Of the addresses outside the project, seven lead nowhere (checked on 2026-12-29), `SZDSTA.1` with `SZDORG.31` (Literaturarchiv Salzburg), `SZDSTA.2` with `SZDORG.40` (Fredonia), `SZDSTA.3` with `SZDORG.53` (National Library of Israel), `SZDSTA.10` with `SZDORG.18`, `SZDSTA.17` with `SZDORG.1`, `SZDSTA.34` with `SZDORG.45` and `SZDSTA.36` with `SZDORG.27`. `SZDSTA.33` with `SZDORG.26` gave no answer in time. The new addresses have to be looked up and enter with the next ingest of the two indexes. The address of the Literaturarchiv also stands in the headers of the TEI files ([data model](data-model.md)).
- Entries still without country or place after the GND reconciliation, because their GND record gives no geographic code, names several places (Herbert Reichner Verlag, `SZDORG.24`) or is missing.
- `SZDSTA.xml` has had no `geo` elements since the data update of June 2021 (`1ed133c2`), so the location RDF carries no coordinates.

### Reconciliation

- A reconciliation script adds Wikidata identifiers through the GND (Wikidata property P227) and writes only unambiguous hits, each with its provenance. It checks the existing GND numbers against the German National Library (DNB) or lobid for existence and redirects and reports contradictions to Wikidata. Persons without GND receive only a suggestion list. Corporate bodies carry no Wikidata identifier yet, and `szd-TORDF.xsl` has no `szd:wikidata` output for them (presentation layer).
- A place list with GeoNames identifiers as the first step of a places index, starting with the autographs (proposed 2026-09-18, not begun).
- The Klawiter links in `ontology/klawiter-assertions.ttl` are proposals of a title matcher, reviewed by an LLM agent alone. Open is the decision whether future proposals come only from the klawiter-rescue reconciliation.

### Scripts and documentation

- The harness, several scripts and `CLAUDE.md` expect the gams-www checkout at `ZIMLAB/szd` beside this repository. A checkout under the name of the repository, `gams-www`, is not found and needs `SZD_WWW`. Either the documented path stays or the default changes in all these places.
- `reconcile_klawiter.py` with `reconciliation_report.md` and `reconciliation_results.json` stays at the top level of `scripts/`.
- `scripts/production_package/` and `scripts/datenkorrektur_2026_09_29/` have no README.
- The release metadata in `CITATION.cff` (version and release date) names the state of the last Zenodo deposit and needs the operator's confirmation with the next one.
- `scripts/check_data.py` runs before every ingest package. It does not check blanks in `xml:id`, of which four were corrected on 2026-12-28. Its check for NFC only warns until the operator decides the normalisation. The check for correspondence dates after 1950 still warns as well, although the century corrections are done. Its one finding is the publication date in the header of `SZDKOR.xml`, so the check can move into the enforced set once it reads the letters alone. Two of the [import errors](data-quality.md#import-errors-in-the-konvolut-records) could be checked without network and are not yet, a title that names other correspondents than `correspAction`, and a person name that differs from the index entry its reference leads to (proposal, agent, 2026-12-24). The known exceptions of the enforced checks are the open findings listed in this plan.
- `scripts/checkup_2026_09_konvolute/fix_konvolut_defects.py --verify` finds, for several of its entries, neither the old nor the new value any more. For `SZDKOR.reichner-herbert.B.271`, `.B.272`, `SZDKOR.moller-rudolf.1` and `.2` the corrections of 2026-12-24 touched the same records and probably replaced the text. The others, among them `SZDKOR.reichner-herbert.B.50`, `SZDKOR.hirschfeld-eugenie.B.19` and `SZDKOR.fleischer-victor.B.201` and `.B.202`, are not traced.
- The Python tooling of the repository (`pyproject.toml`, `uv`, `ruff` configuration, pre-commit) is an operator decision. Until then the scripts touched in September 2026 are checked with the `ruff` rule set of the house style from the command line, and the formatter has not been run over the holdings.
- `scripts/SZ-AAL-Pipeline/` holds a second, diverging `szd_pipeline.py` beside `scripts/Processing Pipeline/` and has no README. It repeats most of the smaller version there and adds commands for filling in, batches and validation. Both stay (decided 2026-12-28), the larger one still lacks a guide.

## Presentation side

### Cache and image download deployment

The asset-version and download fixes are in production since the release of 2026-12-28. The GAMS operators were asked in September 2026 about compression and cache control for JavaScript. Whether they know the full response policy is not recorded. It stands in [deployment architecture](deployment-architecture.md#asset-releases-and-cache-headers). A check of the download on the SZD domain after the release is not recorded. Other hosts do not expose its cross-origin failure.

### Frontend release of 2026-12-29

Production serves `main` `6e49936` of gams-www (`develop` `7ba1afd`, asset version `20261229-1`) since 2026-12-29. In it the short address of a Klawiter permalink ends at 404, because GAMS answers `/o:szd.klawiter` with a query that way. `develop` `17ca4be` (asset version `20261229-2`) leads to the method address. It is merged into the local `main` (`5fa9c3e`) with the operator's approval and waits for the push, which needs the VPN of the university, and a GAMS update without an ingest. The release `6e49936` shows the Klawiter entries in the shared frame of the other collections and aligns their page with the header ([Klawiter bibliography](rendering-architecture.md#klawiter-bibliography)). What the release `b7b629a` before it brought stands in the [journal](journal.md#2026-12-29-integriert-rebuilt-klawiter-file-and-frontend-release-in-production).

### GAMS objects and references

These items need the operator, because they are Cirilo settings or ingests, see [governance](governance.md#who-does-what). The target values are listed in [deployment-architecture](deployment-architecture.md#cirilo-references).

#### Production

`local-test-build/check-instance.py --instance production --data` reads every reference, query and `RDF` datastream and compares every `TEI_SOURCE` with the data repository. Its checklist is the current list of open operator steps, but the run ends with an error even where nothing is wrong. It lists `o:szd.nli`, which production does not hold, and the datastreams that differ by decision. Accepted when known deviations stand in `gams-objects.toml` and no longer count as errors (proposal, agent, 2026-12-28). The state of 2026-10-13, during the operator's re-ingest:

- The operator set the `TORDF` references of `o:szd.werke`, `o:szd.lebensdokumente`, `o:szd.standorte`, `o:szd.bibliothek` and `o:szd.lebenskalender` from the retired host glossa to `https://gams.uni-graz.at/szd/szd-TORDF.xsl` and re-ingested indexes, holdings and theme pages. The RDF of works, personal documents, organisation, locations, work index, biography, Aufsatzablage and all theme pages matches the local build. The library RDF and the indexes were refreshed afterwards. The Konvolute whose `TEI_SOURCE` still predates the data repository stay as they are for now, by operator decision of 2026-10-13. By the same decision `STARTSEITE` and `ABOUT` of `context:szd` are not replaced from the data repository, so `check-instance.py` keeps listing them. `MISCELLANEOUS` and the `ONTOLOGY` of `o:szd.glossar` are ingested since 2026-12-29. This `ONTOLOGY` is the former version with two swapped English definitions corrected. It lacks the concept `DatumEvidenz` of `data/Glossary/szd-Glossary.xml`, so `check-instance.py` keeps listing the glossary. The data repository version of `STARTSEITE` would also add a `figure` with `STARTBILD` to the rendered text. The production versions of both still declared CC BY-NC-SA 4.0 on 2026-10-09 ([project](project.md#7-licences)).
- `o:szd.werkindex`, `o:szd.personen` and `o:szd.standorte` reference their include files `szd-Werkliste.xsl`, `szd-Personenliste.xsl` and `szd-Standortliste.xsl`. They serve the current output since the operator's update after 2026-10-09, but GAMS apparently caches a transformation by its top-level file, see [deployment-architecture](deployment-architecture.md#stylesheet-references). The operator sets the three `STYLESHEET` references to `https://gams.uni-graz.at/szd/szd-Index.xsl`, and afterwards the four include files can be deleted.
- Several `STYLESHEET` references use `http://gams.uni-graz.at/szd/` and work through a redirect. The target is `https`.
- `o:szd.korrespondenzen.berger-gisela`, `o:szd.korrespondenzen.ferencak-mirko-m.`, `o:szd.korrespondenzen.oppeln-bronikowski-friedrich` and `o:szd.collection.1` exist only in production and are superseded. The operator deletes them. `o:szd.korrespondenzen.warren-p.-munsell` has no entry and no RDF.
- `o:szd.nli` exists only on staging and has no source in the data repository, although [data](data.md) and the object manifest list it.
- A refresh of a TEI file whose graphic is referenced with `file:///img/…` uploads the image as a datastream and rewrites the reference. For theme page 8 on 2026-10-09 this step failed with "Invalid byte 2 of 3-byte UTF-8 sequence" while it succeeded for theme pages 2 to 7 on 2026-10-13, so the cause is not the encoding of the file. Referencing the existing datastream (`info:fedora/<PID>`) avoided it.

### Browser review of the release of 2026-09-24

The release of 2026-09-24 reached production with the go-live of 2026-10-09. These details have no recorded review in a browser yet, in both languages:

- the permalink button and box of the Lebenskalender
- the glossary with jump bar, subcategory dropdowns and category search links
- the gold arrow of the introduction on theme page 1 (`o:szd.thema.1`)

The refactored frontend of 2026-12-28 was not tested in Firefox, in Safari or with a screen reader.

### Refactoring

Derived on 2026-09-29 from six read-only analyses (JavaScript, CSS, XSLT architecture, RDF and search, test harness, data repository). Phase 0, the test net, is done. The settings decided for it are in the [specification](specification.md#refactoring-settings-operator-decision-of-2026-09-29). Every step uses the scope-specific gate in [testing](testing.md#rule) and, where nothing visible may change, a snapshot comparison against the commit before it.

Phases 1, 2 and 4 are done ([2026-09-28 to 2026-10-21](journal.md#2026-09-28-to-2026-10-21-integriert-refactoring-phases-0-and-4-and-part-of-phase-1), [2026-12-28](journal.md#2026-12-28-integriert-refactoring-of-the-presentation-layer)). NFC normalisation of the sources remains an [operator question](#data-questions).

#### Phase 3, dependency removal

The order is fixed. Every step keeps the [global functions](rendering-architecture.md#global-functions) and passes the harness as [testing](testing.md#rule) requires.

1. JavaScript. Own disclosure and dropdown handling, a `dialog` lightbox instead of fancybox, with unchanged class names. The search form and the data basket work without jQuery since 2026-12-28. `js/jszip.js` stays for the IIIF download.
2. The Bootstrap CSS. Dead rules and duplicates are gone and colours stand in tokens since 2026-12-28. An own reset, layout, utilities and components layer replaces the import, verified by computed styles at several widths. The computed-style comparison used in September, the script `css-equivalence.cjs` kept untracked under `local-test-build/build/` of a working copy, becomes a test under `local-test-build/test/` with Playwright as development dependency. Breakpoints are unified as a deliberate visible change.
3. The icons, an SVG sprite with an `icon` template.

### Known findings without a planned fix

- The catalogue lists in `szd-entry.xsl` sort names and titles with `lang="ger"`, which is no valid language code ([testing](testing.md#cross-check-with-the-java-processor)).
- The search data lose the number of a voucher copy or collection stamp where the source also has a remark on it, for example 146 in the first book with `szdg:Hausexemplar`. `szd-TORDF.xsl` writes the remark in place of `idno` (seen on 2026-12-29 by an LLM agent and in the built RDF).
- `szd:category` links manuscripts to genres such as `Work`, `Diary` and `Worknote` that the glossary does not define, and biographies to `Biography`, which means the life calendar there. The further places where a term says something else than its name are listed in [ontology](ontology.md#deviations-of-the-search-data).
- The open findings in [rdf-mapping](rdf-mapping.md#open-findings) need a golden comparison and a renewed ingest each.
- Thirteen jump targets of the correspondence index have no section in the gallery, because the index and the facsimile metadata write the name differently (`altmann-manfred`, `kahn-martha`, `podbielski` and `podbieliki`, `galatti-r.` with a full stop and others). `local-test-build/test/stack-link.smoke.mjs` lists them, and the names have to be aligned in the metadata.
- The facsimile metadata of `context:szd.facsimiles.korrespondenzen` hold a date `02-29.1931` (SZ-SAM/B7.14), a shelfmark `Z-AP2/W-H122a` and recipients in reversed order where a piece has several.
- Bootstrap sets a minimum width of 992 px for print, so pages print scaled down. Lifting it gives larger text and about twice as many pages.
- The findings in the [search renderer](search-architecture.md#open-findings-in-the-renderer) and the [assessment of the queries](search-architecture.md#assessment-of-the-queries) wait on the operator question on the search queries.

## Operator questions

### Data questions

- Return path. No document says how a faulty ingest is undone. Should the served `TEI_SOURCE`, `RDF` or METS be saved before it is overwritten (question, agent review, 2026-12-28)?
- Identifiers of the glossary. Concepts such as `szdg:DatumEvidenz` and the terms `szd:glossar` and `szd:objecttyp` keep German-derived identifiers, because they belong to the live vocabulary. Rename them together with the glossary and the presentation layer, or keep them?
- Einheitssachtitel. The former repository rules required `title[@type="Einheitssachtitel"]` in German and English, while the renderer groups a language-neutral one correctly in both languages ([collections](collections.md#rendering-contract-grouped-lists)). Is the bilingual form an editorial obligation?
- Rights. Every TEI header states CC BY 4.0 in `availability`, while the [README](../README.md#licence) says the rights of the archival research data remain with the archive. Which statement applies for the archive data? The operator decision of 2026-10-09 publishes all content of the portal, data and texts, under CC BY 4.0 ([specification](specification.md#licences)).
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

  The ODD also has to allow the provenance of accepted agent proposals (handed over on 2026-10-31 from szd-teiCrafter, ADR-016 and `knowledge/annotation.md`). The editor writes them with `@resp="#resp-agent-annotation #resp-editor-review"` on `persName`, `placeName`, `orgName` and `date` in the body and declares both roles as `respStmt` in `titleStmt`, a part of the header this repository owns. A Schematron rule should check that every `@resp` token resolves, since RELAX NG does not. References to persons are written as `#SZDPER.n` as in the holdings, places as GND and GeoNames in one `@ref`, organisations as the GND of the index entry or the SZDORG URI. These annotation rules are proposed as part of the ODD.
- Project lead. The former data-repository knowledge named the Literaturarchiv Salzburg as project lead, the former presentation-layer knowledge, following the About and Imprint datastreams, DHCraft since 2022 ([project](project.md#10-participants)). Which statement holds? This question arose from the merge of the two knowledge bases on 2026-10-28.

### Changes to instruction documents

Proposed by an agent on 2026-12-29 and not decided.

- `CLAUDE.md` calls the approval of a state by the archive an open question. Since 2026-12-28 none is asked for ([governance](governance.md#roles)).
- `CLAUDE.md` lists the checks without `check_alignment_owlrl.py` and `check_search_data.py` and speaks of search RDF of "GAMS v0.x".
- `CLAUDE.md` asks for `check-instance.py` in general, although it is needed only after an ingest or a changed reference.
- The README of gams-www still describes staging as the place for checks and names the project lead, which is an open question above.

### Presentation questions

- Uncertain identifications. The index entries whose number rests on name and period only are listed under [Person index](#person-index) and look like every other entry on the pages. Should readers see that they are uncertain, and if so in the index alone or at the letters as well?
- Konvolut direction of the correspondence gallery. Three ways are open, each analysed in [correspondence-gallery-architecture](correspondence-gallery-architecture.md#three-konvolut-levels).
  1. Couple to the curation. Extend the gallery query by the Konvolut PID per piece and group by Personen-Konvolut with titles and links from the objects. Exact and solves the postcards, but needs a GAMS change and yields roughly the person view.
  2. Keep the B view and split the postcards by sender. Local to gams-www, but coarser than the curation for the collective B shelfmarks.
  3. Drop the switch, since the person view with its stack links already leads to the Konvolute.
- Collapse threshold and person jump navigation. How should the collapsing of gallery groups beyond eight cards interact with the person-based jump navigation in the header, whose targets may lie in a collapsed part?
- Timeline. The integrated timeline is switched off since 2026-10-09. Under which condition is it published?
- Autographs without author. `szd-Autographen.xsl` renders a section `#withoutAuthor`, but the jump bar omits the link "o.V." for `o:szd.autographen`. Should the autographs receive the link?
- Groups SCH and ST in the register of the Aufsatzablage. Should they stay groups of their own?
- English title of the work index. Menu "Index" and menu "Estate" both show "Works" for two different pages. Should the work index become "Index of Works" in menu, heading and page title?
- Search queries. Does "the queries stay unchanged" of 2026-09-23 mean the datastreams running in production or the templates in [gams/query/](../gams/query/README.md), formerly `query/` of gams-www?
- RDF model questions, collected for one pass: `szd:Enclosur`, the category mapping against the actual values, every correspondence piece fixed to `SZDSTA.1`, the base of `connectedWithDocument`, date typing of birth and death, the Wikidata block, `partyInvolved` on autographs. The full list of open findings is in [rdf-mapping](rdf-mapping.md#open-findings).

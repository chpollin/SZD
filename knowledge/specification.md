---
title: Specification
project:
  name: Stefan Zweig Digital
  repository: https://github.com/chpollin/SZD  # the served files it describes are in https://zimlab.uni-graz.at/gams/projects/szd/gams-www
method:
  name: Promptotyping
  url: https://dhcraft.org/Promptotyping/
status: complete
language: en
created: 2026-10-09
updated: 2026-12-27
authors: [Christopher Pollin]
generated-with: Claude Code (Claude Opus 5.5)
related: [project, architecture, rendering-architecture, governance, plan, journal]
---

# Specification

What the presentation layer of Stefan Zweig Digital has to do, under which constraints, and which standing decisions govern it. Stylesheets, scripts, styles and assets named in code formatting without a link lie in gams-www (https://zimlab.uni-graz.at/gams/projects/szd/gams-www). A decision keeps its date where the date is the ground of the rule. Its provenance is recorded in the [journal](journal.md), open decisions stand in the [plan](plan.md#operator-questions). The scholarly needs the site answers stand under [Epics and user stories](#epics-and-user-stories). Their statement on what the site does today is checked again with every release of gams-www.

## Functional scope

The site offers, in German and English:

- a catalogue view per holding, works and personal documents grouped by category, the Aufsatzablage, autographs and Zweig's library, each with a view switch between arrangements, a sticky header with jump navigation, and per entry a permalink, a citation, a PDF and a data basket button
- the correspondence index and one page per Personen-Konvolut
- the indexes of persons, repositories, organisations and works, whose entries link to the matching search
- the content search over full text, persons and organisations, repositories, glossary categories and works
- facsimile galleries with IIIF thumbnails, the Mirador viewer and a ZIP download of the images of an object
- the Lebenskalender as vertical biography
- the Klawiter bibliography with a page of its own, also covered by the full-text search
- curated theme pages and the SKOS glossary
- the data basket, a bookmark list kept in the browser with export
- start page, About, Imprint and the news page "Aktuelles" from the datastreams of `context:szd`

Where each of these is rendered is listed in [rendering-architecture](rendering-architecture.md#page-types).

## Epics and user stories

The stories were written by an agent on 2026-12-25 from the aim and the collections of the project ([project](project.md#aim)), the competency questions of the [ontology](ontology.md#10-competency-questions), the feedback of the archive staff and the known defects of the data. No researcher has confirmed a wording. No occasion for their adoption is documented, unless a story names one.

"Today" describes gams-www at the local `develop` (`041254c`) on 2026-12-25, established by reading stylesheets, scripts and the documents of this knowledge base. No page was opened in production and no test was run for it. Where the [pending frontend release](plan.md#pending-frontend-release) changes the answer, the story says so on the word of the plan.

The kinds of researcher follow from the holdings and from the audience named in the About text, which addresses people interested in literature and its scholarship ([context fixture](../local-test-build/fixtures/)). No document of this repository records a named research project that uses the site.

Researcher on Zweig's works. This scholar follows how a text came about and compares manuscripts, typescripts, notebooks and proofs that exile and dispersal have spread over several institutions. Evidence: [the estate](project.md#the-estate-of-stefan-zweig), competency questions 2, 4, 5 and 8.

Researcher on correspondence and biography. This scholar reconstructs relationships and phases of life from letters, diaries and personal documents. Evidence: [correspondence](collections.md#correspondence-szdkor), competency questions 10 to 12.

Researcher on Zweig as reader and collector. This scholar works on the reconstructed library and the autograph collection and asks where a piece came from and where it went. Evidence: [collections](project.md#2-collections), competency question 3.

### What survives of a work

The question is which witnesses of a work exist and what they show of its genesis. The site describes the witnesses and shows their images. The text of the witnesses belongs to the digital edition.

#### US-01 The witnesses of one work

*As a researcher on Zweig's works, I want to see all recorded manuscripts, typescripts, notebooks and proofs of one work across the holding institutions, so that I know which material a study of its genesis has to consider.*

Acceptance criterion: starting from the work index, the researcher finds every catalogue entry linked to the work, each with kind of material, holding institution and shelfmark.

Status: proposal (agent), 2026-12-25. Occasion open.

Today: met for witnesses linked to the work index. Each entry of the index leads to the work search (`szd-Index.xsl`, template `WorkSearch` in `szd-Templates.xsl`). A witness without this link is not found that way.

Derivation:
- [Functional scope](#functional-scope), work index and content search
- Competency questions 2 and 5

#### US-02 A witness in the image

*As a researcher on Zweig's works, I want to examine a witness page by page in the image and learn when no image exists, so that I can check the description and know when I have to travel to the archive.*

Acceptance criterion: for any witness the researcher either opens its images or reads on its entry that none are available.

Status: proposal (agent), 2026-12-25. Occasion open.

Today: partly. An entry with facsimile leads to the viewer (`szd-Werke.xsl`, `szd-Templates.xsl`). An entry without one shows no symbol and says nothing about the reason.

Derivation:
- [Functional scope](#functional-scope), facsimile galleries

#### US-03 The order of the witnesses in time

*As a researcher on Zweig's works, I want to see the witnesses of a work in the order in which they came about, so that I can place revisions and phases of work.*

Acceptance criterion: for a work with several witnesses the researcher sees them in order of their dates, and undated ones are named as undated.

Status: proposal (agent), 2026-12-25. Occasion open.

Today: partly. The works can be arranged by year, but most of them have no date of origin in the data ([dates](data-quality.md#dates)). The search result of a work is not ordered by date (`szd-Suche.xsl`).

Derivation:
- [Visible design](#visible-design-2026-09-11-with-later-changes), switch between category and year
- Competency question 8

### Who wrote to whom

The question is with whom Zweig exchanged letters, when and about what the archive holds. Direction, partner and date of a letter come from a catalogue with known import errors ([data-quality](data-quality.md#import-errors-in-the-konvolut-records)).

#### US-04 The exchange with one partner

*As a researcher on correspondence, I want to read the surviving letters between Zweig and one partner in the order of their dates and in both directions, so that I can follow the relationship and see its gaps.*

Acceptance criterion: for one partner the researcher finds all catalogued pieces on one page in sequence, each with direction, date and shelfmark, and no piece twice.

Status: proposal (agent), 2026-12-25. Occasion open.

Today: partly. The page of a Personen-Konvolut sorts the pieces by date and puts undated ones last (`szd-Konvolut.xsl`). Some partners have two objects with the same letters, and some Konvolute are linked from no index entry ([unlinked and duplicate Konvolute](data-quality.md#unlinked-and-duplicate-konvolute)).

Derivation:
- [Functional scope](#functional-scope), one page per Personen-Konvolut
- Competency question 11

#### US-05 Letters found through the person

*As a researcher on correspondence, I want to find the letters of a person without knowing how the archive has bundled them, so that the history of the holding does not decide what I find.*

Acceptance criterion: a researcher who knows only the name reaches all letters by and to that person, whatever shelfmarks they have.

Status: requested in substance by the archive staff in June 2026, who said that the holding prefix of a shelfmark is no ordering category for users ([Grouping and Konvolute](#grouping-and-konvolute)). Wording proposal (agent), 2026-12-25, occasion open.

Today: partly. The gallery has a view by person (`szd-Facsimiles.xsl`), and the person search gathers letters from all Konvolute. A piece without a linked partner stands under "Without correspondent" or is missing from the search.

Derivation:
- [Grouping and Konvolute](#grouping-and-konvolute)
- [Persons and organisations on the pages](#persons-and-organisations-on-the-pages), organisations as correspondents

#### US-06 Letters between others

*As a researcher on correspondence, I want to recognise whether a letter is by Zweig, to him or between other people, so that I do not attribute to him what a publisher or a relative wrote.*

Acceptance criterion: on five letters of different direction the researcher names sender and recipient from the page alone, and each agrees with the image.

Status: proposal (agent), 2026-12-25. Occasion: the operator's decision with the [pending frontend release](plan.md#pending-frontend-release).

Today: partly. The stylesheets of `develop` distinguish letters by Zweig and to him (`szd-Korrespondenzen.xsl`). Letters between third parties are not recognisable as such, because their value is neither in the data nor known to the stylesheets, and some records without a direction show "unbekannt" as sender ([plan](plan.md#konvolute)). According to the plan the branch `frontend-final` shows all three cases once the data are ingested.

Derivation:
- Requirements on sender and direction in [Persons and organisations on the pages](#persons-and-organisations-on-the-pages)

### What Zweig read and collected

The question is where the books and autographs came from and what their marks say about reading, ownership and loss. Both holdings are catalogued almost entirely without images, so the description has to answer it.

#### US-07 Books with the same mark

*As a researcher on Zweig as reader and collector, I want to find all books of his library with the same provenance feature, so that I can reconstruct groups of books and the way they went.*

Acceptance criterion: from one book with a stamp, a bookplate or a dedication the researcher learns what the feature means and reaches the other books that have it.

Status: proposal (agent), 2026-12-25. Occasion open.

Today: met. The feature on the entry leads to its definition in the glossary (`szd-Templates.xsl`), and the glossary leads to the category search (`szd-Glossar.xsl`).

Derivation:
- [Functional scope](#functional-scope), glossary and search for its categories
- Competency question 3

#### US-08 The way of an autograph

*As a researcher on Zweig as reader and collector, I want to read when Zweig acquired an autograph, from whom, and where it is held today, so that I can describe how the collection grew and was dispersed.*

Acceptance criterion: for one autograph the researcher reads acquisition, provenance and present location or learns that nothing is recorded, and can view the acquisitions of one year together.

Status: proposal (agent), 2026-12-25. Occasion open.

Today: partly. The entry prints what is recorded, and the autographs can be arranged by year of acquisition (`MetadataProvenance` and `MetadataAcquisition` in `szd-Templates.xsl`, `szd-Autographen.xsl`). An entry without a record of provenance leaves the line out, and the search does not know the provenance of autographs ([open findings](rdf-mapping.md#open-findings)).

Derivation:
- [Visible design](#visible-design-2026-09-11-with-later-changes), year view of the autographs
- Competency question 3

### Life and estate together

The question is how letters, documents, readings and works belong to one life. The holdings are described separately, and only persons, works and dates connect them.

#### US-09 One person in all holdings

*As a researcher on biography, I want to find a person in every holding, as correspondent, author, dedicator or subject, so that I can judge the relationship from more than the letters.*

Acceptance criterion: from one entry of the person index the researcher reaches all linked mentions in works, letters, library, autographs and personal documents, and a form of the name used at the time also leads to the person.

Status: proposal (agent), 2026-12-25. Occasion open.

Today: partly. The person search covers all holdings (`szd-Index.xsl`, `szd-Suche.xsl`). Persons without a link in the data are missing ([person index](plan.md#person-index)), and name variants do not reach the full text of the holdings ([open findings](rdf-mapping.md#open-findings)).

Derivation:
- [Functional scope](#functional-scope), search for persons and organisations
- [Theme pages and search](#theme-pages-and-search)

#### US-10 Sources beside the events of a life

*As a researcher on biography, I want to see which letters, documents and acquisitions date from the time of an event in Zweig's life, so that I can check the event against sources and find material for a period.*

Acceptance criterion: for one year the researcher sees the events of the Lebenskalender together with the dated pieces of the estate and opens a piece from there.

Status: proposal (agent), 2026-12-25. Occasion: the partner review of the timeline ([delivery state](lebenskalender-lanes.md#delivery-state)).

Today: not met on the site. The view exists in the code and is switched off (`timelineView` in `szd-static.xsl`). The public Lebenskalender shows the events as biography.

Derivation:
- [Lebenskalender](#lebenskalender)
- Competency questions 10 and 12

### What can be relied on and cited

The question is how certain a statement of the catalogue is and how it enters scholarly work.

#### US-11 A lasting reference to one piece

*As a researcher who publishes on Zweig, I want to cite one piece with its holding institution, shelfmark and a lasting address, so that readers reach the same piece.*

Acceptance criterion: the suggested citation of an entry names author, title, institution and shelfmark, and its address opens the page at this entry.

Status: proposal (agent), 2026-12-25. Occasion open.

Today: met for catalogue entries (template `getFooter` in `szd-Templates.xsl`). Pairs of objects for one partner still have two addresses for the same letter, see US-04.

Derivation:
- [Constraints](#constraints), permalinks on the public domain
- [Functional scope](#functional-scope), permalink and citation per entry

#### US-12 Certain and inferred statements

*As a researcher who publishes on Zweig, I want to see which date, place or person the catalogue has inferred, so that I do not present a conjecture as a finding.*

Acceptance criterion: on an entry with an inferred date and on one with an uncertain person the researcher names, from the page alone, which statement is inferred.

Status: proposal (agent), 2026-12-25. Occasion: the open question in [presentation questions](plan.md#presentation-questions).

Today: partly. The pages of the Konvolute mark assigned dates and deduced places (`FillbiblFull_SZDKOR-Konvolut` in `szd-Templates.xsl`). Identifications that rest on name and period only look like every other person.

Derivation:
- [Persons and organisations on the pages](#persons-and-organisations-on-the-pages), uncertain identifications
- Competency question 17

#### US-13 A selection for one's own work

*As a researcher preparing a visit to an archive or a study, I want to gather pieces from several holdings and take the list along with institution and shelfmark, so that I can order the originals and continue in my own tools.*

Acceptance criterion: the researcher gathers one piece each from works, letters and library and opens a table in which every row names title, institution, shelfmark and address.

Status: proposal (agent), 2026-12-25. Occasion open.

Today: partly. The data basket exports a table with these columns (`js/databasket.js`). According to the plan some fields are completed only by the pending frontend release, and the table holds no date.

Derivation:
- [Functional scope](#functional-scope), data basket with export
- Requirement on the data basket in [Persons and organisations on the pages](#persons-and-organisations-on-the-pages)

### Stories that stand elsewhere

The following needs belong to neighbouring projects and are not repeated here. Each is named by repository, file and identifier.

| Need | Place |
|---|---|
| read transcription and image side by side, distinguish layers of correction, recognise uncertain passages and the state of review | `szd-digital-edition`, `knowledge/specification.md`, 1.1 to 1.4 |
| search the text of the transcriptions and follow persons, places and organisations into it | `szd-digital-edition`, `knowledge/specification.md`, 2.2 and 2.3 |
| reach the archival description on this site from the edition | `szd-digital-edition`, `knowledge/specification.md`, 2.4 |
| proofread and release a transcription | `szd-htr-ocr-pipeline`, `knowledge/specification.md`, "Transkription gegenlesen und freigeben" (no identifier) |
| find translations, cite an edition, follow the reception | `klawiter-rescue`, `knowledge/specification.md`, T1, T2 and T11 |
| reach the printed editions of a work from the work index | `klawiter-rescue`, `knowledge/specification.md`, T16 |
| find contributions in the Klawiter bibliography under the name of their author | `klawiter-rescue`, `knowledge/specification.md`, R18, and the proposal under [Estate ontology](#estate-ontology-and-live-rdf-projection-distilled-2026-12-24) |

The other proposals under [Estate ontology](#estate-ontology-and-live-rdf-projection-distilled-2026-12-24) concern maintenance, reuse of the ontology and its documentation site. They stay in their section, because no research question on the estate depends on them directly.

## Constraints

- The layer runs inside GAMS. Page stylesheets are XSLT 2.0 run by the Saxon of the GAMS Cocoon pipeline, and the project scripts are served without a build step.
- GAMS accepts only the query parameters `locale` and `mode` on a TEI or context page and answers further parameters with HTTP 404. Client-side state such as filters lives in the URL fragment.
- Every page exists in German and English. `$locale` is passed through every template, every link carries `locale`, and TEI content is chosen by `@xml:lang`.
- Asset and navigation URLs are host-relative, so that staging pages load staging assets and link to staging objects. Permalinks point to the public domain, `https://stefanzweig.digital/{PID}#{xml:id}`.
- Global JavaScript functions that the generated HTML calls keep their names and signatures. The list is in [rendering-architecture](rendering-architecture.md#global-functions).
- No new third-party library and no CSS framework enter the code. The existing ones are removed in the order of the [plan](plan.md#phase-3-dependency-removal).
- Search links are built only through `fn:query-href` and the search helpers of `szd-Templates.xsl`.
- The facsimile metadata in GAMS stay untouched. The frontend compensates for their inconsistencies (session with the archive, 2026-09-10).
- A refactoring meant to change nothing visible is accepted only with byte-identical output before and after, as [testing](testing.md#refactoring-without-change-in-behaviour) describes.

## Frontend principles

These principles of the frontend overhaul of September 2026 apply to every change of HTML, CSS and JavaScript.

- A change does exactly what its finding or requirement describes. A default view that is not meant to change stays byte-identical in the harness, otherwise the commit names the deviation.
- CSS uses cascade layers, with the old rules in `@layer legacy`, tokens as custom properties in `css/tokens.css`, logical properties wherever a rule is touched and `@supports` for features outside the browser baseline. Existing colour values are taken over and not redefined.
- The generated HTML may call global functions through event delegation instead of inline attributes.
- Every change extends the harness tests by the check that would have failed before it, for instance focusability, duplicate ids, heading order or loaded assets.
- Keyboard use, visible focus, landmark and heading structure and the tab semantics of switches are checked with every change.

## Decisions

### Grouping and Konvolute

- The holding prefix before `/` of a shelfmark records provenance only and is no ordering category for users. The Konvolut mode of the correspondence gallery groups by B shelfmark (feedback of the archive staff, June 2026).
- Groups of the correspondence gallery with more than eight cards collapse behind a "show all" button (session with the archive, 2026-09-10).
- The stack link of a person heading in the gallery comes from the explicit `konvolut` reference of the correspondence index, and an ambiguous or missing assignment produces no link (2026-09-11).
- The direction of the Konvolut grouping is open, see [plan](plan.md#operator-questions).

### Visible design (2026-09-11, with later changes)

- The focus ring is two pixels of wine red at a small offset, shown only on `:focus-visible`.
- One form of view switch serves gallery, lists, indexes and density switches, text tabs with a gold underline under the title. The jump navigation below the tabs wraps onto further lines.
- On phones the entry buttons show an icon without visible text, with `aria-label` and a target area of 44 pixels.
- Large lists keep every entry in the DOM. The catalogue lists render completely, because skipping their group layout moved the first letter jump under the fixed header in the tested browser.
- The placeholder buttons of the letter edition are removed.
- Works keep the switch between category and year, library and autographs have their own year views, and the work index stays alphabetical because its data carry no reliable year or category.
- The English card date of the galleries uses month names.
- The menu item of `mode=miscellaneous` reads "Aktuelles", in English "News". The mode identifier stays `miscellaneous`.
- Text uses the brand gold `#c3a461` itself, although it stays below the WCAG AA contrast of 4.5:1 on white (operator decision of 2026-09-23, recorded in `css/tokens.css`).

### Indexes and sorting

- Index letter groups and order follow German library filing (DIN 5007-1). Letters with diacritics file under their base letter, ß as ss, Æ and Œ as AE and OE (operator decision of 2026-09-28).

### Persons and organisations on the pages

These requirements were derived from the corrections of December 2026 (proposal, agent, 2026-12-24). They are met by the state described under [Pending frontend release](plan.md#pending-frontend-release), and the operator decides on them with its release.

- A reader sees every person the data name. A person without exactly one index entry appears as plain text without a link. Acceptance: a library entry whose editor has no index entry shows the name, and no link leads to an empty search.
- An organisation that wrote or received a letter appears in the correspondence index as a person does. Acceptance: a firm that only received letters has a heading of its own.
- An entry stored in the data basket names sender, recipient, repository and shelfmark as its page does, whichever page it was stored from. Acceptance: the same piece stored from the search and from its catalogue page shows the same repository.
- A letter page names the sender and the recipient the record names, whatever `correspDesc/@type` says or lacks. Acceptance: `SZDKOR.david-h.1`, a record without `@type`, shows its sender and not "unbekannt".
- A reader sees whether a letter is by Zweig, to him or between third parties, and no page presents a letter between others as one to Zweig. Acceptance: the arrow of a letter between third parties reads "zwischen Dritten", in English likewise, once the data carry `thirdParty` ([plan](plan.md#konvolute)).
- Identifications that rest on name and period only are not marked on the pages. Whether readers should see this uncertainty is open in the [plan](plan.md#presentation-questions).

### Theme pages and search

- A person on a theme page counts for the person search with or without `@type="person"` on its `name` (operator decision of 2026-09-23).
- The SPARQL query structure of the search stays unchanged, because no SPARQL endpoint exists against which a rewrite could be tested (operator decision of 2026-09-23), apart from adding `FROM` graphs and extending `?d` with `szd:dateOfPublication` in `fulltext_search.sparql`. Which version this decision covers is an open question in the [plan](plan.md#operator-questions).

### Estate ontology and live RDF projection (distilled 2026-12-24)

Two distinct semantic artefacts share the namespace `https://gams.uni-graz.at/o:szd.ontology#` and must not be conflated in specifications or checks:

1. The formal OWL 2 DL estate ontology (`nachlass:` in `ontology/nachlass-ontology.ttl`, `szdo:` in `ontology/szd-ontology.ttl` and the assertion module `grounds:` in `ontology/grounds.ttl`), aligned with RiC-O 1.1, IFLA LRMer and CIDOC CRM 7.1.3, and validated by `ontology/validate.py` ([ontology](ontology.md#14-validation)).
2. The live GAMS v0.x search projection emitted by `szd-TORDF.xsl` for Blazegraph and the five SPARQL queries ([rdf-mapping](rdf-mapping.md)), which retains legacy wrapper nodes, deprecated Part 10 predicates, literal `szd:pubPlace`/`szd:publisher`, literal `szd:language` fallbacks for uncoded codes (`sh`) and `xsd:gYear` on `szd:dateOfPublication` until a coordinated GAMS migration.

The following requirements were distilled from the 2026-12-24 ontology audit and `curate review` (proposals, agent, 2026-12-24; open for operator adoption):

- **Klawiter author-page searchability**: As a researcher searching Stefan Zweig Digital for a person whose Klawiter entries live on an author page, I want their contributions to be indexed under their name, so that `<author ref="#SZDKLA.<page>.person"/>` references to `<standOff>/<listPerson>` do not disappear from `szd:author` and `gams:textualContent`. Acceptance: `szd-TORDF.xsl` resolves `#SZDKLA.<page>.person` into a typed `szd:author` blank node and full-text tokens, and `klawiter-rescue`'s `szd_preflight.py` verifies author-page names across the corpus.
- **Projection-aware RDF validation**: As a maintainer changing `szd-ontology.ttl` or `szd-TORDF.xsl`, I want real `local-test-build/build-rdf.mjs` outputs (including `o:szd.klawiter`) checked against an explicit GAMS projection SHACL profile beside the strict OWL 2 DL ontology check, so silent divergence between the formal ontology and the live search graph is caught immediately. Acceptance: an executable check flags any newly introduced undeclared class or property-kind mismatch on real TORDF output.
- **Standalone reusability of `nachlass:`**: As an external estate project reusing `https://w3id.org/nachlass#`, I want `nachlass-ontology.ttl` to validate independently of SZD with domain-neutral property names (resolving the `nachlass:isManifestationOf` naming clash with LRM before v1.0.0). Acceptance: a standalone `validate.py` mode passes on a non-SZD estate fixture.
- **Documentation site and static-page parity**: As a reader opening `https://chpollin.github.io/SZD/`, I want the landing, project, downloads, graph and ontology reference pages to report the same ontology version, live PIDs (`o:szd.aufsatzablage`), licence and deterministic JSON-LD serialisation as the Turtle sources. Acceptance: zero stale `v1.2.0`/`o:szd.essays` links, all active and deprecated ontology terms rendered consistently, and byte-stable JSON-LD across CI runs.

### Lebenskalender

- The multi-holding timeline (Zeitleiste) at `mode=timeline` is not published. Since 2026-10-09 the variable `timelineView` in `szd-static.xsl` is `false()`, every mode of the Lebenskalender renders the vertical view, and the menu links the biography without a timeline entry. Setting the variable to `$mode = ('timeline', 'fancy')` enables the view again.

### Letter edition

- `szd-Briefedition.xsl` with the object `o:szd.SZDBRI.1` stays as the prototype of a full-text letter edition. The missing branch in the RDF transformation is no reason to remove it (operator decision of 2026-09-29).

### Refactoring settings (operator decision of 2026-09-29)

- The test stub imports the real `szd-Templates.xsl`, and full-page builds replace the stub world over time.
- Versioned test data are the data repository commit and the few GAMS inputs, never rendered pages.
- Playwright becomes a development dependency for the computed-style comparison of the CSS stage.
- The start page carousel loses its autoplay (WCAG 2.2.2) and becomes a strip with visible previous and next controls.
- The letter edition keeps a conditional jQuery and Bootstrap include, every other page loses both.
- Icons become an SVG sprite with the paths of the current Font Awesome glyphs, credited under CC BY 4.0.
- The invisible Glyphicon remnants in the glossary and at one mail link are removed.

### Licences

- All content of the portal, data and texts, is published under CC BY 4.0, and the code of gams-www under MIT (operator decision of 2026-10-09). The ontology is published under CC BY 4.0 as well (operator decision of 2026-12-27).

### Documentation

- All documentation of gams-www is English, as is this knowledge base, with German project terms defined in the [glossary](INDEX.md#glossary) (2026-09-24).
- Development of gams-www runs on `develop`, and `main` carries the published state (2026-10-09), see [deployment-architecture](deployment-architecture.md#release-flow).
- Commit messages of gams-www are English (2026-10-09), following the global rule of the repository owner. Earlier commits are German.

---
title: Journal
project:
  name: Stefan Zweig Digital
  repository: https://github.com/chpollin/SZD
method:
  name: Promptotyping
  url: https://dhcraft.org/Promptotyping/
status: active
language: en
created: 2026-09-18
updated: 2026-12-29
authors: [Christopher Pollin]
generated-with: Claude Code (Claude Opus 5.5)
related: [plan, specification]
---

# Journal

The provenance of the knowledge base of both repositories, newest first. Each entry records one coherent transition or one substantive session, with what changed, what was decided and what stayed open at the time, and where the result now stands. Current state lives in the documents listed in the [index](INDEX.md), open work in the [plan](plan.md).

The entries come in two forms, kept in one chronological order since the merge of 2026-10-28.

- Entries of the presentation layer, written in gams-www until 2026-10-28, follow the Promptotyping convention. Their heading carries the entry type, `integriert` for integrated knowledge, `verworfen` for a rejected point, `korrigiert` for a correction and `verdichtet` for a compaction of this journal, and their body names source, target and result. The Git history of gams-www keeps every earlier wording of these entries and of the presentation-layer knowledge up to the merge.
- Entries of the data repository are work-diary entries, one per substantive session, whose heading carries the date after a comma and whose body is labelled Changed, Decided, Checked, Found, Integrated and Open. The entries up to the organisation places of 2026-09-24 were written in German and translated on 2026-09-24, and Git keeps their wording.

## 2026-12-29 integriert next Klawiter file rebuilt, branches compared

- Source: the operator ended the pause. Earlier instructions, relayed by the coordinating session, asked for a leaner Klawiter file with links to the registers of this site and for the old branches to be cleaned up.
- Changed: `data/Klawiter/SZDKLA.xml` comes from klawiter-rescue `4d2a1ce` ([plan](plan.md#production-ingest), item 3). The folder `10-klawiter-neu` of the ingest package holds the same file, and its instructions name the website release as the first step.
- Checked: `check_data.py`, the unit and page tests and the test of the Klawiter search data with the new file. RDF built from the version of 2026-12-28 and from the new file differs only in added search text.
- Deleted: the branches `ingest-2026-12-28` (`8bebf7dc`) and `ontology-assertion-layer` (`785637c9`), both contained in `master`. The others stand with a recommendation in the [plan](plan.md#branches).
- Open: website release and ingest by the operator, the deletion of the remaining branches, the ontology and the condensing of this journal.

## 2026-12-29 integriert test of the Klawiter search data repaired, work paused

- Source: a review of klawiter-rescue by an independent LLM agent, and the operator's wish to pause all work.
- Corrected: `local-test-build/test/tordf-klawiter.smoke.mjs` demanded more than 300 entries without a publication and would have failed on the next Klawiter file. It now counts them in the file, passes on it and fails when one is missing (`83e9f3e2`).
- Not checked: the whole suite `rdf` was stopped for the pause before it had finished. Only the Klawiter test has run on the current file.
- Open: the next Klawiter file waits for its rebuild, and the ingest of the present one is paused. Branches and the ontology follow in the order of the [plan of klawiter-rescue](https://github.com/chpollin/klawiter-rescue/blob/main/knowledge/plan.md#next-steps-after-the-rebuilt-file). This journal is long, and the operator asked for it to be condensed after the facts are carried into the topic documents.

## 2026-12-28 verworfen registration at w3id.org and approval by the archive

- Source: operator decisions of 2026-12-28, passed on by the coordinating session.
- Decided: The namespaces are not registered at w3id.org, and nobody proposes it again. What goes online is the operator's decision alone, and no approval by the archive is asked for or followed up.
- Removed: `ontology/w3id/` with the redirect files and the text of the application, and the open points on both questions in the [plan](plan.md).
- Open: `nachlass:` and `grounds:` still stand under w3id.org and answer with 404. The proposal of an address of the operator's own stands in the [plan](plan.md#ontology).

## 2026-12-28 integriert next Klawiter file replaced

- Source: operator instruction of 2026-12-28 to correct the known errors of the Klawiter data and to prepare an application for the namespaces, which the entry above withdraws.
- Changed: `data/Klawiter/SZDKLA.xml` comes from klawiter-rescue `b944786` ([plan](plan.md), Production ingest, item 3).
- Corrected: The file committed a few hours earlier (`6f39dfbc`) lacked 84 identifiers that production serves. The comparison with the file in production showed it, and it was never ingested. The export of klawiter-rescue now stops in that case.
- Checked: `scripts/check_data.py`, the script tests and `pipeline/szd_preflight.py` of klawiter-rescue against `1d920a1c`.

## 2026-12-28 integriert superseded scripts, a timeline prototype and the handoff inbox removed

- Source: operator decision of 2026-12-28 after the review recorded in the entry below.
- Removed: `scripts/iiif_structure_labels/` and `prepare_iiif_repairs.py`, whose prepared files must not be ingested because viewer XML creates a new object. The METS packages of `scripts/facsimile_repair_2026_12_28/` replace them, and the cause of the defect stands in [collections](collections.md#iiif-structure-labels-in-book-sources). `scripts/generate_instances.py`, which would have overwritten the curated `ontology/sample-instances.ttl`. The prototype `local-test-build/proto/zeitleiste-lanes.*`, which the view behind the switch in gams-www had superseded. The local worktrees `SZD-ontology`, `SZD-remove` and `SZD-split`, whose branches remain.
- Changed: `knowledge/handoff.md` is gone. Its one point, the provenance of agent proposals in the project ODD, stands in the [plan](plan.md#data-questions), where incoming points now go directly.
- Kept: the two versions of `szd_pipeline.py`. The larger one repeats most of the smaller one and adds steps of its own, and only the smaller one has a guide.

## 2026-12-28 integriert staging tools removed and doubled passages merged

- Source: the operator asked what is overbuilt or redundant and to remove it. Two LLM agents read the repository for it, and the main agent checked their findings in the files.
- Removed: `scripts/staging_package/` and the staging parts of the harness, because staging is out of use. The production package builder took over the PID lists and the choice of Konvolute it had imported from there, requires `--base` and has a test of its own. A package built with `--base e1b156fa` before and after this step was identical byte for byte. After it the theme pages are chosen by `--base` as well, where a fixed list had stood.
- Changed: `rdf-staging.mjs` is `rdf-production.mjs` and fails when it compared no object or misses a named one. What `TOMETS`, `MODStoDC` and the HSSF files are for stands only in `gams/README.md`. The CSV mapping no longer describes a check script that does not exist.
- A review by an LLM agent without the reasoning of the author found, confirmed in the files: an open point about the theme pages had left the plan unsolved, four links led to places that no longer held the content, and two sentences said more about production than had been read. All are corrected.
- Checked: the frontend, RDF and script tests of [testing](testing.md), and one read of `SZDORG` from production.

## 2026-12-28 integriert permalinks and search data of the Klawiter entries

- Source: a check whether every Klawiter entry can be reached from a search hit and from its permalink.
- Found: a permalink of an entry opened the start page of the bibliography and stayed there, because only the views of the categories hold entries. The search data lacked the entries from which no publication was read.
- Changed: `szd-klawiter.xsl` and `js/klawiter.js` lead a permalink on to its entry ([rendering-architecture](rendering-architecture.md#klawiter-bibliography)), `szd-TORDF.xsl` writes the missing entries, and two tests cover both. `data/Klawiter/SZDKLA.xml` is the export of klawiter-rescue `567ecd2`.
- A review by an LLM agent without the reasoning of the author found, confirmed in the files: a Cirilo log counts an object as refreshed although its RDF failed, the plan did not name the second release of the day, and the documents named the wrong commands for the Klawiter tests. `tordf-klawiter.smoke.mjs` now also checks the titles and the absence of empty category pages. Not grounded in outside sources.
- Curated the same evening: [rdf-mapping](rdf-mapping.md#klawiter-bibliography), [search-architecture](search-architecture.md) and [testing](testing.md) described the search data and tests of the bibliography as they were before this change.
- Open: the GAMS update and the ingest of the new file ([plan](plan.md#production-ingest)).

## 2026-12-28 korrigiert knowledge curated against the project and by a fresh review

- Source: operator instruction to curate the knowledge base. A review by an LLM agent that did not know the reasoning of the authors, and a comparison with data and code by the main agent, which checked the review findings used here in the files. Nothing was grounded in outside sources, and no live page was opened.
- Corrected: two script READMEs told the operator to re-ingest viewer XML into existing facsimile objects, which creates duplicates. Staging was still described as the route in most documents. Corrections and releases of 2026-12-28 were described as pending. The search was described as working although production answers HTTP 500. Single letters were said to be found by the person search, although no query reads the Konvolute.
- Left the [plan](plan.md): the staging ingest of 2026-09-24, the staging reading of that day, the pending frontend release, phases 1, 2 and 4 of the refactoring, and the list of Klawiter errors, whose open cases stand in the journal of klawiter-rescue. Their wording is in Git before this commit. What was still open in them moved to [Production ingest](plan.md#production-ingest).
- Changed in the harness: the hygiene test compared the entries of the German and the English page only for ids of the form `SZDXXX.1`, so on Konvolut and Klawiter pages it compared nothing. It now reads ids such as `SZDKLA.3.1`.
- Changed on the website: the bibliography leaves the top navigation, where it stood beside the menu "Index" since 2026-12-19 (operator decision of 2026-12-28).
- Open: who approves a publication without staging, how a faulty ingest is undone, and the checks that report known deviations as errors, all in the [plan](plan.md#data-questions).

## 2026-12-28 integriert refactoring of the presentation layer

- Source: operator decision of 2026-12-28 to review, refactor, improve and test the whole frontend before the GAMS update, to remove dead code and to document it. Three reviews of the page templates, of CSS and JavaScript and of the RDF stylesheet preceded the work.
- Target: [rendering-architecture](rendering-architecture.md), [correspondence-gallery-architecture](correspondence-gallery-architecture.md), [search-architecture](search-architecture.md), [architecture](architecture.md), [testing](testing.md), [rdf-mapping](rdf-mapping.md), [plan](plan.md#presentation-side).
- Changed in the templates: `szd-Templates.xsl` includes modules for text functions, running text, page headers, entries and metadata lists. All lists, indexes, galleries, theme pages and the Klawiter bibliography build on them with one markup for entries. Persons, languages and jump anchors are looked up by key and once per page.
- Changed in CSS and JavaScript: unused and doubled rules and two unused font files are gone, every file says what it is for, groupings of a list are built when a reader asks for them. Klawiter has its own stylesheet and script.
- Changed for readers: pages print on A4, the page header scrolls away on small screens, the biography has one column there, the data basket is reachable on phones and reports when the browser refuses to store, copying confirms at the button, an empty search stays on the page, the memory game works with the keyboard.
- Changed in the search data: essays name their contributors, works and personal documents show their own title instead of the uniform title, letters take their date from the record alone, relations between entries point to the related entry, every enclosure is a resource of its own, and empty elements no longer give empty literals ([rdf-mapping](rdf-mapping.md)). No query reads the Konvolute, so they need no ingest for this.
- Found: thirteen jump targets of the correspondence index have no section in the gallery, because index and facsimile metadata spell the name differently. The test `stack-link.smoke.mjs` lists them.
- Checked: Saxon-HE 9.5 for Java from Cirilo renders every page of the snapshot with the same content as SaxonJS and gives the same triples for every file of the ingest package. The comparison showed that titles with an umlaut stood after Z on GAMS, which the sorts now correct ([testing](testing.md#cross-check-with-the-java-processor)). `run-all.mjs` passes for unit, pages and RDF, the two `proto` tests are skipped because their pages are built by hand. A comparison of all triples of the holdings, indexes, theme pages and Klawiter before and after shows only the corrections named above. In the browser, start page, gallery, Klawiter, search result, letter edition, biography, theme page and glossary were seen at 1280 px, library, memory game and Klawiter at 360 px, and no page type scrolls sideways there. Klawiter, biography, theme page and data basket were printed to PDF.
- Released: `develop` (`e655020`) is merged into `main` (`7f936ad`).
- Deployed: GAMS update and ingest of all TEI files on the same day, without an error in the log ([plan](plan.md#production-ingest)). The operator then found the notice of the Klawiter page too large and its rules too many, both are reduced ([rendering-architecture](rendering-architecture.md#klawiter-bibliography)).
- Open: the search on GAMS, whose fault is now located in the server. The viewer of the letter edition loads its script from GAMS and was not seen locally. Firefox, Safari and screen readers were not tested.

## 2026-12-28 integriert RDF corrections, frontend release and clean-up

- Source: operator decision of 2026-12-28 on a list of improvements, given while the first folders were already being ingested. The branch `frontend-final` came from the backup of the second machine.
- Target: [rdf-mapping](rdf-mapping.md#open-findings), [data-quality](data-quality.md#glossary), [rendering-architecture](rendering-architecture.md#collapsible-entries-and-long-registers), [plan](plan.md#production-ingest).
- Changed in gams-www: `frontend-final` joins `develop`. `szd-TORDF.xsl` writes the scribe and the repository names in the language of the source, the provenance of the autographs and the name variants of an author into the full text. Collapsible entries are announced as buttons, the summary rows of the Klawiter tree are high enough for touch, headings wrap on narrow screens, registers render only what is visible. Six library files and twelve further scripts, icons and images without use are deleted.
- Changed in the data: the blanks at the end of four `xml:id` in `meulenhoff` and `meyer-richard`, the crossed English definitions of the glossary, language and spacing errors on theme page 6.
- Found: no repository name in the present data was tagged with a wrong language, but seven repositories lost their German name. `content-visibility` on the detail lists shifted anchor targets and was therefore limited to the registers.
- Checked: the golden and smoke tests of the RDF cover the four corrections against the TEI. The unit, prototype and page tests of the website passed on the working tree of gams-www. `entity-links.smoke.mjs` expected no sender for a letter between third parties; it now reads the sender from the names, as the page template does, and passes on every catalogue page.
- Released: `develop` is merged into `main` (`55f95e9`).

## 2026-12-28 integriert production ingest package without staging

- Source: operator decisions of 2026-12-28. Staging is out of use, the Klawiter authors become searchable, missing scans and the news page are updated, the operator checks the remaining corrections himself. A reading of theme pages and news on production, one request at a time.
- Target: [plan](plan.md#production-ingest), [deployment-architecture](deployment-architecture.md#environments), [rdf-mapping](rdf-mapping.md#klawiter-bibliography), [facsimile_repair_2026_12_28](../scripts/facsimile_repair_2026_12_28/README.md).
- Changed: `thirdParty` is in the Konvolute. The images of the theme pages name their datastream on GAMS instead of a local file, as the served TEI does, so that Cirilo no longer looks for a file. Two persons of the news page without index entry are plain names, because their link led to an empty search. `szd-TORDF.xsl` in gams-www resolves the authors of the Klawiter author pages.
- Found: five viewer files beside the original scans name the PID of another object. The facsimile folders therefore take PID and page structure from the METS that GAMS serves.
- Open: the frontend release, the search fault on GAMS and the scans only the archive can supply, all in the [plan](plan.md#production-ingest).

## 2026-12-27 integriert SZDO 2.2.0, `nachlass:` 0.4.0 and `grounds:` 0.2.0

- Source: operator decision of 2026-12-27 to merge the branch `ontology-assertion-layer`, to publish the ontology under CC BY 4.0 and to choose a well-founded namespace for the assertion module.
- Target: [ontology](ontology.md), [RiC-O extension proposal](RICO-EXTENSION-PROPOSAL.md#4-namespace-of-the-assertion-module), [ontology/README.md](../ontology/README.md), [README](../README.md#licence), [specification](specification.md#licences), [plan](plan.md#ontology).
- Decided: the assertion module moves to `https://w3id.org/grounds#` with the prefix `grounds:`, because an assertion attaches to any resource with an IRI, `nla:` is in use for the National Library of Australia, and a community module should not depend on a pre-1.0 template. Status and gap kinds become concepts of the module, `nla:grounds` becomes `grounds:rationale`. The ontology is under CC BY 4.0, code and scripts stay under MIT.
- Changed: both lines had repaired SZDO 2.0.0 independently. The merge keeps the OWL 2 DL profile, the complete alignment of `szdo:` to `nachlass:` and the ABox questions of `master`, and the record, instantiation and holder model, the assertion module and SHACL without inference of the branch. Where they contradicted each other, a repository is an agent, an ensemble and a bundle are record sets, `scribalHand` belongs to a carrier, METS and IIIF documents are no instantiations, and the record types are no longer disjoint. Version numbers continue above both lines, because each had used 2.1.0 and 0.3.0 for a different state. `ontology/reconciliation.ttl` is retired in favour of `klawiter-assertions.ttl`, and the exception for `SZDPER.2321` leaves `check_data.py`.
- Evidence: `python ontology/validate.py` reports no errors and two known glossary warnings. `check_alignment_owlrl.py --fetch` finds no contradiction with the full RiC-O 1.1, LRMer and CIDOC CRM 7.1.3 vocabularies. `check_data.py` and `pytest scripts` pass.
- Open: the w3id.org redirects are not registered, and the remaining work stands in the [plan](plan.md#ontology). The entries of 2026-12-11 and 2026-12-12 below come from the branch and name its version numbers and the prefix `nla:`, none of which were published.

## 2026-12-25 integriert epics and user stories of the site

- Source: operator instruction of 2026-12-25 that the specification of every project holds epics and user stories in the sense of Scholar-Centred Design. The content comes from the aim and collections of the project, the competency questions of the ontology, the feedback of the archive staff and the known data defects. The specifications of `szd-digital-edition`, `szd-htr-ocr-pipeline` and `klawiter-rescue` were read, and needs already described there are linked.
- Target: [specification](specification.md#epics-and-user-stories), existing requirements unchanged.
- Result: three kinds of researcher, five research questions and their stories, each with an acceptance criterion and a statement on what the site does today. Not met are sources beside the events of a life (US-10), whose view is switched off. Letters between third parties (US-06) wait for the pending frontend release.
- Open: every wording is an agent's proposal, no researcher has confirmed one. The statements on the present state rest on reading gams-www at the local `develop` (`041254c`), no page was opened and no test was run.

## 2026-12-24 integriert session handoff for estate ontology, Klawiter delivery and curation (`handoff`)

- Source: operator invocation of `/promptotyping curate and distil and handoff` closing the 2026-12-24 Klawiter delivery, OWL 2 DL estate ontology remediation (`nachlass:` v0.3.0, `szdo:` v2.1.0), `curate` and `distill` session.
- Target: [journal](journal.md), with all open technical work and operator questions consolidated in [plan](plan.md) and cross-repository inbox in the handoff document.
- State at handoff: `SZD` `master` pushed through `55693518` (including the parallel session's `8515c4c9` `set_direction.py` fixes and `55693518` letter curation, which resolved the `set_direction.py` item raised by our `curate review`). Foreign unstaged deletion `D data/Issue/Masereel-Aufsatz/SZD_SZ_FM.pdf` remains untouched in the working tree. Companion `klawiter-rescue` `main` is pushed through `0f45f79`, and `ZIMLAB/gams-www` holds local unpushed `develop` commit `041254c` plus branch `frontend-final` (`9352e81`) awaiting Uni-VPN push and release.
- Evidence: `python scripts/check_data.py` exits `0` (`0` unexpected findings); `python -m pytest -q scripts` passes (`110 passed`); `python ontology/validate.py` passes (`0` errors, `2` expected non-blocking `szd-Glossary.xml` warnings, `21/21` TBox+ABox competency questions, OWL 2 DL profile + OWL 2 RL ABox closure consistent at `6,020` inferred triples); mechanical link check confirms `0` broken links across all 23 knowledge files. Not grounded against external web URLs or DOIs.
- Open: all open work and operator decisions stand in [plan](plan.md) — next immediate operator steps are pushing/releasing `gams-www` (`frontend-final` and `041254c`, after deciding on Klawiter author-page `<standOff>` resolution), running the D4 GAMS ingest and `query:szd.fulltext` update, and deciding on the proposed requirements in [specification](specification.md#estate-ontology-and-live-rdf-projection-distilled-2026-12-24), the ontology licence discrepancy (`MIT` vs `CC BY 4.0`), `ontology/reconciliation.ttl`, `scripts/generate_instances.py` and the WEMI `Book`/`Item` vs `Manifestation` domain tension.

## 2026-12-24 verdichtet direction of the letters as requirements (`curate` and `distill`)

- Source: operator invocation of `/promptotyping curate and distill`. The documents on letters were compared with all Konvolut files, the scripts and `frontend-final`, the kind of curation being against the project. The ontology was handled by another session in the two entries around this one.
- Purpose: whoever changes letter data or letter pages knows what a reader has to see, and which signs of an error prove one.
- Target: [specification](specification.md#persons-and-organisations-on-the-pages) with two proposals on sender and direction, [data-quality](data-quality.md#century-error-in-two-digit-years), [collections](collections.md#entry-title-and-date-convention-konvolut-objects), [plan](plan.md#konvolute), [testing](testing.md#data-repository-and-ontology-checks).
- Corrected: data-quality called a date after 1942 on a piece with Zweig as recipient impossible. The facsimile of `SZDKOR.cohen-betty.1` carries 27 June 1944. The writer had read "The World of Yesterday" and seems not to have known of his death (reading of an agent). The rule now holds for pieces by Zweig alone.
- Changed: `set_direction.py` finds Zweig in every form of reference, does not treat a record that names him without number as one between third parties, and writes files in one step. The gap was found by the review of the other session. On the present data the result is the same as before.
- Evidence: `test_set_direction.py`, `pytest scripts`, `ruff` and `set_direction.py --verify` pass, and the link check finds no dead link.
- Open: adoption of the proposals by the operator. The complete harness run on `9352e81` ended after this entry. All unit, page and RDF tests passed against the corrected data, which do not yet carry `thirdParty`. Two prototype tests were skipped, because their pages are built by hand. Not grounded against outside sources.

## 2026-12-24 verdichtet estate ontology boundary and RDF projection requirements (`distill`)

- Source: operator invocation of `/promptotyping curate and distill`, synthesizing the 2026-12-24 ontology remediation (`5213f05a`), the three-subagent ontology/RDF audit and the fresh-context `curate review` (`7fbff183`).
- Target: [specification](specification.md#estate-ontology-and-live-rdf-projection-distilled-2026-12-24), [CLAUDE.md](../CLAUDE.md).
- Result: distilled the explicit two-artefact architectural boundary sharing `https://gams.uni-graz.at/o:szd.ontology#` (formal OWL 2 DL `nachlass:` v0.3.0 / `szdo:` v2.1.0 vs legacy GAMS v0.x search projection in `szd-TORDF.xsl`) and four proposed scholar-/maintainer-centred requirements with observable acceptance criteria (Klawiter author-page `<standOff>` searchability, projection-aware RDF validation on real `build-rdf.mjs` output, standalone `nachlass:` reusability, and static `docs/` + deterministic JSON-LD parity). Updated `CLAUDE.md` to route agents to `plan.md` as the repository's open-work inbox, guard `ontology/sample-instances.ttl` against legacy `scripts/generate_instances.py`, and separate formal ontology checks from live TORDF checks.
- Open: adoption of the four proposed requirements in [specification](specification.md#estate-ontology-and-live-rdf-projection-distilled-2026-12-24) and the operator decisions in [plan](plan.md#operator-questions).

## 2026-12-24 korrigiert knowledge curation against project state and fresh-context review (`curate`)

- Source: operator invocation of `/promptotyping curate`, fresh-context `SZD Curate Reviewer` audit across declarative docs and live artefacts after `5213f05a`–`6007a1e3`, and direct file verification by the main agent.
- Target: `README.md`, [ontology](ontology.md), [rdf-mapping](rdf-mapping.md#klawiter-bibliography), [INDEX](INDEX.md), [testing](testing.md#data-repository-and-ontology-checks), [plan](plan.md#production-ingest).
- Found and corrected: narrowed overstated `gams-www` `041254c` conformance claims in `rdf-mapping.md` and `plan.md` (satisfies Shape 7 `szdo:Person` + `szdo:name`, while retaining v0.x search-projection departures on `sh` literal `szd:language`, `xsd:gYear` and literal `pubPlace`/`publisher`, and currently omitting `<standOff>/<listPerson>` resolution for author-page authors); marked `scripts/generate_instances.py` as outdated in `INDEX.md` and `plan.md` because running it would overwrite curated `ontology/sample-instances.ttl` with `xsd:date` and break `validate.py`; updated `README.md` ontology summary from v2.0.0 to v2.1.0 / `nachlass:` 0.3.0; reconciled `ontology.md` (added `szdo:objectType` in 5.7, literal `pubPlace`/`publisher` note in 8, `Correspondence/konvolute/*.xml` / `szdo:CorrespondenceItem` in 9, unqueried prose CQs in 10, v2.1.0 / `nachlass:` 0.3.0 labels in 11, latent WEMI `Book`/`Item` vs `Manifestation` tension and static `docs/` drift in 12, and ABox-only `owlrl` scope caveat in 14); added data-repository and ontology checks to `testing.md`.
- Open (recorded in [plan](plan.md)): operator decisions on ontology licence (`README.md` MIT vs Turtle/`docs/ontology/` CC BY 4.0), WEMI `Book`/`Item` vs `Manifestation` domains, `scripts/generate_instances.py` disposition and `041254c` author-page `<standOff>` resolution before release; technical backlog for `set_direction.py` (`gnd_ids()`, `write_atomic`, pytest), `build_staging_package.py` (`szd-Index.xsl`), static `docs/{index,project,downloads}` v1.2.0/`o:szd.essays` drift, and `.github/workflows/deploy-ontology-docs.yml` explicit `owlrl` + trigger paths.
- Checked: direct file inspection of `README.md`, `scripts/generate_instances.py`, `scripts/richtung_2026_12_24/set_direction.py`, `ZIMLAB/gams-www/szd-TORDF.xsl`, `knowledge/testing.md`, mechanical link check across all 23 knowledge files (`0` broken links/anchors) and `git diff --check`. Not grounded against external URLs or DOIs (`curate ground` not run).

## 2026-12-24 integriert third value for letters between third parties, prepared

- Source: operator commission of 2026-12-24 to prepare a third value of `correspDesc/@type` with the frontend change it needs.
- Target: `set_direction.py --third-party` in [richtung_2026_12_24](../scripts/richtung_2026_12_24/README.md), `szd-Templates.xsl` on the branch `frontend-final` of gams-www (`9352e81`), [plan](plan.md#konvolute), [collections](collections.md#two-level-architecture).
- Decided: the value is `thirdParty`. The page reads the sender from the names, so a missing or new value can no longer hide it, and the value serves the arrow tooltip alone. The data change waits for the release, because the production stylesheets would print "unbekannt" as sender.
- Evidence: every distinct combination of sender, recipient and direction in the Konvolute and the correspondence index was rendered with the old and the new template. Apart from the tooltips only the records without a value differ, and they now name their sender.
- Open: release and ingest, both by the operator.

## 2026-12-24 korrigiert direction of the letters by and to Zweig

- Source: operator approval of 2026-12-24 to correct the clear cases only, relayed by the coordinating session.
- Target: `correspDesc/@type` in the Konvolute, [richtung_2026_12_24](../scripts/richtung_2026_12_24/README.md), [collections](collections.md#two-level-architecture), [data-quality](data-quality.md#import-errors-in-the-konvolut-records), [plan](plan.md#konvolute).
- Rejected: `toZweig` as value for letters between third parties, proposed earlier the same day, because it states something false.
- Evidence: a comparison with the state before shows that only the start tags of `correspDesc` changed. `set_direction.py --verify` reports the contradictions on the old state and none on the new one, `check_data.py` passes. All changed Konvolute were rendered locally before and after. Four pages now name senders they printed as "unbekannt", the others are unchanged. `SZDKOR.meyer-richard.1` was taken out again, because its page became worse.
- Open: the records listed in `open_cases.csv`.

## 2026-12-24 korrigiert estate ontology to OWL 2 DL (`nachlass:` 0.3.0, `szdo:` 2.1.0) and upgraded validation

- Source: three-subagent ontology and RDF audit (estate ontology, live GAMS `szd-TORDF.xsl`, and `klawiter-rescue` vocabularies), operator go to execute Step 1 (sanitising the estate ontology core), and an independent read-only Semantic Web review.
- Target: `ontology/nachlass-ontology.ttl`, `ontology/szd-ontology.ttl`, `ontology/szd-shapes.ttl`, `ontology/sample-instances.ttl`, `ontology/graph-config.json`, `ontology/validate.py`, `ontology/generate_docs.py`, `ontology/README.md`, `docs/css/szd-ontology.css`, regenerated `docs/ontology/*`, [ontology](ontology.md), [rdf-mapping](rdf-mapping.md#klawiter-bibliography), [plan](plan.md#production-ingest).
- Result: fixed OWL 2 DL violations in both layers (separated `language` `owl:ObjectProperty` from `languageLabel` `owl:DatatypeProperty`, replaced `rdfs:Resource` domains with `owl:Thing`, removed datatype/object `owl:equivalentProperty` clashes on legacy `szd:gnd`/`szd:wikidata`/`szd:pubDate`, replaced `skos:Concept` individual range assertions with `skos:Concept`, restricted all ontology ranges and sample literals to the W3C OWL 2 Datatype Map, and added OWL 2 Syntax §5.8.1 declarations for all external classes, properties and annotation properties). Aligned all active `szdo:` classes and shared properties to declared same-kind `nachlass:` terms via `rdfs:subClassOf` / `rdfs:subPropertyOf`. Replaced invented `lrm:Work`/`Expression`/`Manifestation`/`Item` IRIs with official IFLA LRM-ER IRIs (`lrm:E2`–`E5`, `lrm:R2`–`R4`) and added `isEmbodiedIn` plus WEMI `owl:AllDisjointClasses`. Changed RiC-O 1.0 alignments to non-conflicting `rdfs:subClassOf` / `rdfs:subPropertyOf` (`rico:hasOrHadInstantiation`, `rico:hasOrHadLocation`, removing non-existent `rico:hasOrHadContributor`). Resolved taxonomic errors (`Extent` under `crm:E54_Dimension`, `Enclosure` under `rico:RecordPart`, `ProvenanceEvent` under `Event` and `crm:E7_Activity`, `ProvenanceFeatureInstance` under `crm:E26_Physical_Feature`, `SecondaryLiterature` under `schema:CreativeWork`, new `Event` superclass above `BiographicalEvent`/`PublicationEvent`/`ScholarlyEvent`/`ProvenanceEvent`, new `CorrespondenceItem` under `Record`, dropped `WorkIndexEntry` genre and `Place` disjointness, widened active agent-role ranges to `Agent` and `sender`/`receiver` domain to `Record`). Un-deprecated `szdo:name` into Part 8.2 and updated `szd-shapes.ttl` (16 shapes, namespace/deprecation guards on schema shapes, Shape 7 accepting `surname|name`, Shape 8 covering `CorrespondenceItem`, Shape 10 validating ISO months/days, Shape 12 covering all property types, Shape 14/16 requiring `skos:Concept`, added `ManifestationInstanceShape` and `ProvenanceFeatureInstanceShape`), resolving the `gams-www` `041254c` compatibility tension. Corrected `szdo:EssayCollection` PID to `o:szd.aufsatzablage`, `klawiter:` namespace and `historical-study` comment. Upgraded `ontology/validate.py` to 7 stages including strict W3C OWL 2 DL profile checks, real `owlrl` OWL 2 RL ABox closure with embedded RiC-O 1.0/LRM-ER/CRM axioms and a planted-clash self-test, transitive OntoClean checks, 21 TBox+ABox competency questions on inferred sample instances, and non-blocking `szd-Glossary.xml` diagnostics (`szd-Glossary.xml` left untouched because `szd-static.xsl` matches `//skos:Schema[1]/@rdf:about`). Fixed the empty class-sidebar bug and separated active properties, annotation properties and deprecated Part 10 terms in `ontology/generate_docs.py`, and regenerated `docs/ontology/` (`index.html`, `szd-graph.json`, `szd-ontology.jsonld`, `szd-ontology.ttl`, `nachlass-ontology.ttl`).
- Open: operator disposition of unconfirmed draft `ontology/reconciliation.ttl`, operator go to push `SZD` `master` and `klawiter-rescue` `main`, optional consolidation of experimental Klawiter RDF profiles in `klawiter-rescue`, and GAMS live ingest/query steps (D4).

## 2026-12-24 verdichtet findings of the data corrections as rules for later imports

- Source: operator commission to distil, the script READMEs and journal entries of 2026-12-23 and 24, and a count over all `correspDesc` before (`93b38780`) and after the corrections.
- Purpose: a later import or correction of letters starts from what these corrections showed.
- Target: [collections](collections.md#sender-and-recipient-of-a-letter), [data-model](data-model.md#authority-references), [data-quality](data-quality.md#import-errors-in-the-konvolut-records), [specification](specification.md#persons-and-organisations-on-the-pages), [plan](plan.md#konvolute). No document was added, because each finding had a responsible one.
- Corrected: collections stated that `correspDesc/@type` follows the sender. In the Konvolut files it does not, before the corrections as well as after them. The data were not changed.
- Open: the values of `@type`, the visibility of uncertain identifications and two further checks, all in the plan. The requirements in the specification are proposals until the operator adopts them.

## 2026-12-24 korrigiert plan and timeline documents after the data corrections of the day

- Source: operator commission to curate, the documents compared with `data/`, the check scripts, a run of the lane generator and the local gams-www.
- Target: [plan](plan.md), [data-quality](data-quality.md), [lebenskalender-lanes](lebenskalender-lanes.md).
- Corrected: the plan still listed the century corrections and the white space in references as open questions, although both were corrected in the data. The conflicting facsimile groups of the timeline mostly concern coarser dates and no longer the places of the letters to the Fleischer brothers. The timeline document described letters dated after 1950 that no longer exist.
- Added: the [pending frontend release](#2026-12-28-integriert-rdf-corrections-frontend-release-and-clean-up), which no document recorded although the documents already describe its state, and the order of the ingest that waits for it.
- Checked: `check_data.py` without unexpected findings, its one finding after 1950 is the publication date in the header of `SZDKOR.xml`. Most register entries and letters named in the plan were read in the TEI and still stand as described. Links and anchors resolve.
- Not done: no grounding against sources outside the project, no review by a fresh reader, no page rendered and no server read.

## 2026-12-24 integriert Klawiter delivery, SZDO alignment, fulltext query date and TORDF typing

- Source: Klawiter-Rescue data quality and RDF alignment pass on 2026-12-24 (`klawiter-rescue` `949eea4`) and independent fresh-context knowledge review.
- Target: `ontology/szd-ontology.ttl`, `ontology/validate.py`, `gams/query/fulltext_search.sparql`, `data/Klawiter/SZDKLA.xml`, `szd-TORDF.xsl` in `gams-www` (`develop` `041254c`), [ontology](ontology.md), [rdf-mapping](rdf-mapping.md#klawiter-bibliography), [search-architecture](search-architecture.md#query-objects), [specification](specification.md#theme-pages-and-search), [plan](plan.md#production-ingest).
- Result: aligned `szdo:partyInvolved` and `szdo:translator` domains to `rdfs:Resource`, widened `szdo:translator`, `szdo:editor` and `szdo:illustrator` ranges to `szdo:Agent`, set `szdo:title` range to `rdfs:Literal`, declared `szdo:language` as `rdf:Property` (with `CQ07` in `ontology/validate.py` updated accordingly), and extended `?d` in `gams/query/fulltext_search.sparql` with `szd:dateOfPublication` (`cdd600e2`). Placed the fresh-clone rebuilt `data/Klawiter/SZDKLA.xml` (`65befa5f`, LF SHA-256 `8f8b95f63ed933576ccaad0b837af5fba417fa524066a06638b2470e78540d0e`, same identifier register). Updated `szd-TORDF.xsl` in `gams-www` (`develop` `041254c`, local only) so Klawiter contributor blank nodes carry explicit `rdf:type` (`szd:Person` or `szd:Organisation`) and `cmn` maps to ISO 639-2 `chi`. Curated the remaining Klawiter, ontology, RDF and search documentation on top of `4a976b4c`.
- Checked: `python ontology/validate.py` passes with 0 errors and 22/22 competency questions; `python scripts/check_data.py` exits 0 with 0 unexpected findings and 0 findings on `SZDKLA.xml` (note `check_data.py` inspects `@ref`/`@target`, not `<relation passive>`); `local-test-build/test/tordf.strict.mjs` confirms all 6 non-Klawiter SZD RDF outputs byte-identical to `e2b13a5`; `klawiter-rescue`'s `szd_preflight.py` against `SZD@cdd600e2` and `gams-www@041254c` passes TEI, HTML renders and SHACL RDF checks; an independent fresh-context knowledge review verified the curated documents and surfaced four open ontology/model items (`szdo:name` deprecation vs `szdo:PersonInstanceShape` for `041254c`, `historical-study` / wrong `klawiter:` URI / title-only unconfirmed matches in `ontology/reconciliation.ttl`, `szdo:EssayCollection` PID `o:szd.essays` vs `o:szd.aufsatzablage` and stale `dcterms:modified` in `szd-ontology.ttl`, plus `szd-shapes.ttl` Shape 12 exempting `rdf:Property`), recorded in [ontology](ontology.md#12-known-gaps) and [plan](plan.md#reconciliation). Not grounded against external URLs/DOIs.
- Open: decide the `szdo:name` / `szdo:PersonInstanceShape` contract before pushing/releasing `gams-www` `develop` `041254c` over Uni-VPN, ingest `SZDKLA.xml` into `o:szd.klawiter` and regenerate RDF in Cirilo, copy `gams/query/fulltext_search.sparql` into production `query:szd.fulltext`, and decide the disposition of `ontology/reconciliation.ttl` and the stale `szd-ontology.ttl` metadata ([plan](plan.md#production-ingest)).

## 2026-12-24 korrigiert senders, recipients, swapped names and firms of the Konvolute

- Source: the facsimiles of the letters whose record contradicted its title, read by an agent at GAMS, and records of the same signature in other Konvolute. The operator commissioned the reading and the correction.
- Target: the Konvolute, `SZDKOR.xml`, the person and organisation index, [gnd_2026_12_24](../scripts/gnd_2026_12_24/README.md), the timeline lanes, the [plan](plan.md#person-index).
- Found: the images confirm the titles, the error lies in sender and recipient. An import had set Stefan Zweig as sender and the name of the Konvolut as recipient, often with forename and surname exchanged, and split names of firms into forename and surname.
- Corrected: these roles and names, titles that contradict the image, and firms, which now stand as `orgName` and have an index entry. "R. Galatti" is the lawyer Rudolf Gallati of Glarus, Hedwig Braun the writer Hedwig Rossi, whose GND record names her birth name.
- Changed: `build_lanes.py` names an organisation where no person is named, and records of one facsimile that contradicted each other now merge on the timeline. In gams-www the correspondence index lists a firm that only received letters.
- Reviewed: an independent review looked at about fifty facsimiles and found roles still reversed, among them three letters by Romain Rolland and a card by Katharina Kippenberg to Friderike Zweig, and letters of the Konvolut `unidentified` that Stefan Zweig signed. They were checked on the image and corrected.
- Corrected also: dates that an import had set in the 21st century although the source gives a two-digit year, and references with white space around the number. Every one of these letters was written before 1942, because Stefan Zweig is a party or the text and signature name the year.
- Open: the cases the images do not settle ([plan](plan.md#person-index)).

## 2026-12-24 korrigiert GND numbers and person references of all holdings

- Source: a comparison of every GND number in the data with its record at lobid.org. The operator commissioned the research and its entry, the archive was not asked.
- Target: `data/`, [gnd_2026_12_24](../scripts/gnd_2026_12_24/README.md), the timeline lanes, `check_data.py`, the [plan](plan.md#person-index).
- Corrected: numbers that belonged to someone else, among them Stefan Zweig's own number at senders of the Konvolute, numbers the DNB has merged, and references that listed several persons of one surname. Persons without number refer to their index entry. Seven persons, the Musarion-Verlag and the British Museum have a new entry.
- Corrected in gams-www: the correspondence index links the further persons of a record, and an index reference with leading whitespace gives a GND link.
- Reviewed: an independent review found one wrong assignment and several letters with sender and recipient confused. Their references were not set, the roles stand in the [plan](plan.md#person-index).
- Rejected: removing the numbers beside "Unidentified" participants. Several fit a second signatory, such as Ernst Lothar beside his brother Hans Müller-Einigen, so the name is missing and the number probably right.
- Open: the bodies that stand as `persName`, swapped names, and the persons without a certain record ([plan](plan.md#person-index)).

## 2026-12-24 integriert tests of the links and of the index RDF, names in the data basket

- Source: the test gaps of the evaluation of 2026-12-23, which found no test for person, location, work and menu links, and an independent review of the register changes of the day before.
- Added: `entity-links`, `index-links`, `search-links`, `navigation-links` and `tordf-index` under `local-test-build/test/`. A skipped test now fails the run of `run-all.mjs`, except for the prototypes. Each new test was checked once against planted faults.
- Corrected in gams-www: the data basket stored the identifier of the repository for search hits (`SZDSTA.42`) and no location and shelfmark for autographs, whose provenance keeps them in a `span`. It stores the name of the location index in the language of the page and the values of the `span`. On the library page, entries with a later owner stored that owner as their location (`SZDBIB.339`) and now store the repository that holds the book. `databasket-entries` compares all three and fails on the earlier stylesheet.
- Reviewed: every number of the register changes exists at the DNB and names the person of the entry. Six identifications rest on name and period only and stay open in the [plan](plan.md#person-index). Older wrong numbers outside the commission went into the [plan](plan.md#person-index).
- Corrected with the operator's confirmation: `SZDKOR.917` names the jurist Hugo Wolf (117759996), `SZDKOR.lilien-ephraim-mose.209` has Lilien's number, and the German head line of `SZDBIO.5` has its date, so the event appears on the biography page. `SZDPER.828` (Lilien) has the year of death 1925 instead of 1935, as the DNB gives it. The lanes were rebuilt.
- Not corrected: `SZDKOR.lilien-ephraim-mose.117`, because its date of 1933 rules Lilien out as sender ([plan](plan.md#person-index)).

## 2026-12-23 korrigiert knowledge base compared with code and data

- Source: operator commission to curate the documentation, a reading of every knowledge document except testing and this journal against `data/`, `scripts/`, `ontology/` and gams-www.
- Target: the documents under `knowledge/`, both READMEs.
- Corrected: `GetPersonlist` splits on whitespace, so a leading space in `@ref` loses no person in the RDF, only the GND link on the index page. The check scripts read identifiers with a letter suffix. The Aufsatzablage has its own renderer `szd-Essays.xsl`. A letter by Zweig without contributor appears in the catch-all group of the gallery instead of disappearing. Not every collection object has a facsimile. The paths of the CSV mapping lacked `sourceDesc/msDesc`.
- Merged: identifiers in [data-model](data-model.md#identifiers), query objects in [search-architecture](search-architecture.md#query-objects), datastreams in [architecture](architecture.md#gams-concepts), the `TORDF` reference in [deployment-architecture](deployment-architecture.md#rdf-ingest-reference), unloaded files in [rendering-architecture](rendering-architecture.md#script-loading), timeline fields in [lebenskalender-lanes](lebenskalender-lanes.md).
- Handoff point of 2026-10-31 on errors in the person and organisation indexes, from szd-teiCrafter: the shared GND 116402873 and `SZDORG.15` went into the [plan](plan.md#person-index). The superseded `SZDPER` identifiers stay, because the RDF emits them as `dcterms:replaces` and no TEI file refers to them.
- Integrated from project notes outside the repositories: the invariants of a facsimile delivery folder ([deployment-architecture](deployment-architecture.md#delivery-folders-of-the-facsimile-objects)), the classes of the archive checkup ([data-quality](data-quality.md#archive-checkup-september-2026)) and the three conditions of the Klawiter integration ([ontology](ontology.md#8-klawiter-integration)).
- Checked: links and anchors of the documents, claims against the files. No page was rendered and no server was read.
- Open: the location of the gams-www checkout and proposals for `CLAUDE.md`, both for the operator.

## 2026-12-23 korrigiert person index entries and GND numbers

- Source: evaluation of the same day, the operator's confirmation of its proposals, and a fresh reading of every number at the DNB.
- Target: `SZDPER.xml`, `SZDKOR.xml`, `SZDBIB.xml`, `SZDAUT.xml`, [register_2026_12_23](../scripts/register_2026_12_23/README.md), the correspondence lane, [plan](plan.md#person-index).
- Result: nine index entries carry the GND their letters already named, so page and RDF resolve the sender. `SZDPER.2330` to `SZDPER.2336` are new for persons whom records named without an index entry. `SZDPER.1849` is Jaume Brossa and no longer the artist Joan Brossa, who was born after the letter was written. The numbers of `SZDPER.203` and `SZDPER.680` and those of the records that named a missing, redirected or foreign number follow the DNB. The header title of the autographs is spelled "Autographensammlung".
- Decided: life dates of new entries come from the DNB record. The three library records of Johann VI. take the current number like the index entry, although only the entry was named in the proposal. The forename of `SZDPER.2195` stays "Dietmar" as in the archive, where the DNB has "Detmar". The numbers of the library persons that are undifferentiated name records are not added.
- Checked: every old value was found before the change, `apply_register.py --verify` fails on the state before and passes after it, `check_data.py` reports no unexpected finding and `pytest scripts` passes with the rebuilt lanes.
- Open: the persons and bodies without number or entry, and the archive question on `SZDPER.1767` and `SZDPER.1933`, are in the [plan](plan.md#person-index).

## 2026-12-23 korrigiert person links, data basket, news anchors and timeline lanes

- Source: evaluation of the live site and of both repositories on 2026-12-23.
- Target: `szd-Templates.xsl`, `szd-static.xsl`, `szd-Suche.xsl`, `js/databasket.js` and `data/lebenskalender/` in gams-www, `docs/lebenskalender/lanes/`, the lane tests, the harness tests, [rendering-architecture](rendering-architecture.md#entity-resolution-and-search-links), [plan](plan.md#person-index).
- Result: a person without exactly one entry in the person index is plain text on every page, where the search link named no person before. `GetPersonList` compares the GND like `GetPersonlist` in `szd-TORDF.xsl`, so references with surrounding blanks find their entry. A plain name is followed by a semicolon where another person comes after it. A location whose GND belongs to two entries of the location index is printed with the name in the record, where `SZDAUT.519` and `SZDAUT.520` had an empty link before. The data basket stores the sender of a correspondence entry as author, the recipient of a bundle Zweig wrote in brackets behind the title, and the English title beside the German one, also for an entry added from a search page. The second news item with the same `@n` gets no `id`, because the datastream in production keeps the double number by the operator decision of 2026-10-13. The lanes differ from the former copy only in the events whose dates or Konvolut links were corrected on 2026-10-13, and the copy in gams-www also loses a double-encoded place name. The lane tests build into a temporary folder and compare the committed copy with it, so they run without `data/derived/` and report a stale copy.
- Checked: the lanes generated from the data of `7b00cd3` equal the former copy, which leaves the later data corrections as the only source of the difference. `pytest scripts` passes. The affected pages were rendered in both languages and compared with the state before, and the new checks fail on that state. The autograph and library pages were rendered in German from a selection of records, where the names with a reference that lists several index entries for one person, and the body with the missing `SZDPER.1304`, also became plain text. A complete `npm run test:frontend` on the full snapshot then failed in two tests. `page-hygiene` found the empty location links of `SZDAUT.519` and `SZDAUT.520`, which `e2b13a5` has as well, and after the correction it passes on a selection of records. `databasket-entries` expected English titles that the stored search results do not hold yet, and with this expectation corrected it passes on the snapshot.
- Open: the missing and contradicting GND numbers, the index entries that share one GND and the references that list several entries for one person are in the [plan](plan.md#person-index), and the GND shared by two locations is there under the [organisation and location index](plan.md#organisation-and-location-index).

## 2026-12-23 integriert merge of gams-www-split into master

- Source: `gams-www-split` with the joint knowledge base, the test harness and the Klawiter bibliography, and `master` with the audit corrections of 2026-10-13.
- Target: every document of this folder, [plan](plan.md), `data/`, `local-test-build/`.
- Result: data and scripts merged without conflict. In the plan the open points of `master` stand in the structure of the branch. Points the data already settle left the plan, among them the entry `SZDPER.2329` for the biographer of theme page 8, the repointed Konvolut links of `SZDKOR.696` and `SZDKOR.857`, the double-encoded characters and the dead facsimile targets. The entries of 2026-10-13 moved to their place in the order of dates.
- Checked: `check_data.py` without an unexpected finding. `pytest scripts` fails in three lane tests that need the generated files under `data/derived/lebenskalender/`, which are absent without a run of `build_lanes.py`. The same three fail on both parents.

## 2026-12-12 Source recovery experiment

The separate local project `szd-rico-evaluation` at `be4f355` tested description recovery against this checkout at `e7838ac5`. The [schema questions](ontology.md#10-competency-questions) and [fixture checks](ontology.md#14-validation) establish structural conditions. Source tests ask which distinctions can be retrieved. In [AK.31](../data/Correspondence/konvolute/szd.korrespondenzen.bull-wolfgang.xml#L74) the uncertainty note sits outside the sender field. The positive test requires the sent relation, the person reference and the note in one description. Removing the target edge or the note fails the test. The scope of the uncertainty is an archival question. The qualified relation test uses a local convention for roles. The result leaves the need for additional vocabulary open.

A local XML identifier can repeat across files. The [calendar exporter](../scripts/lebenskalender_lanes/build_lanes.py#L557) appends the file slug for affected rows. Preserving that context resolves the apparent join loss. It does not change a GAMS PID. No ontology, source data or publication output changed.

## 2026-12-12 Selection by bibliographic relation

An agent reproduced the [candidate comparison](ontology.md#81-comparing-candidate-sets-for-publication-history) at `f2aaaf4a` with a one-to-one join of 119 work and page pairs. Of 14 pairs dated 1934–1942, each of the first two criteria selected 13, with 12 in common. The retrospective type rule selected exactly the same pairs as the LLM review in that interval. Across all years the rule retained 105 pairs, including all 69 supported by the LLM agent and 36 others. The review recorded 29 doubts and 21 rejections across the full set. These are selection differences among proposals. No human adjudication or independent test of the retrospective rule took place.

## 2026-12-12, Klawiter identifiers and review scope

Aligned the identifier tables in [ONTOLOGY](ontology.md#8-klawiter-integration) with the Turtle namespace. Checked the interview proposal against the matcher, stored result and description review. Clarified PID reuse in the README after checking the references to `o:szd.1733` in two Konvolute.

## 2026-12-11, curate review, three-page ontology frontend and session handoff

- Trigger: Promptotyping `curate` (against the project and fresh-context review) and `handoff` after completing ontology 2.1.1, `nachlass:` 0.3.1, the RiC-O 1.1 extension proposal, and the documentation site refactor.
- Found: An independent review of commits `737d6b45`..`63b5fa1e` surfaced 15 defects: `WP2 / RQ2` instead of `WP3 / RQ2` in the proposal and journal, a `scribalHand`/`rico:hasCreator` contradiction in `generate_docs.py` and the journal, invented statuses (`released`, `superseded`) in `grounds:statusList`, Case A letters `SZ-AAP/B1.111` and `SZ-AAP/B1.115` mislabelled as enclosures instead of letters carrying enclosures, Case D misattributed to `szd-anchor-assertions.ttl` instead of `klawiter-assertions.ttl`, a breaking `cache: 'pip'` line and missing `generate_graph.py` step in `.github/workflows/deploy-ontology-docs.yml`, `extent` instead of `hasExtent` in `generate_docs.py` and the proposal, correspondence index PIDs instead of per-person Konvolut PIDs in `szd-anchor-assertions.ttl`, stale sections in `ontology.md` and `architecture.md`, inverted `v2.1.1`/`v2.1.0` order in `ontology/README.md`, missing links to the new ontology pages and `materialise-confirmed.rq` on `docs/index.html` and `docs/downloads/index.html`, five house-style `ruff` findings, missing LRMer glosses `R5`/`R6`/`R7`, and remaining em-dashes in TTL, CSS and JS.
- Changed: Rebuilt the ontology frontend into three TTL-driven pages (`index.html`, `nachlass-ontology.html`, `nachlass-assertion.html`) with vendored D3 7.9.0 and zero CDN requests (`f1b14123`), curated `docs/project/index.html`, `docs/index.html` and `docs/downloads/index.html` (`18f5ad35`, `63b5fa1e`), and fixed all 15 audit findings (`1284584e`). Licence wording in root `README.md` was intentionally left unchanged for operator decision.
- Evidence: Verified locally before handoff: `python -X utf8 ontology/validate.py` exit 0 (0 errors, 3 pre-existing warnings, 22/22 CQs, 33 negative assertion fixtures, 4 negative instance fixtures under `inference="none"`, Stage 7d EWA non-assertion 0 leaks, 11 anchor assertions + 2 gaps 0 projected); `python -X utf8 ontology/check_alignment_owlrl.py` exit 0 (0 errors across 93,695 expanded triples against SHA-256-verified RiC-O 1.1, LRMer and CIDOC CRM 7.1.3; canary pass; OWL-RL is evidence, not OWL-DL proof); `python scripts/check_data.py` exit 0; `ruff` with house rule set exit 0 on all ontology and generator scripts; `python -m pytest -q scripts` 95 passed, 1 expected failure (`test_generated_payload_matches_corpus_and_docs_copy` due to stale `docs/lebenskalender/lanes/`, deferred until after merge with `master`). Curation kinds carried out: against the project, fresh-context review, and grounding against RiC-O 1.1, LRMer, CIDOC CRM 7.1.3, BoDi 1.0.1 and M3GIM 0.2; not yet carried out: full survey of further RiC-O extensions and full-text reading of Giagnolini et al. (2025).

## 2026-12-11, repository metadata, knowledge audit and the four failing tests

Changed. The three lane tests that read `data/derived/lebenskalender/` now fail with the instruction to run `build_lanes.py --no-docs` when the gitignored files are absent, and the docs-copy comparison ignores line endings, because Git stores the copy with LF and a checkout with `autocrlf` writes CRLF. The dangling reference `SZDPER.2321` in theme page 8 is a documented known exception in `scripts/check_data.py`, since `master` repoints it to `SZDPER.2329` (`74e08d03`) and the merge closes it. `CITATION.cff` states both licences and no longer names an ontology version, `codemeta.json` lists the four authors of `CITATION.cff` and its modification date. [INDEX](INDEX.md), [PROJECT](project.md) and [plan](plan.md) are brought to the state of ontology 2.1.1 and the open decisions of the day, and four script READMEs name their test command.

Found. After regeneration the lane tests pass except the comparison with `docs/lebenskalender/lanes/`, which predates the corrections of 2026-10-13 and needs a run of the generator without `--no-docs`. `SZDKOR.zweig-lotte.8` duplicates `SZ-SAM/B10.12` of `SZDKOR.meingast-anna.B.120`. Three letters carry `correspDesc type="toZweig"` although Zweig is not the recipient, and two `placeName type="postmark"` elements hold date strings. The `ruff` run with the house rule set finds issues only in scripts not touched here. `staging_package/` and `datenkorrektur_2026_09_29/` have no README.

Open. All data findings above stay unchanged and sit in the [plan](plan.md) for an editorial or operator decision, together with the layer name, the merge of the branch and the release metadata of `CITATION.cff`.

## 2026-12-11, RiC-O 1.1 extension proposal and ontology 2.1.1

Changed. [RICO-EXTENSION-PROPOSAL.md](RICO-EXTENSION-PROPOSAL.md) specifies the formal community extension blueprint titled *Nachlass Ontology: A RiC-O Extension for Literary and Personal Archives* for WP3 / RQ2 and ICA EGAD following RiC-AG sections 4, 6b, 6c, 6f, 6g, 8.8 and 8.10. Auditing `nachlass:` 0.3.0 against RiC-O 1.1 (`2025-05-22`), LRMer, CIDOC CRM 7.1.3, BoDi 1.0.1, M3GIM 0.2 and `findbuch-template` 0.9.1 separates 30 classes, 27 object properties and 26 datatype properties as replaceable standard wrappers and 11 classes, 10 object properties and 6 datatype properties with conceptual defects from five genuine RiC-O 1.1 extension pillars (LRM work-to-archive bridge, `recordSetBasis`, literary SKOS profiles in `nachlass-vocab.ttl`, CIDOC CRM library provenance, and orthogonal Layer-B assertions). Four empirical SZD validation cases from live TEI XML (the 26 October 1937 publishing-rights dispute, dating uncertainty with writing date versus postmark and `absenceStated`, the Montaigne work-to-instantiation-to-library provenance chain on `SZDWRK.4` and `SZDBIB.212`, and Klawiter automated linking errors on `SZDWRK.111` and `SZDWRK.140`) ground the specification.

Changed. [ontology.md](ontology.md) and [INDEX.md](INDEX.md) are updated for `szdo:` v2.1.1 and `nachlass:` 0.3.1, recording the title alignment, `ProvenanceFeatureInstance` under `crm:E25_Human-Made_Feature`, `scribalHand` scoped exclusively to `rico:Instantiation` (keeping `rico:hasCreator`, which RiC-O 1.1 defines on an instantiation as a contribution to production), verified LRMer alignments (`R24`, `R27i`, `R7`, `R22`, `R12i`), SHACL Stage 3 with `inference="none"`, Stage 7d EWA non-assertion verification, the real SZD anchor assertions in `ontology/szd-anchor-assertions.ttl`, and the reproducible OWL RL closure script `check_alignment_owlrl.py`. Resolved items are removed from the known-gaps table.

Open. Operator decision on Variant 1b to elevate the assertion layer from `nla:` (`https://w3id.org/nachlass/assertion#`, colliding with the National Library of Australia prefix and coupled to `https://chpollin.github.io/findbuch#`) to a domain-neutral `https://w3id.org/grounds#` (`grounds:`) defining `grounds:statusList` and `grounds:gapKindList` natively with `skos:exactMatch` to `findbuch:`, leaving `findbuch-template` 0.9.1 undisturbed until v1.0. Also open for `nachlass:` 0.4.0 are retiring redundant RiC-O wrapper classes and extracting `nachlass-vocab.ttl`.

## 2026-12-11, ontology 2.1.0 and assertion layer

Changed. The object layer (`szdo:` 2.1.0, `nachlass:` 0.3.0) showed no clash in a one-off OWL RL closure over the full RiC-O 1.1, LRMer and CIDOC CRM 7.1.3 vocabularies, whose script is not in the repository. On 2.0.0 the same check had shown collections and works inferred as records, repositories as places and an organisation sender as person and group. Equivalences became subproperties, repositories became agents, Konvolute and correspondence bundles record sets, carriers instantiations, date ranges literals, and LRM alignments use the LRMer element IRIs. The new assertion module `nla:` 0.1.0 holds statements about estate resources with producer, evidence, status and kind of not-knowing, reusing the Findbuch status and gap concepts, and replaces the object-level certainty and date evidence. Its SHACL shapes let only a person confirm, reject or release, and only a rule program a person validated confirm by rule. `validate.py` has a seventh stage with one-fault fixtures and the projection `materialise-confirmed.rq`. An independent review found that the first version let a proposal remove a confirmed fact and any deterministic script confirm by rule; both are fixed and covered by fixtures.

Changed. The 119 Klawiter links of the title matcher stood in `ontology/reconciliation.ttl` as facts. An LLM agent compared titles and descriptions on 2026-12-11 and judged 61 of the 109 manifestation links plausible, 28 doubtful and 20 wrong. Of the 10 secondary-literature links it found 8 to be editions of Zweig's own books, which the matcher had typed as historical studies, one wrong and one doubtful. The links are now proposals in `ontology/klawiter-assertions.ttl` with that review attached and no status change, the unmatched works gaps of kind `noResult`, also as proposals, and `reconciliation.ttl` is retired. Klawiter entries are addressed by the klawiter-rescue IRIs `id/wiki-N` and linked with `nachlass:hasBibliographicRecord`.

Open. Whether future link proposals come only from the klawiter-rescue reconciliation, the namespace of the assertion instances, and confirmation of any link by a person. Four script tests (`lebenskalender_lanes`, `test_check_data`) fail on this branch independently of the change.

## 2026-10-28 integriert knowledge bases of both repositories

- Source: the knowledge base of gams-www as copied on 2026-10-28, the knowledge base of the data repository, and a reading of the Cirilo datastreams on staging and production on 2026-10-28.
- Target: every document of this folder, listed in the [index](INDEX.md), and [deployment-architecture](deployment-architecture.md#ingest-stylesheets-in-cirilo).
- Result: everything GAMS does not serve moved from gams-www into the data repository, the harness to `local-test-build/`, the SPARQL templates from `query/` to `gams/query/`, and `szd-MODStoDC_MAPPING.xsl` and `szd-tei-hssf.xsl` to `gams/`, where `szd-TOMETS.xsl` is replaced by a byte copy of the inline production datastream. `szd-TORDF.xsl` stays in gams-www, because `cirilo:TEI.szd/TORDF` redirects to its served copy on each instance. The two knowledge bases are one, with lowercase kebab-case file names after the Promptotyping convention and `INDEX.md` as entry point. Merged are the two charters into [project](project.md), the two architecture documents into [architecture](architecture.md), with the data publication workflow and the Cirilo ingest dialog moved into [deployment-architecture](deployment-architecture.md#data-ingest), the two plans into [plan](plan.md) with a data side and a presentation side, the two journals into this journal, the two handoff inboxes and the two indexes with their glossaries. Renamed are `DATA.md` to [data-quality](data-quality.md), `COLLECTIONS.md` to [collections](collections.md), `DATA_MODEL.md` to [data-model](data-model.md), `MAPPING.md` to [konvolut-csv-mapping](konvolut-csv-mapping.md), `ONTOLOGY.md` to [ontology](ontology.md), `Lebenskalender-Lanes.md` to [lebenskalender-lanes](lebenskalender-lanes.md) and `archive/TASK-BRIEFING-v1.1.0.md` to [archive/task-briefing-v1.1.0](archive/task-briefing-v1.1.0.md). The data document of gams-www keeps the name [data](data.md). Links to files that stay in gams-www became file names in code formatting. The merge brought two conflicts to light. The former knowledge bases name different project leads, now an [operator question](plan.md#data-questions), and gams-www writes English commit messages since 2026-10-09 while the data repository sets its commit language in its `CLAUDE.md`.
- Checked: every relative link and every `#anchor` of the knowledge documents resolves, by a mechanical check with GitHub-style anchor slugs.

## 2026-10-21 integriert refactoring phase 1 in part and native data basket

- Source: operator commission of 2026-10-21 for phase 1 and the data basket of phase 3 of the [plan](plan.md#refactoring).
- Target: `szd-TORDF.xsl`, `szd-Suche.xsl`, `szd-Bibliothek.xsl`, the data basket in `szd-context.xsl`, `js/databasket.js`, `css/szd.css`, `css/print.css`, the RDF golden and smoke tests, `test/search-results.smoke.mjs`, [rendering-architecture](rendering-architecture.md#project-scripts).
- Result: the library writes `szd:relationToWork` with one `#`, the English extent of the correspondence says "Piece" for one and "Pieces" for several, and that of library and autographs "leaf" for one leaf. Organisation hits get a block in the search results that links to the organisation index, and library entries without author render their titles italic like every library title. The RDF golden test pairs every intended corrected line with its baseline line. The data basket runs without DataTables, Buttons and pdfmake, with filter, sorting, CSV export and a print layout reached by the PDF button. Four phase 1 items remain open in the plan.
- Checked: per commit `npm run test:data` or `npm run test:frontend`. The RDF suites pass apart from the strict comparison, which differs from the previous commit only at the intended lines, confirmed by a line diff of the affected holdings. The frontend suites pass apart from the known duplicate `miscellaneous.2` of the English news fixture. Snapshot comparisons show only the intended pages. The basket was checked in Chrome at desktop and phone width in both languages and printed to PDF in A4 landscape.

## 2026-10-15 korrigiert test selection boundaries

- Source: operator request to refactor test separation and independent reviews of the runner and documentation.
- Target: [testing](testing.md#rule), [deployment-architecture](deployment-architecture.md#checking-an-instance), the scope selector and pre-push hook.
- Result: the shared language fixture selects both areas, invalid suite names fail before tests, and renamed files retain both source and destination scopes. Other ingest transforms conservatively select both areas but still lack dedicated checks. Release verification now follows the changed area. The Vault project architecture and harness explanation carry the same boundary.
- Checked: `npm run test:scope`, the runner with `--suite unit --no-build`, JavaScript syntax and `git diff --check` pass. The actual pre-push entry point was exercised in a temporary Git repository with a logging substitute for the rendering runner: a cross-scope rename selects both areas, unchanged refs skip rendering, and malformed input fails. No RDF or page build was repeated.

## 2026-10-15 korrigiert test scope

- Source: operator correction that cache and download changes do not affect RDF and must not trigger its builds.
- Target: [testing](testing.md#rule), the npm scripts, the optional pre-push hook and both agent instruction files.
- Result: frontend changes use `test:frontend` (unit, prototypes, pages); RDF generation uses `test:data` (RDF only). The complete `npm test` remains explicit for shared rendering or dependency changes. The hook classifies the paths in the pushed refs, with both areas for unknown code and a fast routing check for documentation or routing-only changes. Source-data curation remains a separate responsibility of the data repository.
- Checked: `npm run test:scope` verifies frontend, RDF, shared, mixed, documentation and unknown path selection plus the npm aliases. A hook invocation with unchanged refs requires no rendering. Script syntax and the diff check pass. No page or RDF rebuild was repeated for this routing-only change.

## 2026-10-15 korrigiert asset caching and image downloads

Found. Fresh HTML combined with the CSS from before the Bootstrap layer migration reproduces the reported broken menu and layout. Production HTML and project assets had no explicit Cache-Control response header when checked. The image ZIP failed independently: the manifest of `o:szd.260` points at raw GAMS datastreams without CORS permission, while the SZD alias serves the same paths directly.

Changed. The shared page shell versions project CSS and JavaScript with one release value; deferred download libraries and timeline JSON inherit it. Tokens also load through an explicit versioned link after the main stylesheet. The existing tokens import remains for cached old page heads. The download loader maps only known production GAMS SZD datastream paths to the current SZD alias, preserving external services and staging URLs. Regression checks cover release links, deferred requests and the download origin boundary. The register golden comparison excludes only independently checked asset release metadata.

Checked before integration with the newer remote state. The focused download and asset-version tests pass. The locally rendered home page displays a working dropdown menu, and the timeline loads its versioned lane data in the browser. A local browser run with the real manifest paths and original images of `o:szd.260` produced a ZIP whose two entries match the source images byte for byte. The local fixture replaces the manifest origin with its loopback proxy; production hostname selection is checked separately by the regression test.

Checked before integration. The complete `npm --prefix local-test-build test` run finished with 21 passed, no failures and no skipped tests, including the register golden and strict RDF comparisons. JavaScript syntax checks and `git diff --check` pass.

Integration. Once VPN access was restored, the remote revealed newer development and release commits. The fix was reapplied to current develop, retaining the disabled timeline and the upstream download and HTML fixes. Its documentation follows the current knowledge structure. Verification of the combined state: the complete harness finished with 20 passed, one failure and one skipped test. The failure is the existing duplicate miscellaneous.2 in the English news fixture, independently reproduced on unchanged 4c0554a; the timeline test is skipped because the view is disabled. The integrated browser checks covered German and English navigation by keyboard at desktop and narrow width, plus a fresh ZIP whose two images again match the original bytes. Edge was not connected and was not tested. Server response headers and deployment verification remain in the [plan](plan.md#cache-and-image-download-deployment), with the cache policy in the [deployment architecture](deployment-architecture.md#asset-releases-and-cache-headers).

## 2026-10-13 integriert audit of the live site and fixes of the presentation layer

- Source: read-only audit of production and staging on 2026-10-13 (references, pages in both languages, links, search, galleries, ingested data, RDF, HTML and accessibility, HTTP), the instance check and the operator's ingests of that day.
- Target: [testing](testing.md), [deployment-architecture](deployment-architecture.md#checking-an-instance), [search-architecture](search-architecture.md#renderer), [plan](plan.md).
- Result: production served the current stylesheets, but parts of the ingested data predated the data repository, five `TORDF` references pointed to the retired host glossa and four objects lacked RDF. The operator set the `TORDF` references and re-ingested indexes, holdings and theme pages; their RDF matched the local build triple by triple except where the ingest was still running. Theme page 8 failed in Cirilo because its title image was referenced with `file:///img/`; the data repository now references the existing datastream (`5a42fa9e`). The code fixes cover links that dropped the locale, jump and footnote anchors without target, language fallbacks of metadata rows and the English works page, the XHTML serialisation of every page instead of self-closed non-void elements, alt texts, the page title, skip link, heading level and language switch of the frame, host-relative figure links, the search renderer (one card per object, a neutral heading without hits, a truncation notice) and the robustness of the data basket and the IIIF download. Two checks were added, `test/page-hygiene.smoke.mjs` and `check-instance.py`.

## 2026-10-13, second batch of live-site audit findings

Changed. `scripts/audit_2026_10_13_teil2/fix_audit_findings_2.py` corrects findings whose value the repository evidences. Theme page 6 (English) takes the German column's letter PIDs `o:szd.996` and `o:szd.990` for the reply of December 1929 and the last letter of September 1939, the https scheme for the eulogy link, the gallery anchor `freud-sigmund` in both columns and six missing spaces. Theme page 4 loses a stray `">`, theme page 1 (English) takes the current NLI URL and the heading "Principal Ledger" of `SZDLEB.3`, theme page 7 (English) links the catalogues with `locale=en`. `SZDLEB.40` takes "Publishing Contracts" like its siblings, `SZDMSK.289` "Drei Dichter" after its own work reference, `webpage/ABOUT.xml` loses three typos. Eleven Konvolut dates in 2027 to 2030 take the 19xx year their display text gives, and the lane test no longer pins them.

Open. Editorial wording on theme page 6 and the Konvolut dates from 1951 to 2026 are in the [plan](plan.md).

## 2026-10-13, dead references of the live-site audit

Changed. `scripts/referenzen_2026_10_13/fix_dead_references.py` repoints references to objects production does not serve. `SZDKOR.857` follows the live PID `podbieliki-gert-rene` (same signature `SZ-SAM/B16`), `SZDKOR.696` links `unidentified`, the only Konvolut with the `SZ-SAM/AK` pieces of unknown senders. Theme page 1 (English) takes `o:szd.143` for the Hauptbuch, theme page 2 replaces the pre-2022 PIDs with `o:szd.233`, `o:szd.234` and `o:szd.278`, identified by its image files and an image match. The pins of `check_data.py` and the lane tests follow.

Open. Duplicate and unlinked Konvolute ([data-quality](data-quality.md#unlinked-and-duplicate-konvolute)), the piece count of `SZDKOR.696`, the re-ingest and the lane regeneration are in the [plan](plan.md). The news item on Dostojewski in `webpage/MISCELLANEOUS.xml` still links `o:szd.8250` for `o:szd.306`.

## 2026-10-13, data findings of the live-site audit

Changed. `scripts/datenkorrektur_2026_10_13/fix_audit_findings.py` repairs four findings of the live audit. The English news items in `webpage/MISCELLANEOUS.xml` take the numbers of the German items with the same image, which removes the duplicate `miscellaneous.2`. The blank typed provenance of `SZDAUT.218` and the empty Wikidata `idno` of `SZDPER.2299` are removed, as entries without these values omit the element. The Aufsatzablage entry with the empty id `SZDESS.` (SZ-AAP/W-AA212.3, `o:szd.2838`) is no duplicate, its row in the source table had no ID, and it takes the next free number `SZDESS.624`, because the ids run without gap and are never renumbered.

Open. The GND `@ref` of `SZDPER.2143` starts with a space and stays until the operator decides the trimming ([plan](plan.md#person-index)).

## 2026-10-13, remaining double-encoded UTF-8

Changed. `scripts/encoding_reparatur_2026_10_13/fix_double_encoding.py` reverses the double-encoded UTF-8 per character run that `fix_mojibake.py` of 2026-09-29 left in mixed text nodes and in the excluded Rascher file, 22 runs in `freud-sigmund`, `unidentified` and `rascher-und-cie`, the Rascher header damaged twice. Correct characters beside them stay as written, and every repair is checked to give back the original when damaged again. A scan of all other files under `data/` outside `data/Library/` found no further case, and none was ambiguous.

## 2026-10-09 verdichtet knowledge base and journal

- Source: base `ee8ee90` on `develop`, the last commit before the refactoring, covering all documents under `knowledge/`, `README.md`, `AGENTS.md`, `CLAUDE.md` and the READMEs of `local-test-build/`, `local-test-build/proto/` and `query/`.
- Target: the documents listed in the [index](INDEX.md).
- Result: the documents are reorganised by function. `Architecture.md` became [architecture](architecture.md) and [deployment-architecture](deployment-architecture.md), `Data-Model.md` became [data](data.md) and [rdf-mapping](rdf-mapping.md), `Rendering-and-Search.md` became [rendering-architecture](rendering-architecture.md) and [search-architecture](search-architecture.md), `Facsimiles-Korrespondenzen.md` became [correspondence-gallery-architecture](correspondence-gallery-architecture.md), `Konvolut-Titles.md` became [konvolut-title-curation](konvolut-title-curation.md) and `Testing.md` became [testing](testing.md). The working principles and design decisions of `Frontend-Overhaul.md` and the dated operator decisions scattered over the documents moved into [specification](specification.md), the roles and rights of the README and the agent rules into [governance](governance.md), and the charter into [project](project.md). The finding inventory of 2026-09-11 (keys H, J, C, S, P, K) and the package list of the frontend overhaul, the dated findings log of the correspondence gallery and the session narratives of the former journal are kept only in Git at the base commit. Statements that the code no longer supports were removed, among them the live timeline, the namespaces `dcterms:partOf` and `owl:sameAs` and GeoNames as an anchor of the RDF, which the transformation declares but does not use. The agent instructions now require English commit messages, a dated decision of 2026-10-09 recorded in the [specification](specification.md#documentation), where the former `AGENTS.md` had asked for German ones.

## 2026-10-09 integriert production objects after the release

- Source: operator, readings of the production datastreams on 2026-10-09.
- Target: [plan](plan.md#production), [deployment-architecture](deployment-architecture.md#stylesheet-references).
- Result: `o:szd.organisation` and `o:szd.thema.8` were ingested in production, and the operator updated the five production `QUERY` datastreams from `query/`. The `RDF` datastream of `o:szd.organisation` still answered 404 at 19:20 UTC. Two Cirilo refreshes of `o:szd.thema.8` logged a UTF-8 error and left its `TEI_SOURCE` unchanged. The three index objects that reference include files kept serving the output from before the release, which suggests that GAMS does not notice changes in included stylesheets.

## 2026-10-09 integriert production go-live and release flow

- Source: operator, `6f47a8d`, `f5edb52`.
- Target: [deployment-architecture](deployment-architecture.md#release-flow), [governance](governance.md).
- Result: production went live with the full frontend overhaul. Development runs on `develop`, `main` carries the published state, the GAMS updater fast-forwards the production checkout to `main`, and the gamsdev mirror follows `develop`. A release merges `develop` into `main`, and `main` is never rewritten.

## 2026-10-09 integriert timeline switched off

- Source: `5baf289`, `0dbcef3`.
- Target: [specification](specification.md#lebenskalender), [rendering-architecture](rendering-architecture.md#lebenskalender).
- Result: the menu links the biography without the timeline, and the variable `timelineView` in `szd-static.xsl` makes every mode render the vertical view. The timeline smoke test counts as skipped while the switch is off.

## 2026-10-09 integriert findings of the live check

- Source: `ee8ee90`.
- Target: [rendering-architecture](rendering-architecture.md), [search-architecture](search-architecture.md#renderer).
- Result: news images load host-relatively, the jump bar links groups outside the alphabet such as work titles beginning with a digit, the work search names its type in the header, the English biography label of the search is set by locale, and the footer link to Salzburg is corrected. The plan item on digit groups without jump link is closed.

## 2026-09-30 integriert theme page 8

- Source: `2ea2145`, `329ad7c`.
- Target: [rdf-mapping](rdf-mapping.md#theme-pages), [search-architecture](search-architecture.md#query-objects), [plan](plan.md#production).
- Result: the menu links `o:szd.thema.8` first, and person and full-text search read its graph. The page header shows the `TITELBILD` datastream only where a theme page declares one, plus `o:szd.thema.1`, every other theme page shows its title in the page language. The RDF takes only the first header title as `szd:title`. Figures load host-relatively, and whitespace that Cirilo indents into titles at ingest is dropped.

## 2026-09-29 integriert test net (refactoring phase 0)

- Source: `cee7391` to `baa1046`, `aeeedec`, `9325258`.
- Target: [testing](testing.md), [local-test-build/README.md](../local-test-build/README.md).
- Result: the snapshot driver renders every page type of a commit or of the working tree and compares byte for byte, fixtures hold only GAMS inputs, the index golden test renders from `HEAD`, the stub imports the real library, the RDF build gained a strict mode, a triple diff and a read-only staging comparison, `npm test` runs every suite, and a pre-push hook can run it. `gams-objects.toml` records the expected Cirilo references for a read-only check. The checks of that day found the snapshot of `HEAD` reproducible and the staging RDF of library, correspondence and personal documents without the corporate bodies of the organisation fallback. SaxonJS 2.7 rejects the gallery's `xsl:for-each-group` with two sort keys calling `current-grouping-key()` (XTDE1071), which the Saxon of GAMS renders, so the harness joins the keys in its copy. The report of 2026-09-28 that the page tests passed held only against stale fixtures.

## 2026-09-29 integriert data repository clean-up (refactoring phase 4)

- Source: data repository commits `493ee5fa`, `a0512b1b`, `f78b8b2f`, `deb763d1`, `25857564`, `2198922e`, `f6ff1bb0`, `d716d5bd`, `e44e641f`.
- Target: [plan](plan.md#refactoring), data repository.
- Result: the scripts use shared TEI, GND and Git helpers from `_szd_io.py`, `check_data.py` checks the data read-only before every staging package, script output is written as UTF-8, the name search of unlinked persons normalises to NFC, double-encoded umlauts in Konvolut text nodes are repaired, multi-valued `@ref` separate with blanks, empty `date/@when` attributes are removed, and the staging package is built from `HEAD` and collects staging errors. NFC normalisation of the sources and the century corrections stay operator questions.

## 2026-09-29, script repairs and a data check before staging

Changed. The script part of the refactoring plan of the presentation layer (phase 4) is done in `scripts/`, one commit per repair. `list_unlinked_persons.py` no longer stops when `--csv` points outside the repository, and `unlinked_persons.csv` is regenerated without the persons removed on 2026-09-24. `find_unlinked_persons.py` normalises names and text to NFC before it splits them into words, because the person index writes names such as that of `SZDPER.21` decomposed and the word index never found them. Twelve scripts wrote their console output in the ANSI code page and lost umlauts in a pipe, and `console_utf8()` in `_szd_io.py` now sets stdout and stderr to UTF-8. The staging package reads its files from `HEAD`, names uncommitted changes under `data/`, refuses an `--out` inside the repository and lists staging answers other than a redirect, 400 or 404 as errors with exit code 1, where it used to count them as new objects. `fix_titles.py`, `add_bundle_signatures.py` and `fix_classification.py` append every applied change to a CSV log beside them, and `fix_classification.py` checks well-formedness before it writes. The newer scripts take namespaces, `text_of`, `head_revision` and `gnd_ids` from `_szd_io.py`, while the finished checkup scripts keep their copies as provenance.

Changed. `scripts/check_data.py` checks every TEI file under `data/` read-only and returns an exit code. The open findings of the decided checks are frozen in the script as known exceptions, each group with the place in the [plan](plan.md) where its question stands, so that only a new finding fails. `build_staging_package.py` runs it over the `HEAD` files before it writes and stops on a file that is not well formed or on a new finding. Tests cover the century rule of `fix_titles.py` on `SZDKOR.freud-sigmund.5` and `SZDKOR.heidelbach-paul.B.1` at a fixed data commit, the group order and PID rule of the package, the reading of staging answers and the corpus state of the check.

Decided. NFC, correspondence dates after 1950 and whitespace in `@ref` only warn in `check_data.py`, because the operator has not decided them. `fix_titles.py --apply` was not run. The deterministic data corrections of the same day ran in a separate session under `scripts/datenkorrektur_2026_09_29/`.

Open. The check found a date that does not exist, two GND numbers on one index person, a name in `@ref`, an eleven-digit GND number and `@ref` values with leading whitespace, all in the [plan](plan.md). The NFC question, the tooling of the repository and the unexplained red `--verify` of `fix_konvolut_defects.py` are there too.

## 2026-09-29 integriert refactoring plan and letter edition

- Source: operator decisions, `6fbb1fb`, `05c97d9`.
- Target: [plan](plan.md#refactoring), [specification](specification.md#refactoring-settings-operator-decision-of-2026-09-29).
- Result: the refactoring plan in four phases with seven settings, and the letter edition stays a prototype.

## 2026-09-28 integriert index filing after DIN 5007-1

- Source: operator decision, `d6e5e1d`, `933b075`.
- Target: [specification](specification.md#indexes-and-sorting), [rendering-architecture](rendering-architecture.md#indexes).
- Result: `fn:filing-key` and `fn:filing-letter` carry the rule for indexes, jump bars, anchors, gallery title groups and the Aufsatzablage register. The index sort had depended on the processor before, a language collation in SaxonJS and, inferred from the processor defaults, codepoint order on GAMS. Full-page builds of the indexes before and after showed the same entries in filing order with every jump link resolving.

## 2026-09-24, staging ingest of the data package

Checked. The operator ingested the whole package on staging, and Cirilo created the Konvolute missing there. Indexes and Konvolute on staging match the repository in content, the person index without the removed persons and the organisation index with places and "Großbritannien". The RDF of the holdings still lacks the corporate bodies, because they went in before the organisation fallback of `szd-TORDF.xsl` reached the mirror, and many objects carry `TORDF` references that end in an illegal character. The package README now lists the references per object, treats the include stylesheets of the registers as valid and leaves the Cirilo log in the package folder alone when the package is rebuilt (`faeda672`). The renewed ingest is in the [plan](plan.md#production-ingest).

## 2026-09-24, timeline lanes on the complete Konvolute

Changed. `build_lanes.py` ran on the complete Konvolute, and the corpus tests pin the new state with values read from the run. Correspondence events from the index carry three new fields, `konvolut` with the detail page of the named Konvolut where its file exists, `repository` for bundles held outside the Literaturarchiv Salzburg and `extent` with the pieces per direction ([lebenskalender-lanes](lebenskalender-lanes.md#event-schema)). `extent` is a list, because some bundles carry a measure for letters sent and one for letters received. Event ids are unique across all lanes, because several Konvolut files reuse the `xml:id` values of another Konvolut and the view uses ids as DOM ids and fragments. Such an id carries the file slug after a tilde in every occurrence, unique ids stay unchanged. The `href` of a Konvolut record takes its PID from the file name, so the defective Jugendverein and Rascher objects link to the objects GAMS holds. The lane files went to `docs/lebenskalender/lanes/` and to `ZIMLAB/szd/data/lebenskalender/`.

Open. The conflicting facsimile groups, the Konvolut files with shared ids, the two index entries whose Konvolut PID has no file and the Konvolut dates after 1950 are in the [plan](plan.md#timeline-lanes).

## 2026-09-24, complete Konvolute, person index clean-up, staging package

Changed.

- Every correspondence Konvolut of GAMS production is in `data/Correspondence/konvolute/` (`e1b156fa`), taken over byte for byte from `TEI_SOURCE` by `scripts/konvolute_import/fetch_konvolute.py`, and the three new Konvolute of the staging package of 2026-09-23 from that package. Before, the repository held only the Konvolute edited here. Three defective production objects are recorded in the import README.
- 41 corrections of the Konvolut files that the archive checkup reported and that the verification notes or the facsimile objects on GAMS prove (`2d085b98`, `scripts/checkup_2026_09_konvolute/`), among them wrong and missing facsimile PIDs, the `correspDesc/@type` of the Freud letters, title dates and a duplicate entry in the Hirschfeld Konvolut. Cases without an established value stay unchanged.
- Person index. `verify_orphan_persons.py` (`81a56e58`) takes the persons without text hit from `find_unlinked_persons.py` and checks identifier, GND and the person search on production and staging. `remove_orphan_persons.py` (`f2bb270c`) removed the 230 persons that pass every check. The removed entries stay unchanged in `scripts/checkup_2026_09_index/removed_persons.xml`, and their identifiers are never assigned again.
- Organisation index with country and place from the GND (`82da76ee`, entry below). Afterwards "England" became "Großbritannien" in the organisation and the location index (`c63379f6`), because the country switch of the index pages showed two groups for one country, and the script writes "Großbritannien" for `XA-GB` throughout.
- `scripts/staging_package/build_staging_package.py` (`0b1328e7`) writes the staging ingest package outside the repository, in the order indexes, holdings, Konvolute, with checksums and the `STYLESHEET` and `TORDF` references each object still needs, read live from staging. A Konvolut whose file does not name its own PID stays out.
- SZDO 2.0.0 with English identifiers (`8f54aeed`, entry below).
- Documentation refactored after the model of the frontend knowledge base. `knowledge/README.md` became the [index](INDEX.md) with a glossary, the [plan](plan.md) and the handoff inbox are new, the journal is English throughout, the open lists of DATA.md and of the journal moved into the plan, and CLAUDE.md became a compact rules file. `reconcile_org_places.py` and its test moved into `scripts/organisationen_index/`.

Found. The import brought back the sister Konvolute decided for deletion on 2026-09-22 and 2026-09-23, and several imported Konvolute carry dates after 1950. Four corpus tests of the timeline lanes pin the corpus before the import and fail since `e1b156fa`. All three are in the plan.

Presentation layer. `szd-TORDF.xsl` read the autograph classification with the absolute path `//t:textClass` and is being fixed in `ZIMLAB/szd` the same day. `o:szd.autographen` needs a renewed ingest afterwards.

## 2026-09-24, SZDO 2.0.0 with English identifiers

Changed. The ontology uses English identifiers only, as the operator decided on
2026-09-23 and 2026-09-24. `szdo:` moves to 2.0.0 and `nachlass:` to 0.2.0. Wherever the
GAMS vocabulary of `szd-TORDF.xsl` already has an English term with the same meaning,
that term is canonical, so live GAMS data conforms unchanged. Shapes, sample instances,
Klawiter links, the documentation site and both generating scripts use the new names.
`ontology/migration-v2.csv` maps every retired identifier to its successor.

Decided. The German v1.2.0 identifiers are dropped without deprecated aliases, because
aliases would keep German identifiers in the ontology and no live data uses v1.x. The
missing shelfmark on a record became a SHACL warning, since privately held books have
inventory numbers only.

Found and fixed. Sample instances and Klawiter links wrote entry IRIs as prefixed names
with `#`, which Turtle reads as a comment, so every entry collapsed onto its collection
node and the instance shapes never fired. Both scripts now write full IRIs, the instance
generator reads the untyped shelfmark of SZDBIB and the GND-referenced correspondents of
SZDKOR, and `validate.py` now validates the sample instances with SHACL and fails on any
retired identifier. `reconciliation.ttl` was regenerated from the stored results, which
also applies the script's `isSubjectOf` for secondary literature.

Open. `szd:glossar`, the hybrid `szd:objecttyp` and the glossary concepts of
`szdg:DatumEvidenz` keep German-derived identifiers, because they belong to the live GAMS
vocabulary and glossary. The namespace `https://w3id.org/nachlass#` keeps its name.

## 2026-09-24, country and place in the organisation index from the GND

Changed. `scripts/reconcile_org_places.py` adds `<country>` and `<settlement>` to `SZDORG.xml` from the GND record of each corporate body, `placeOfBusiness` for the place and `geographicAreaCode` for the country, never estimated and never combined across levels. 42 values were added, both fields for 16 of the 32 entries that had been incomplete since the migration from the person index, and the country alone for 10 more, because their GND record names no place. For the GND code `XA-GB` the script followed the split already present in the data, "England" where a city is known and "Großbritannien" otherwise (SZDORG.32/49 against SZDSTA.15), a setting the script derived from the data. Five entries give no geographic code in their GND record, three have no GND reference at all, and for Herbert Reichner Verlag (SZDORG.24) country and place stay open, because the record lists Wien, Zürich and Leipzig with equal rank. The log `scripts/organisationen_index/reconcile_places_log.csv` records only values actually written, and `scripts/test_reconcile_org_places.py` accompanies the script.

Checked. The known contradiction at SZDORG.15 (David H. Lowenherz, the GND points to London, the data carry USA/New York) is unchanged and was not overwritten. No further contradiction between data and GND turned up among the entries that already carried country and place. Well-formedness, an unchanged number of `<org>` entries, a purely additive diff and a second run without effect are checked, as are `pytest scripts/test_reconcile_org_places.py` and `ruff check`.

Open. The organisation index must be ingested again after the change. 16 entries stay without place, six of them without country or place, because their GND record gives nothing or stays ambiguous.

## 2026-09-24 korrigiert person relations of the autographs

- Source: `6a13df9`, the earlier statement in the RDF findings list.
- Target: [rdf-mapping](rdf-mapping.md#mapping-from-tei), [testing](testing.md).
- Result: `RDF_autograph` grouped person terms over the absolute path `//t:textClass` and related every autograph to the persons of all entries, and a leftover `xsl:value-of` wrote their names as text into the RDF. The fault dates from 2024 and became visible when the data normalisation of September put index references on the terms. The path is now relative to the entry, and the golden test allows exactly this removal against the baseline `faa784a`.

## 2026-09-24 integriert organisation index fallback

- Source: staging ingest of `o:szd.bibliothek`, `c537c05`.
- Target: [rdf-mapping](rdf-mapping.md#index-hosts), [testing](testing.md).
- Result: the organisation index is read from the first of derived host, production and staging that serves it, checked by `npm run test:rdf-fallback`.

## 2026-09-24 integriert timeline lanes from every Konvolut

- Source: `0465b95`, generator of the data repository.
- Target: [data](data.md#timeline-lane-files).
- Result: an entry of the correspondence index names sender and recipient as search links, the repository of holdings outside Salzburg and a link to its Konvolut.

## 2026-09-24 integriert decisions on staging data

- Source: operator decisions.
- Target: data repository.
- Result: the entries of "Aktuelles" are not ingested on staging, persons of the index without any reference were removed in the data repository after a deterministic check, and England and Großbritannien are unified to Großbritannien in both indexes. No datastream of `context:szd` on production or staging referenced a file removed in `ec8cc3d` or `bb663e1` (read on 2026-09-24).

## 2026-09-23 to 2026-09-24 integriert search, indexes and frontend clean-up

- Source: `07ba5d4`, `e668732`, `8e52646`, `e7acd7d`, `15b7f26`, `f70882d`, `ec8cc3d`, `bb663e1`, `f5c10f4`, `2f116c0`, operator decisions of 2026-09-23 and 2026-09-24.
- Target: [rdf-mapping](rdf-mapping.md), [search-architecture](search-architecture.md), [rendering-architecture](rendering-architecture.md), [specification](specification.md#decisions).
- Result: theme pages are found by person and full-text search and appear as a block "Themen". `szd-TORDF.xsl` and `szd-Suche.xsl` were refactored without change in output and their unfixed findings recorded. All five query templates are in the repository. Indexes, view switch and jump bar are unified, every token of a multi-valued `@ref` and every GND in `https` resolves, dead files and code are removed, tabs carry only `aria-selected`, and the Bootstrap bundle with Popper 1 replaces the vendored Popper 2, which had kept the glossary dropdowns closed. The documentation became English. The checks compared full pages and RDF byte for byte before and after the refactorings and computed styles at 390 and 1440 pixels after the CSS removals. Persons, repositories, organisations and theme pages were re-ingested on staging, and the person search found the theme pages there.

## 2026-09-23, review list of unlinked persons, staging package, knowledge documents

Changed. `scripts/checkup_2026_09_index/find_unlinked_persons.py` (`10728679`) lists the index persons the person search does not find because no object references them, and searches the element text of the holdings for places that name them without a reference, on request also in the Konvolute of the staging package not yet ingested. The output is an archive-internal review list under `Documents/PROJECTS/szd/checkup-2026-09/` outside the repository.

The staging package under `Documents/PROJECTS/szd/ingest_staging_2026-09-23/` stands at `aac08670`. Since the merges of the day it again contains the person index and in addition the Konvolute of the newly linked correspondence partners. The Masereel theme page is now on staging, and its `TEI_SOURCE` there carries the tagged person references.

Integrated. The knowledge documents are brought to this state and deduplicated, with `10728679` as predecessor. The organisation index is described in [collections.md](collections.md) instead of DATA.md, and delivery state and coverage of the Lebenskalender lanes stand only in [lebenskalender-lanes.md](lebenskalender-lanes.md). [data-quality.md](data-quality.md) carries the counting conventions, the findings of the day and the collected open points instead of the collection statistics. Examples in COLLECTIONS and DATA_MODEL now come from the data, and invented signatures and date forms are replaced. ARCHITECTURE describes the two-repository topography instead of general platform details. The licence statement in PROJECT follows the README (code MIT), and the Zenodo link points to the public record. Outside the journal no document names the first editions as a collection any more. At the operator's request the knowledge documents and script READMEs that had been German were translated into English, as CLAUDE.md provides, while the journal stayed German.

Presentation layer. The organisation page links every corporate body, repositories to the location search and the others to the person search, and shows place and country in the heading line (`ZIMLAB/szd` `e7acd7d`).

Open. The RDF transformation in `ZIMLAB/szd` is being adapted for several identifiers in one `@ref` and for GND references with `https`. Until then `GetPersonlist` reads only the first token, and a corporate-body reference resolves only if it matches the index character for character. ONTOLOGY.md and `ontology/README.md` are revised in a separate session with English identifiers, and there the organisation index is still missing from the mapping of the TEI files. The root document `mail.md`, a mail text on the SZ-AAL/B correspondence from July 2026, has no function in the repository.

## 2026-09-23, dead person references and unlinked correspondence partners

Changed. In `SZDAUT.xml` four author references carried, beside the valid identifier, a second one that `c1a9a34e` had removed from the index as a GND duplicate in 2022, namely Michelangelo twice (1579 beside 194), Joachim Murat (1623 beside 1009) and Gounod (1617 beside 1588). The dead identifiers are deleted. From the candidate list of unlinked persons only the unambiguous cases are linked, meaning a `persName` without reference whose surname and forename equal the index entry exactly while no other entry carries the same name. This applies to the correspondence partners Kahn, Mayer, Süssland, Birman, Monath, Sambat and Garcés, each in the collective line of `SZDKOR.xml` and in their own Konvolut, plus pieces in `altmann-eva` and `zweig-lotte`. The persons without reference thereby go down from 354 to 347. Birman and Sambat stand in index and holdings with an initial only, and their entries are the only ones of that surname.

Open. Neydisser (`SZDPER.1026`) has been only a name variant of Lernet-Holenia (`SZDPER.818`) since `a108c6f3` of April 2025, but the library names the pseudonym's own GND. `SZDPER.1304` never existed, and what is meant is the Selbsthilfevereinigung der jüdischen Blinden in Deutschland, a corporate body without an entry in the organisation index. Seven correspondence partners carry a GND in `SZDKOR.xml` that their index entry lacks. Also with the operator are divergent forenames (Altmann, Miller, Bischoff), mentions in titles and running text, and Kuro Masu and Králík, whose envelope already points to another entry. The check script does not recognise identifiers with a letter suffix such as `SZDPER.2080a` as references.

## 2026-09-23, colour coding of the person index list evaluated

Changed. The colour coding of the archive list for the person index is read from the Word original, because it was lost in the text export. What follows unambiguously from the data is carried out. Kesten and Pilnjak are each merged into the entry with the valid GND after a check with the DNB (`merge_person_duplicates.py`, log extended), because 1185617155 does not exist and 1089928157 redirects to 118594397. The non-existent Kesten GND in `SZDKOR.xml` is replaced by 118561715. The persons Frenkel, Kaufmann and Tomaselli, marked yellow by the archive as wrongly unlinked, now point to their index entry in the Konvolute `frenkel-lotte`, `kaufmann-charlotte` and `zweig-lotte` and in `SZDKOR.xml`. Kaufmann appears in the data as Charlotte and in the index as Lotte, and the identification follows the archive's marking.

"Britain in Pictures", marked green by the archive as a corporate body, is added by hand to the organisation index as `SZDORG.67` and removed from the person index by `migrate_org_references.py`. The numbering continues instead of restarting, because the identifiers are part of the RDF URIs. Because the script rewrote its migration log, the older rows are put back in front from the Git history.

The knowledge documents are updated. [data-quality.md](data-quality.md) carries the colour coding as a source, the results and the open points in the section on the archive checkup, and the statements on organisation and person index in COLLECTIONS, PROJECT, README and the README of the organisation script are brought up to date. The organisation section in DATA.md still described `GetOrglist` as never called, which frontend commit `ef9a4ce` had made obsolete.

Open. Neumann, writer or architect, remains a question for the archive. With the operator are the entries "Filed as …", "Unidentified signatures" and "Zweig Family", the names marked bold and the question whether the unlinked names the archive wants removed leave the person index. `SZDKOR.xml` carries further person references with the placeholder `gnd/placeholder`. `SZDSTA.xml` has had no `geo` data since the data update of June 2021 (`1ed133c2`), so the new RDF of the locations has no coordinates. `ontology/reconciliation.ttl` for Klawiter rests on title matching with percentage values.

Open and planned as the next step, at the operator's suggestion, is a reconciliation script of its own. It adds Wikidata identifiers through the GND, meaning Wikidata P227, and writes only unambiguous hits automatically. It checks the existing GNDs at DNB or lobid for existence and redirects and reports contradictions to Wikidata. Entries without GND receive only a suggestion list, written hits carry their provenance, and places follow later. As of that day 521 persons have a GND but no Wikidata identifier, 220 persons have no GND, and none of the 67 corporate bodies carries a Wikidata identifier. For corporate bodies `szd-TORDF.xsl` also still lacks the output of `szd:wikidata`.

## 2026-09-23, first editions removed, staging ingest prepared

Decided. The operator abandoned the first editions (SZDPUB). Both versions, `data/Publication/SZDPUB.xml` and `data/Index/Erstveröffentlichungen/SZDPUB.xml`, are removed and remain in the Git history. They carried the same PID `o:szd.publikation`, differed in content and named no source. The object never existed in production, and the RDF transformation had no branch for it. The references in COLLECTIONS, DATA, ONTOLOGY and PROJECT are deleted. The total row of the collection statistics in DATA.md and the description of DATA.md in the README still contained SZDPUB and were corrected the same day.

Changed. The element-level comparison between this repository and `TEI_SOURCE` on staging gave the objects for the next staging ingest, the six holdings, the organisation index, three Konvolute and three new Konvolute from the source folder outside the repository. The package with checksums lies outside the repository under `Documents/PROJECTS/szd/ingest_staging_2026-09-23/`. Persons, locations, work index, Lebenskalender and the other Konvolute match staging.

Open. On staging `o:szd.publikation` can be deleted, and so can the orphaned `o:szd.korrespondenzen.ferencak-mirko-m`, whose only piece the new Konvolut `ferencak-mirko` carries more completely. The tagged Masereel theme page is not yet ingested on staging.

## 2026-09-22, duplicate pairs of the checkup decided

Decided. On 22 September 2026 the main agent instance decided the four open duplicate pairs of the checkup after delegation by the operator, revisably. For SZ-SHB/W3 `o:szd.359` stays and the byte-identical `o:szd.375` is deleted. For SZ-AP2/W-H206 `o:szd.2939` stays as the object in the newer cataloguing standard, and `o:szd.263` becomes dispensable once its signature and date are taken over. For Berger and Oppeln-Bronikowski the Konvolut identifier with `-von`, to which the index points, stays in each case and takes up the curated content of the sister identifier.

Changed. In the work index SZDMSK.299 points to `o:szd.359` instead of "Amerigo" `o:szd.358`, and SZDMSK.201 to `o:szd.2939`. The merged Konvolute lie, as with Ferenčak, in the source folder outside the repository, with direction `fromZweig`, titles after the title convention and, for Berger, signature SZ-SEF/B1 and facsimile `o:szd.1384`. Index and gallery anchors already point to the remaining identifiers.

Open. On GAMS the ingest of both Konvolute and of the work index, the deletion of `o:szd.375`, `o:szd.263` and of both sister Konvolute, and signature and date in `o:szd.2939` are pending. The sheet of SZ-AP2/W-H206 also lies as the first two images in `o:szd.220`.

## 2026-09-18 to 2026-09-20 integriert shared index stylesheet and organisations

- Source: `ef9a4ce`.
- Target: [rendering-architecture](rendering-architecture.md#indexes), [rdf-mapping](rdf-mapping.md#organisations).
- Result: `szd-Index.xsl` renders the four indexes with the former files as includes, the RDF writes `szd:Organisation` and resolves corporate-body references, and four query templates read `o:szd.organisation`. The work of 2026-09-18 was committed as one unit on 2026-09-20.

## 2026-09-18, superseded person identifiers, checkup notes moved out

Changed. The sixteen back-references of the organisation index to former entries of the person index carry `subtype="superseded"`, so that they can be told apart from the live cross-references `idno type="SZDSTA"`. `build_org_index.py` writes this form, and the README of the script folder explains it. The RDF transformation of the presentation layer outputs `dcterms:replaces` from it, pointing to the old person resource.

Decided. The archive-internal verification notes of the checkup of September 2026 lie under `Documents/PROJECTS/szd/checkup-2026-09/` outside the repository, and the pattern `reports/checkup-*/` is ignored. The durable result stands in [data-quality.md](data-quality.md) in the section on the archive checkup.

Checked. Person, location, work and organisation index were ingested on GAMS staging the same day. No holding points to a superseded person identifier any more, and the migration log of the organisation index matches the targets that the RDF harness of the presentation layer resolves for the library.

Open. The organisation index must be ingested again after the change. Most corporate bodies lack country and place, because they come from the person index. Proposed and not begun are a GND-to-Wikidata reconciliation for persons with a GND and without a Wikidata identifier, and a place list with GeoNames identifiers as a first step towards a places index, with the autographs as the starting holding. `data/derived/lebenskalender/` is untracked although the lanes contract provides the files there, and the delivered copy under `docs/lebenskalender/lanes/` has the same content.

## 2026-09-17 integriert findings of the archive check-up

- Source: `8ec067b`.
- Target: [rendering-architecture](rendering-architecture.md), [rdf-mapping](rdf-mapping.md#mapping-from-tei).
- Result: `printAuthor` handles partners that are organisations, the Konvolut page sorts undated pieces last, the extent row prints both measures, `term[@type='person_affected']` maps to `szd:affectedPerson`, and the person query matches the deployed datastream again.

## 2026-09-11 integriert frontend overhaul and timeline

- Source: inventory of 2026-09-11, decisions of 2026-09-11, `b616496`, `06382eb`, `3cb6596`, `c23f0c5`.
- Target: [specification](specification.md#frontend-principles), [rendering-architecture](rendering-architecture.md).
- Result: six packages covering usability, loading, CSS consolidation, entry and header structure, visible details and maintainability, the integrated timeline, the asset path derived from the stylesheet location and switches in the sticky header. The metadata rendering of the fixtures was byte-identical before and after the template extraction in both languages. The release reached staging, and a staging link of the timeline went to the project partners as information without approval.

## 2026-09-10 korrigiert recovery of the local clone from ZimLab and Konvolut mode

- Source: recovery of the local clone from ZimLab (state of 2026-06-16), `67fd924`, `a260ff4`.
- Target: [correspondence-gallery-architecture](correspondence-gallery-architecture.md).
- Result: the clone was restored from ZimLab, and the Konvolut mode, its knowledge document, its smoke test and the prototypes were written back from the session. An unpushed commit of 2026-06-19 and some June edits of the documentation were lost for good. The Konvolut mode groups by B shelfmark, the gallery gained IIIF thumbnails, collapsing of large groups and the list view switch, and the Konvolut title sheet was regenerated from the gallery data.

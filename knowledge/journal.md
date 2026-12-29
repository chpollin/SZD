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

The provenance of the knowledge base of both repositories, newest first. Each entry records one coherent step of the work, with what was found, decided, rejected and corrected. Current state lives in the documents listed in the [index](INDEX.md), open work in the [plan](plan.md).

The heading carries the date or the period and mostly a state word, `integriert` for integrated knowledge, `verworfen` for a rejected point, `korrigiert` for a correction and `verdichtet` for a compaction. The fields are Trigger, Found, Decided, Rejected, Corrected, Changed and Evidence, as far as they have content. A commit hash belongs to this repository unless the entry names gams-www or another one.

The entries up to 2026-12-24 were joined into milestones on 2026-12-29. Their full wording stands in Git, in this file at commit `0e41075b`. Earlier wordings of the presentation-layer entries up to 2026-10-28 are in the history of gams-www.

## 2026-12-29 integriert comparison after the ingest prepared

- Trigger: Mission Control asked to prepare everything so that the ingest can be checked at once and with few requests.
- Changed: `scripts/production_package/read_back.py` and its tests ([deployment architecture](deployment-architecture.md#reading-back-an-ingest)).
- Found: a trial that was meant to run on local files asked GAMS six times, three times each for the TEI and the RDF of `o:szd.klawiter`, because the files were missing and the script fetched what it did not find. It now asks no server without `--fetch`. The answers show that production serves the file from klawiter-rescue `4d2a1ce` and its RDF without any difference.
- Evidence: the comparison passes on the delivered files, names a single changed word in TEI and RDF, and recognises the state before the ingest.

## 2026-12-29 korrigiert knowledge base compared with sources outside the project

- Trigger: the operator asked again to curate and distil the knowledge base. The grounding was the part left out before.
- Found: an LLM agent compared the ontology, the [RiC-O proposal](RICO-EXTENSION-PROPOSAL.md) and the institutional facts with the published sources. The central objections were checked again in the RDF files of RiC-O 1.1, LRMer and CIDOC CRM 7.1.3, in the guidelines of RiC-AG and in the GND. Every term the ontology maps to exists as used, and no definition contradicts a mapping, so the ontology file is unchanged. The errors stood in the proposal.
- Corrected: in the proposal the sections of RiC-AG, a property RiC-O does not have, the use of `lrm:R7`, `lrm:R25` and `crm:E37`, and the meaning of EWA. In [project](project.md) the successor of RNA and the present name of the institute in Graz. Three passages of the [plan](plan.md) that named the ingest and two objects to delete imprecisely.
- Distilled: addresses of holding institutions that no longer answer ([plan](plan.md#organisation-and-location-index)) and five doubts about mappings for the operator's judgement ([plan](plan.md#ontology)).
- Not confirmed: the triple counts in the proposal, the takeover of the project lead in 2022 and the statements on Fotohof and on the funding. GAMS was not queried.
- Evidence: the link check of the knowledge base finds no fault. No person has checked the corrections.

## 2026-12-29 korrigiert knowledge base read by an independent agent and condensed

- Trigger: the operator asked to curate and distil the knowledge base (`/promptotyping curate and distill`).
- Found: an LLM agent without the reasoning of the author compared all documents with the data, the code and Git and named 25 points. Each was checked in the files before it was taken over. Several documents still announced steps that were finished on 2026-12-29, two sent a reader to an ingest of facsimiles the operator has declined, and [rdf-mapping](rdf-mapping.md) described version 2.1.0 of the ontology.
- Corrected: these passages, the terms the search data use ([ontology](ontology.md#data-sources)), the sorting of the catalogue lists ([testing](testing.md#cross-check-with-the-java-processor)) and checks of September that read like a verification by a person although nobody is recorded for them.
- Condensed: finished steps left the [plan](plan.md#production-ingest), and the entries of this day on the Klawiter file and on the ontology are joined below. The full wording stands in Git, in this file at commit `8149cf1e`.
- Proposed to the operator: three changes in `CLAUDE.md` and one in the README of gams-www ([plan](plan.md#changes-to-instruction-documents)).
- Not done: grounding against external sources and a new reading of GAMS. No person has checked the corrections.

## 2026-12-29 integriert Klawiter file for the next ingest

- Trigger: the operator asked to finish the Klawiter data and to close the remaining gaps that follow a clear pattern, before the ingest.
- Changed: `data/Klawiter/SZDKLA.xml` comes from klawiter-rescue `8179f0c` ([plan](plan.md#production-ingest)). It replaces the files from `b728810`, `fb82c17` and `f17be56`, none of which was ingested. It adds editors, contributors and series, reads days, months, volumes, numbers and towns as the Wiki states them, and marks pages that only refer to another one.
- Evidence: `check_data.py`, the unit, page and RDF tests and `szd_preflight.py` of klawiter-rescue pass with the file. LLM agents compared samples with the Wiki text, no person has.

## 2026-12-29 integriert one ontology under one address, finished for the ingest

- Trigger: the operator asked to use the GAMS address of the ontology directly, agreed to replace the three ontology files by the draft with one address, and asked to finish it for the ingest.
- Changed: `ontology/szd-ontology.ttl` is version 3.0.0 and joins `szdo:`, `nachlass:` and `grounds:` under `o:szd.ontology`. `nachlass-ontology.ttl`, `grounds.ttl` and the draft folder are removed, shapes, samples, assertions, scripts and the documentation page follow, and [ontology](ontology.md) is written anew. `ontology/build_gams_xml.py` writes the form GAMS serves, `ontology/check_search_data.py` compares the search data of all holdings with the ontology.
- Corrected: many definitions of the draft said what the name of a term promises and not what the search data hold. An agent without the reasoning of the author then named thirteen further points, among them a spoken reading described as a musical setting and a missing part-of relation for works in several parts.
- Decided: `isSubjectOf` loses its link to LRMer `R12i`, because that would type a study as a work while the data describe it as an edition. The ontology goes to GAMS with the rules on films and on the rejection by a person, by order of the operator, who has not judged the single definitions. They stay the work of agents until a person has.
- Found: two faults of the search data ([plan](plan.md#known-findings-without-a-planned-fix)).
- Evidence: `validate.py`, `check_alignment_owlrl.py` and both parts of `check_search_data.py` pass. The ontology file read back holds the triples of the Turtle file, and the stylesheet of GAMS renders it locally. GAMS still serves version 1.0.

## 2026-12-29 entschieden old branches deleted, two rules of the ontology settled for acceptance

- Trigger: the operator asked to finish the open points of the day, among them the deletion of the old branches.
- Decided: the operator approved the deletion. Deleted are `gams-www-split` (`deb9e74d`), `remove-unreleased-files` (`7bde0729`, also on GitHub), `archiv/master-2026-12-28` (`703638b1`) and `klawiter-one-entry` (`b9eb82e6`) in `SZD`, and `laptop-develop` (`041254c`) and `klawiter-one-entry` (`7ba1afd`) in `gams-www`. `server-gamsdev-snapshot-2026-09-11` stays on GitLab as the record of the staging server. The image on the archive branch is the same Git object as `data/Issue/Familienkorrespondenz/img/1.jpg`.
- Changed: `ontology/assertion-shapes.ttl` reports an assertion confirmed by rule that a person rejects. The description of the model names a film as a work of its own. Both follow the recommendation of the agent and are accepted or rejected with the ontology. `szd-ontology.ttl` is unchanged, so the file for GAMS stays valid.
- Evidence: `fx:invalid-rule-contested` in `ontology/assertion-fixtures.ttl` fails with the former shape and passes with the present one, `ontology/validate.py` passes.

## 2026-12-29 korrigiert knowledge documents compared with code and data

- Trigger: the operator asked for a curation of the knowledge base (`/promptotyping curate`, against the project). An agent compared the documents with code, data and Git, a second agent without the reasoning of the first read `ontology.md` and the Klawiter section of `rendering-architecture.md` against their sources. No person has checked the corrections.
- Corrected: works and holders carry `gnd:gndIdentifier`, not `szdo:gnd`; the search data link no place to GeoNames; the theme pages were missing in the table of the holdings; a carbon copy is a record; rule-confirmed assertions have a status of their own; which wiki pages the bibliography leaves out ([ontology](ontology.md), [rendering-architecture](rendering-architecture.md#klawiter-bibliography)). In the [plan](plan.md) `klawiter-one-entry` counts as merged, and the release history of `b7b629a` moved into the entry on that release.
- Doubted: whether a film is an expression or a work of its own, and whether an assertion confirmed by rule may stand against a person's rejection. Both wait for the operator in the [plan](plan.md#ontology).
- Evidence: `szd-TORDF.xsl` lines 637 to 822, `szd-klawiter.xsl` line 402, `ontology/assertion-shapes.ttl`, `ontology/materialise-confirmed.rq`, `ontology/validate.py`. External sources were not consulted.

## 2026-12-29 integriert rebuilt Klawiter file and frontend release in production

- Trigger: the operator ran the GAMS update and ingested the Klawiter file, the news page, the query and the glossary.
- Changed: the release `b7b629a` labels the issue of a Klawiter entry once (`8f2fc51`), takes the bibliography out of the top navigation (`4701dc0`), leads permalinks to their entry and indexes entries without a publication (`1c99105`), and links the values of an entry to the registers (`a5974d7`).
- Found: production serves gams-www `b7b629a`. The Klawiter file comes from klawiter-rescue `4d2a1ce` (`5f6389dc`, LF SHA-256 `3e879b67b079f4a0c04b587e4a527435c06ea57cb8e7a1353487ce99983774b8`), holds 7,106 publications and keeps all 5,054 identifiers of the file before. Its TEI equals the local file element by element, its RDF has the 72,738 triples of the local build. News page, query and glossary on GAMS agree with the package. Cirilo logged an error for the RDF in both ingests of the day, which was a 504 Gateway Time-out. The RDF was missing after the first and complete after the second.
- Corrected: the [ingest procedure](deployment-architecture.md#ingesting-tei-with-cirilo) named the cause of this message as unknown and took a renewed ingest for the remedy. Only the comparison with GAMS decides.
- Decided: the operator leaves the 17 facsimile objects as they are, does not ingest their packages and has deleted the 17 duplicates ([README of the repair](../scripts/facsimile_repair_2026_12_28/README.md#decision-of-29-december-2026)).
- Evidence: comparison by the coordinating session. A second session compared the TEI again, counted the publications in the RDF and read one view of the bibliography in both languages.

## 2026-12-29 korrigiert Klawiter permalinks ended at 404

- Trigger: check of the new Klawiter page in production after the GAMS update.
- Found: the served `szd-static.xsl`, `szd-klawiter.xsl` and `szd-Templates.xsl` equal gams-www `main` `6e49936`. The start page, one German and one Czech view and the autographs look as accepted. The permalink `https://gams.uni-graz.at/o:szd.klawiter#SZDKLA.212.1` ended at 404, a fault since the release `b7b629a` of 29 December. Before it a permalink stayed on the start page. The test had read the long address only.
- Changed: `js/klawiter.js` leads to the method address (gams-www `17ca4be`), and `klawiter.smoke.mjs` tests the short address.
- Evidence: the test fails on the former script and passes on the new one, the suites `unit` and `pages` pass. Production has the fault until the next GAMS update.

## 2026-12-29 integriert old branches dissolved

- Trigger: the operator asked for all old branches to be dissolved and everything to stand on the main branch.
- Changed: deleted because their content stands completely on the main branch, in `SZD` on GitHub `chore/frontmatter-migration` (`aa1c2eae`), in `gams-www` `backup/develop-before-rebase-2026-12-09` (`75e418c`) and `wip-review-fixes` (`bb3bc67`), in klawiter-rescue on GitHub `wikidata-link-rule` (`eb16dad`). `gams-www-split` (`ab451ca5`) was already gone from GitHub.
- Changed: `.gitignore` holds both ignore rules of `remove-unreleased-files`, for the print volumes before and for the mail draft now.
- Evidence: comparison of every commit and every added line with the main branch. The remaining branches wait for the operator.

## 2026-12-29 verdichtet journal condensed after a comparison with the topic documents

- Trigger: the operator asked for the journal to be condensed after its facts are carried into the topic documents.
- Changed: statements that stood only here went into [plan](plan.md), [testing](testing.md), [rendering-architecture](rendering-architecture.md), [rdf-mapping](rdf-mapping.md) and [lebenskalender-lanes](lebenskalender-lanes.md).
- Corrected: the specification still waited for `thirdParty` in the data, which have held it since 2026-12-28. Plan, specification and timeline document still named a partner review as pending before the timeline is published, although the operator alone decides that since 2026-12-28. A link in [deployment-architecture](deployment-architecture.md#delivery-folders-of-the-facsimile-objects) on the IIIF labels led to the wrong section.
- Evidence: starting state `0e41075b`.

## 2026-12-29 integriert next Klawiter file rebuilt, branches compared

- Trigger: the operator ended the pause. Earlier instructions, relayed by the coordinating session, asked for a leaner Klawiter file with links to the registers of this site and for the old branches to be cleaned up.
- Changed: `data/Klawiter/SZDKLA.xml` comes from klawiter-rescue `4d2a1ce`. The instructions of the ingest package name the website release as the first step.
- Changed: the branches `ingest-2026-12-28` (`8bebf7dc`) and `ontology-assertion-layer` (`785637c9`) are deleted, both contained in `master`. The others stood with a recommendation in the plan and are deleted since ([entry](#2026-12-29-entschieden-old-branches-deleted-two-rules-of-the-ontology-settled-for-acceptance)).
- Evidence: `check_data.py`, the unit and page tests and `tordf-klawiter.smoke.mjs` pass with the new file. Its RDF differs from that of the version of 2026-12-28 only in added search text.

## 2026-12-29 integriert test of the Klawiter search data repaired, work paused

- Trigger: a review of klawiter-rescue by an independent LLM agent, and the operator's wish to pause all work.
- Corrected: `local-test-build/test/tordf-klawiter.smoke.mjs` demanded more than 300 entries without a publication and would have failed on the next Klawiter file. It now counts them in the file and fails when one is missing.
- Found: the whole suite `rdf` was stopped for the pause before it had finished, and only the Klawiter test had run.
- Evidence: `83e9f3e2`.

## 2026-12-28 verworfen registration at w3id.org and approval by the archive

- Trigger: operator decisions of 2026-12-28, passed on by the coordinating session.
- Decided: the namespaces are not registered at w3id.org, and nobody proposes it again. What goes online is the operator's decision alone, and no approval by the archive is asked for or followed up.
- Changed: `ontology/w3id/` with the redirect files and the text of the application is removed, with the open points on both questions. `nachlass:` and `grounds:` still stand under w3id.org and answer with 404 ([plan](plan.md#ontology)).
- Evidence: `ontology/w3id/` no longer exists.

## 2026-12-28 integriert next Klawiter file replaced

- Trigger: operator instruction to correct the known errors of the Klawiter data and to prepare an application for the namespaces, which the entry above withdraws.
- Corrected: the file committed a few hours earlier (`6f39dfbc`) lacked 84 identifiers that production serves. The comparison with the file in production showed it before any ingest. The export of klawiter-rescue now stops in that case.
- Changed: `data/Klawiter/SZDKLA.xml` came from klawiter-rescue `b944786`, which the rebuild of 2026-12-29 replaced.
- Evidence: `check_data.py`, the script tests and `pipeline/szd_preflight.py` of klawiter-rescue against `1d920a1c`.

## 2026-12-28 integriert superseded scripts, a timeline prototype and the handoff inbox removed

- Trigger: operator decision after the review recorded in the entry below.
- Changed: four things are gone, each with its reason.
  - `scripts/iiif_structure_labels/` and `prepare_iiif_repairs.py`, because viewer XML creates a new object. The METS packages of `scripts/facsimile_repair_2026_12_28/` replace them.
  - `scripts/generate_instances.py`, because it would have overwritten the curated `ontology/sample-instances.ttl`.
  - The prototype `local-test-build/proto/zeitleiste-lanes.*`, superseded by the view behind the switch in gams-www.
  - `knowledge/handoff.md`. Its one point, the provenance of agent proposals in the project ODD, stands in the [plan](plan.md#data-questions), where incoming points now go directly.
- Changed: the local worktrees `SZD-ontology`, `SZD-remove` and `SZD-split` are removed.
- Decided: both versions of `szd_pipeline.py` stay. The larger one repeats most of the smaller one and adds steps of its own, and only the smaller one has a guide.
- Evidence: the reason for METS stands in the [README of the repair](../scripts/facsimile_repair_2026_12_28/README.md#why-mets).

## 2026-12-28 integriert staging tools removed and doubled passages merged

- Trigger: the operator asked what is overbuilt or redundant and to remove it. Two LLM agents read the repository for it, and the main agent checked their findings in the files.
- Changed: `scripts/staging_package/` and the staging parts of the harness are removed, because staging is out of use. The production package builder took over what it had imported from there and requires `--base`, which now also chooses the theme pages in place of a fixed list. `rdf-staging.mjs` became `rdf-production.mjs` and fails when it compared no object or misses a named one.
- Corrected: a review by an LLM agent without the reasoning of the author found an open point on the theme pages that had left the plan unsolved, four links to places without the content, and two sentences that said more about production than had been read.
- Evidence: a package built with `--base e1b156fa` before and after the takeover was identical byte for byte. The frontend, RDF and script tests of [testing](testing.md) pass.

## 2026-12-28 integriert permalinks and search data of the Klawiter entries

- Trigger: a check whether every Klawiter entry can be reached from a search hit and from its permalink.
- Found: a permalink opened the start page of the bibliography and stayed there, because only the category views hold entries. The search data lacked the entries from which no publication was read.
- Changed: `szd-klawiter.xsl` and `js/klawiter.js` lead a permalink on to its entry ([rendering-architecture](rendering-architecture.md#klawiter-bibliography)), and `szd-TORDF.xsl` writes the missing entries ([rdf-mapping](rdf-mapping.md#klawiter-bibliography)).
- Corrected: a review by an LLM agent without the reasoning of the author found that a Cirilo log counts an object as refreshed although its RDF failed, that the plan did not name the second release of the day, and that the documents named wrong commands for the Klawiter tests. Not grounded in outside sources.
- Evidence: gams-www `1c99105`, `klawiter.smoke.mjs`, `tordf-klawiter.smoke.mjs`, data from klawiter-rescue `567ecd2`.

## 2026-12-28 korrigiert knowledge curated against the project and by a fresh review

- Trigger: operator instruction to curate the knowledge base. An LLM agent that did not know the reasoning of the authors reviewed it, and the main agent checked the findings used here in the files. Nothing was grounded in outside sources, and no live page was opened.
- Corrected: two script READMEs told the operator to ingest viewer XML into existing facsimile objects, which creates duplicates. Staging was still described as the route, finished corrections as pending, and the search as working although production answers HTTP 500. Single letters were said to be found by the person search, although no query reads the Konvolute.
- Corrected: the hygiene test compared the German and the English page only for ids of the form `SZDXXX.1`, so on Konvolut and Klawiter pages it compared nothing. It now reads ids such as `SZDKLA.3.1`.
- Decided: the bibliography leaves the top navigation, where it stood beside the menu "Index" since 2026-12-19 (operator).
- Changed: finished staging steps, refactoring phases 1, 2 and 4 and the list of Klawiter errors left the [plan](plan.md). The open cases of that list stand in the journal of klawiter-rescue.
- Evidence: `page-hygiene.smoke.mjs`, gams-www `4701dc0`.

## 2026-12-28 integriert refactoring of the presentation layer

- Trigger: operator decision to review, refactor, improve and test the whole frontend before the GAMS update, to remove dead code and to document it. Reviews of the page templates, of CSS and JavaScript and of the RDF stylesheet preceded the work.
- Changed: the shared modules, the page behaviour and the search data are described in [rendering-architecture](rendering-architecture.md#the-template-library), [search-architecture](search-architecture.md) and [rdf-mapping](rdf-mapping.md). No query reads the Konvolute, so they needed no ingest for the changed search data.
- Found: titles with an umlaut stood after Z on GAMS, which only the comparison with Saxon for Java showed ([testing](testing.md#cross-check-with-the-java-processor)). Thirteen jump targets of the correspondence index have no section in the gallery, because index and facsimile metadata spell the name differently ([plan](plan.md#known-findings-without-a-planned-fix)).
- Corrected: after the release the operator found the notice of the Klawiter page too large and its rules too many. Both are reduced.
- Evidence: Saxon-HE 9.5 from Cirilo renders every page of the snapshot with the same content as SaxonJS and gives the same triples for every file of the ingest package. `run-all.mjs` passes for unit, pages and RDF, the two `proto` tests are skipped because their pages are built by hand. A comparison of all triples shows only the named corrections. Main page types were seen in the browser at 1280 px, some also at 360 px, and four were printed to PDF. gams-www `develop` `e655020` merged into `main` as `7f936ad`. GAMS update and ingest of all TEI files on the same day, without an error in the log.

## 2026-12-28 integriert RDF corrections, frontend release and clean-up

- Trigger: operator decision on a list of improvements, given while the first folders were already being ingested. The branch `frontend-final` came from the backup of the second machine and joins `develop`.
- Found: no repository name in the present data was tagged with a wrong language, but seven repositories had lost their German name. `content-visibility` on the detail lists shifted anchor targets and was therefore limited to the registers.
- Changed: `szd-TORDF.xsl` writes the scribe and the repository names in the language of the source, and the provenance of the autographs and the name variants of an author into the full text. Accessibility changes stand in [rendering-architecture](rendering-architecture.md#collapsible-entries-and-long-registers). Unused libraries, scripts, icons and images are deleted.
- Corrected: blanks at the end of four `xml:id` in `meulenhoff` and `meyer-richard`, the crossed English definitions of the [glossary](data-quality.md#glossary), and errors of language and spacing on theme page 6. `entity-links.smoke.mjs` had expected no sender for a letter between third parties and now reads the sender from the names, as the page template does.
- Evidence: gams-www `develop` merged into `main` as `55f95e9`. The golden and smoke tests of the RDF cover the four corrections, and the unit, prototype and page tests passed.

## 2026-12-28 integriert production ingest package without staging

- Trigger: operator decisions of 2026-12-28. Staging is out of use, the Klawiter authors become searchable, missing scans and the news page are updated, and the operator checks the remaining corrections himself.
- Found: five viewer files beside the original scans name the PID of another object. The facsimile packages therefore take PID and page structure from the METS that GAMS serves.
- Changed: `thirdParty` stands in the Konvolute. The images of the theme pages name their datastream on GAMS, so that Cirilo no longer looks for a local file. Two persons of the news page without an index entry are plain names, because their link led to an empty search. `szd-TORDF.xsl` resolves the authors of the Klawiter author pages.
- Evidence: [facsimile_repair_2026_12_28](../scripts/facsimile_repair_2026_12_28/README.md#evidence), [plan](plan.md#production-ingest).

## 2026-12-27 integriert SZDO 2.2.0, `nachlass:` 0.4.0 and `grounds:` 0.2.0

- Trigger: operator decision to merge the branch `ontology-assertion-layer`, to publish the ontology under CC BY 4.0 and to choose a well-founded namespace for the assertion module.
- Decided: the module moves to `https://w3id.org/grounds#` with the prefix `grounds:`, because an assertion attaches to any resource with an IRI, `nla:` is in use for the National Library of Australia, and a community module should not depend on a pre-1.0 template. Status and gap kinds become concepts of the module, `nla:grounds` becomes `grounds:rationale`. Code and scripts stay under MIT.
- Decided: both lines had repaired SZDO 2.0.0 independently. The merge keeps the OWL 2 DL profile, the complete alignment and the ABox questions of `master`, and the record, instantiation and holder model, the assertion module and SHACL without inference of the branch. Where they contradicted each other, a repository is an agent, an ensemble and a bundle are record sets, `scribalHand` belongs to a carrier, METS and IIIF documents are no instantiations, and the record types are no longer disjoint. Version numbers continue above both lines, because each had used 2.1.0 and 0.3.0 for a different state.
- Changed: `ontology/reconciliation.ttl` is retired in favour of `klawiter-assertions.ttl`, and the exception for `SZDPER.2321` leaves `check_data.py`.
- Evidence: `python ontology/validate.py` reports no errors and two known glossary warnings. `check_alignment_owlrl.py --fetch` finds no contradiction with the full RiC-O 1.1, LRMer and CIDOC CRM 7.1.3 vocabularies. `check_data.py` and `pytest scripts` pass.

## 2026-12-25 integriert epics and user stories of the site

- Trigger: operator instruction that the specification of every project holds epics and user stories in the sense of Scholar-Centred Design.
- Changed: [specification](specification.md#epics-and-user-stories) holds three kinds of researcher, five research questions and their stories, each with an acceptance criterion and a statement on what the site does today. Needs already described in neighbouring projects are linked.
- Found: sources beside the events of a life (US-10) are not met, because the view is switched off.
- Evidence: every wording is an agent's proposal, and no researcher has confirmed one. The statements on the present state rest on reading gams-www at `041254c`. No page was opened and no test was run.

## 2026-12-24 verdichtet requirements for letters, rules for imports and boundary of the ontology

- Trigger: operator commissions to curate and distil after the data corrections and the ontology repair of these days.
- Decided: two artefacts share the namespace `o:szd.ontology#`, the formal ontology and the search data of `szd-TORDF.xsl`, and each is checked on its own ([specification](specification.md#estate-ontology-and-live-rdf-projection-distilled-2026-12-24)). The requirements derived there and [for persons and organisations](specification.md#persons-and-organisations-on-the-pages) are proposals until the operator adopts them.
- Changed: the forms of sender and recipient, the rules for authority references and the recurring import errors stand in [collections](collections.md#sender-and-recipient-of-a-letter), [data-model](data-model.md#authority-references) and [data-quality](data-quality.md#import-errors-in-the-konvolut-records). No document was added, because each finding had a responsible one.
- Corrected: four statements of the knowledge base.
  - data-quality called a date after 1942 on a piece with Zweig as recipient impossible. The facsimile of `SZDKOR.cohen-betty.1` carries 27 June 1944. The writer had read "The World of Yesterday" and seems not to have known of his death (reading of an agent). The rule now holds for pieces by Zweig alone.
  - collections stated that `correspDesc/@type` follows the sender, which the Konvolut files did not bear out.
  - The conformance of gams-www `041254c` to the ontology was overstated in rdf-mapping and plan.
  - The plan listed the century corrections and the white space in references as open although both were done, and the timeline document described letters after 1950 that no longer existed.
- Corrected: `set_direction.py` finds Zweig in every form of reference, does not treat a record that names him without number as one between third parties, and writes files in one step. On the data of that day the result was the same as before.
- Evidence: `55693518`, `8515c4c9`, `7fbff183`, `6007a1e3`, `test_set_direction.py`. The complete harness run on gams-www `9352e81` passed for unit, pages and RDF, two prototype tests were skipped. An LLM agent with a fresh context reviewed the documents. Nothing was grounded against outside sources.

## 2026-12-24 korrigiert estate ontology in OWL 2 DL and Klawiter delivery

- Trigger: an audit of the estate ontology, of the live `szd-TORDF.xsl` and of the Klawiter vocabularies by three subagents, the operator's go to repair the core of the ontology, an independent read-only review, and the data pass in klawiter-rescue (`949eea4`).
- Corrected: `szdo:` 2.1.0 and `nachlass:` 0.3.0 remove the violations of OWL 2 DL, replace invented `lrm:Work` IRIs by the official element numbers, remove the non-existent `rico:hasOrHadContributor`, turn conflicting RiC-O equivalences into subclass and subproperty relations and give `szdo:EssayCollection` the PID `o:szd.aufsatzablage` ([ontology](ontology.md#versions)).
- Decided: `szdo:name` becomes an active property again and Shape 7 accepts it, which settles the conflict with gams-www `041254c`. `szd-Glossary.xml` keeps the non-standard `skos:Schema`, because `szd-static.xsl` matches it.
- Changed: `ontology/validate.py` checks the OWL 2 DL profile and runs a reasoner with a planted clash as self-test. `gams/query/fulltext_search.sparql` extends `?d` with `szd:dateOfPublication` (`cdd600e2`). Klawiter contributors carry an explicit type and `cmn` maps to `chi` (gams-www `041254c`).
- Evidence: `5213f05a`, `65befa5f`, `python ontology/validate.py` without errors. `tordf.strict.mjs` shows the RDF of the six other holdings byte-identical to gams-www `e2b13a5`.

## 2026-12-23 to 2026-12-24 korrigiert persons, correspondents and direction of the letters

- Trigger: the evaluation of 2026-12-23 with the operator's confirmation of its proposals, a comparison of every GND number with its record at lobid.org, and the facsimiles of letters whose record contradicted its title, read by an agent. The operator commissioned research and entry, the archive was not asked.
- Found: the images confirm the titles. An import had set Stefan Zweig as sender and the name of the Konvolut as recipient, often with forename and surname exchanged, and had split names of firms into forename and surname.
- Decided for the person index: life dates of new entries come from the DNB record. The three library records of Johann VI. take the current number like the index entry, although only the entry was named in the proposal. The forename of `SZDPER.2195` stays "Dietmar" as in the archive, where the DNB has "Detmar". Undifferentiated name records of the DNB are not entered.
- Decided for the direction: only clear cases are corrected (operator). A letter between third parties gets `thirdParty`. The page reads the sender from the names, so a missing or new value can no longer hide it, and the value serves the arrow tooltip alone. The data waited for the release of 2026-12-28, because the stylesheets then in production would have printed "unbekannt" as sender.
- Rejected: `toZweig` for letters between third parties, proposed earlier the same day, because it states something false.
- Rejected: removing the numbers beside "Unidentified" participants. Several fit a second signatory, such as Ernst Lothar beside his brother Hans Müller-Einigen, so the name is missing and the number probably right.
- Corrected: numbers of someone else, merged numbers, references that listed several persons of one surname, and dates in the 21st century although the source gives a two-digit year. Every one of these letters was written before 1942, because Stefan Zweig is a party or the text and signature name the year.
- Corrected in single cases:
  - `SZDPER.1849` is Jaume Brossa and no longer the artist Joan Brossa, who was born after the letter was written.
  - "R. Galatti" is the lawyer Rudolf Gallati of Glarus, and Hedwig Braun is the writer Hedwig Rossi, whose GND record names her birth name.
  - `SZDKOR.917` names the jurist Hugo Wolf, and `SZDPER.828` (Lilien) died in 1925 instead of 1935, both with the operator's confirmation.
  - `SZDKOR.lilien-ephraim-mose.117` stayed unchanged at first, because its date of 1933 rules Lilien out as sender.
  - `SZDKOR.meyer-richard.1` was taken out of the direction run again, because its page became worse.
- Corrected after independent reviews: one wrong assignment, and roles still reversed, among them three letters by Romain Rolland, a card by Katharina Kippenberg to Friderike Zweig, and letters of the Konvolut `unidentified` that Stefan Zweig signed. They were checked on the image by an agent. Six identifications rest on name and period only ([plan](plan.md#person-index)).
- Changed: records of one facsimile that contradicted each other now merge on the timeline, and the correspondence index lists a firm that only received letters.
- Evidence: [register_2026_12_23](../scripts/register_2026_12_23/README.md), [gnd_2026_12_24](../scripts/gnd_2026_12_24/README.md) and [richtung_2026_12_24](../scripts/richtung_2026_12_24/README.md) with their logs, state before the direction run `93b38780`, gams-www `9352e81`. `apply_register.py --verify` and `set_direction.py --verify` fail on the states before and pass after. Every distinct combination of sender, recipient and direction was rendered with the old and the new template.

## 2026-12-23 to 2026-12-24 integriert links, data basket and timeline lanes tested

- Trigger: an evaluation of the live site and of both repositories on 2026-12-23, which found no test for person, location, work and menu links.
- Changed: a person without exactly one index entry is plain text on every page, where the search link had named no person. A location whose GND belongs to two entries keeps the name of the record, where `SZDAUT.519` and `SZDAUT.520` had an empty link ([rendering-architecture](rendering-architecture.md#entity-resolution-and-search-links)). Only the first news item with a number gets the `id`, because production keeps the double number by the operator decision of 2026-10-13. The lane tests build into a temporary folder and report a stale copy.
- Corrected: the data basket had stored the identifier of the repository for search hits (`SZDSTA.42`), no location and shelfmark for autographs, and the later owner of a book as its location (`SZDBIB.339`).
- Evidence: `entity-links`, `index-links`, `search-links`, `navigation-links`, `tordf-index` and `databasket-entries` under `local-test-build/test/`. Each new test was checked once against planted faults. A skipped test now fails `run-all.mjs`, except for the prototypes. The lanes generated from the data of `7b00cd3` equal the former copy, so later data corrections alone explain the difference.

## 2026-12-23 korrigiert merge of gams-www-split and knowledge compared with code and data

- Trigger: `gams-www-split` with the joint knowledge base, the harness and the Klawiter bibliography met `master` with the audit corrections of 2026-10-13. The operator then commissioned a curation of the documentation.
- Corrected: `GetPersonlist` splits on whitespace, so a leading space in `@ref` loses no person in the RDF, only the GND link on the index page. The Aufsatzablage has its own renderer `szd-Essays.xsl`. A letter by Zweig without contributor appears in the catch-all group of the gallery instead of disappearing. Not every collection object has a facsimile. The paths of the CSV mapping lacked `sourceDesc/msDesc`.
- Decided: the superseded `SZDPER` identifiers in the organisation index stay, because the RDF emits them as `dcterms:replaces` and no TEI file refers to them.
- Changed: taken over from notes outside the repositories are the invariants of a facsimile delivery folder, the classes of the archive checkup and the three conditions of the Klawiter integration.
- Evidence: `check_data.py` without an unexpected finding. Three lane tests failed on both parents of the merge, because generated files were absent. Claims were read against the files, and no page was rendered.

## 2026-12-12 Source recovery experiment

- Trigger: the separate local project `szd-rico-evaluation` at `be4f355` tested description recovery against this checkout at `e7838ac5`. The [schema questions](ontology.md#competency-questions) and [fixture checks](ontology.md#validation) establish structural conditions, source tests ask which distinctions can be retrieved.
- Found: in [AK.31](../data/Correspondence/konvolute/szd.korrespondenzen.bull-wolfgang.xml#L74) the uncertainty note sits outside the sender field. The positive test requires the sent relation, the person reference and the note in one description, and removing the target edge or the note fails it. The scope of the uncertainty is an archival question. The qualified relation test uses a local convention for roles. The result leaves the need for additional vocabulary open.
- Found: a local XML identifier can repeat across files. The [calendar exporter](../scripts/lebenskalender_lanes/build_lanes.py) appends the file slug for affected rows, which resolves the apparent join loss and changes no GAMS PID.
- Evidence: `be4f355` of `szd-rico-evaluation`. No ontology, source data or publication output changed.

## 2026-12-12 Selection by bibliographic relation

An agent reproduced the [candidate comparison](ontology.md#comparing-candidate-sets-for-publication-history) at `f2aaaf4a` with a one-to-one join of 119 work and page pairs. Of 14 pairs dated 1934–1942, each of the first two criteria selected 13, with 12 in common. The retrospective type rule selected exactly the same pairs as the LLM review in that interval. Across all years the rule retained 105 pairs, including all 69 supported by the LLM agent and 36 others. The review recorded 29 doubts and 21 rejections across the full set. These are selection differences among proposals. No human adjudication or independent test of the retrospective rule took place.

## 2026-12-11 to 2026-12-12 integriert assertion module and RiC-O extension proposal on a branch

This work stood on the branch `ontology-assertion-layer`. Its version numbers (2.1.0, 2.1.1, 0.3.0, 0.3.1) and the prefix `nla:` were never published, see the entry of 2026-12-27.

- Found: on SZDO 2.0.0 a closure over the full RiC-O 1.1, LRMer and CIDOC CRM 7.1.3 vocabularies inferred collections and works as records, repositories as places and an organisation sender as person and group.
- Changed: equivalences became subproperties, repositories agents, Konvolute and bundles record sets, carriers instantiations. A new assertion module holds statements with producer, evidence, status and kind of not-knowing and replaces certainty and date evidence at the object. Only a person confirms, rejects or releases, and only a rule program a person validated confirms by rule.
- Changed: the [RiC-O extension proposal](RICO-EXTENSION-PROPOSAL.md) separates replaceable wrappers and terms with conceptual defects from five genuine extensions of RiC-O 1.1 and grounds them in four cases of the SZD data.
- Found: the 119 Klawiter links of the title matcher had stood in `ontology/reconciliation.ttl` as facts. An LLM agent compared titles and descriptions on 2026-12-11 and judged 61 of the 109 manifestation links plausible, 28 doubtful and 20 wrong. Of the 10 secondary-literature links it found 8 to be editions of Zweig's own books, one wrong and one doubtful. The links are now proposals with that review attached and no change of status.
- Corrected: the first version of the module let a proposal remove a confirmed fact and any deterministic script confirm by rule. A second independent review of `737d6b45` to `63b5fa1e` surfaced 15 defects, among them invented statuses, letters mislabelled as enclosures and a contradiction on `scribalHand`, all fixed in `1284584e`.
- Changed: the ontology site has three generated pages with vendored D3 and no request to a CDN (`f1b14123`, `18f5ad35`). `CITATION.cff` states both licences. The dangling `SZDPER.2321` of theme page 8 was a known exception of the branch, because `master` had repointed it to `SZDPER.2329` (`74e08d03`).
- Evidence: `ontology/validate.py` and `ontology/check_alignment_owlrl.py` pass. OWL RL is evidence and no proof for OWL DL. A survey of further RiC-O extensions and the full reading of Giagnolini et al. (2025) were not done ([plan](plan.md#ontology)).

## 2026-10-28 integriert knowledge bases of both repositories

- Trigger: everything GAMS does not serve moved from gams-www into the data repository. The knowledge bases of both repositories and a reading of the Cirilo datastreams on staging and production on 2026-10-28 were the sources.
- Decided: `szd-TORDF.xsl` stays in gams-www, because `cirilo:TEI.szd/TORDF` redirects to its served copy on each instance. `szd-TOMETS.xsl` is replaced by a byte copy of the inline production datastream.
- Changed: the two knowledge bases are one, with lowercase kebab-case file names and `INDEX.md` as entry point. The harness lies in `local-test-build/`, the SPARQL templates in `gams/query/`.
- Found: the former knowledge bases named different project leads ([plan](plan.md#data-questions)). gams-www writes English commit messages since 2026-10-09, while the data repository sets its commit language in its `CLAUDE.md`.
- Evidence: a mechanical check resolved every relative link and anchor of the knowledge documents.

## 2026-09-28 to 2026-10-21 integriert refactoring phases 0 and 4 and part of phase 1

- Trigger: operator decisions on index filing (2026-09-28) and on a refactoring plan in four phases with seven settings (2026-09-29), and the commission of 2026-10-21 for phase 1 and the data basket.
- Decided: indexes file after DIN 5007-1. The sort had depended on the processor before, a language collation in SaxonJS and, inferred from the processor defaults, codepoint order on GAMS. The letter edition stays a prototype.
- Changed: phase 0 built the test net with snapshot driver, fixtures that hold only GAMS inputs, strict mode and triple diff of the RDF. Phase 4 gave the scripts shared helpers and `check_data.py`, which freezes the open findings as known exceptions so that only a new finding fails. Phase 1 corrected the RDF and extent texts, gave organisation hits their own block and freed the data basket from DataTables, Buttons and pdfmake.
- Found: SaxonJS 2.7 rejects two sort keys that call `current-grouping-key()` (XTDE1071), which the Saxon of GAMS renders, so the harness joins the keys in its copy. The person index writes names such as that of `SZDPER.21` decomposed, which the name search never found before it normalised to NFC.
- Corrected: the report of 2026-09-28 that the page tests passed held only against stale fixtures. The staging package had counted answers other than a redirect, 400 or 404 as new objects.
- Decided: NFC, correspondence dates after 1950 and whitespace in `@ref` only warned in `check_data.py`, because the operator had not decided them.
- Evidence: gams-www `d6e5e1d`, `933b075`, `6fbb1fb`, `05c97d9`, `cee7391` to `baa1046`, `aeeedec`, `9325258`. Data repository `493ee5fa`, `a0512b1b`, `f78b8b2f`, `deb763d1`, `25857564`, `2198922e`, `f6ff1bb0`, `d716d5bd`, `e44e641f`. The strict RDF comparison differed only at the intended lines, and the basket was checked in Chrome at desktop and phone width in both languages.

## 2026-10-15 korrigiert test scope, asset caching and image downloads

- Trigger: a reported broken menu and a failing image ZIP, and the operator's correction that cache and download changes do not affect RDF and must not trigger its builds.
- Found: fresh HTML with the CSS from before the Bootstrap layer migration reproduces the broken menu. Production sent no explicit Cache-Control header. The ZIP failed independently, because the manifest of `o:szd.260` points at raw GAMS datastreams without CORS permission, while the SZD alias serves the same paths directly.
- Changed: project CSS and JavaScript carry one release value, and the older tokens import stays for cached old page heads ([deployment-architecture](deployment-architecture.md#asset-releases-and-cache-headers)). The downloader maps only known production GAMS paths to the SZD alias, so external services and staging addresses keep theirs.
- Decided: `test:frontend` and `test:data` are separate, `npm test` stays for shared rendering or dependency changes, and unknown code selects both areas ([testing](testing.md#rule)).
- Corrected: independent reviews found that invalid suite names did not fail and that renamed files lost one of their scopes.
- Evidence: `npm run test:scope`, `asset-version.smoke.mjs`, `iiif-download.smoke.mjs`. A ZIP of `o:szd.260` built in the browser held two images equal to the originals byte for byte. The harness run after the integration into `develop` failed only on the duplicate `miscellaneous.2` of the English news fixture, which unchanged gams-www `4c0554a` shows as well. Edge was not tested.

## 2026-10-13 integriert audit of the live site and its corrections

- Trigger: a read-only audit of production and staging and the operator's ingests of that day.
- Found: production served the current stylesheets, but parts of the ingested data predated the data repository, five `TORDF` references pointed to the retired host glossa and four objects lacked RDF. Theme page 8 failed in Cirilo because its title image was referenced with `file:///img/`.
- Changed: the operator set the references and ingested indexes, holdings and theme pages again. Their RDF matched the local build triple by triple except where the ingest was still running. gams-www received corrections of links, language fallbacks, serialisation, alt texts and the search renderer.
- Decided: the Aufsatzablage entry with the empty id `SZDESS.` is no duplicate, its row in the source table had no ID. It takes the next free number `SZDESS.624`, because the ids run without gap and are never renumbered.
- Corrected in the data, where the repository evidences the value: dead object references, with the PIDs of theme page 2 identified by image files and an image match, news numbering, links and typos of the theme pages, eleven Konvolut dates in 2027 to 2030, and 22 runs of double-encoded UTF-8 that the repair of 2026-09-29 had left in mixed text nodes.
- Evidence: `5a42fa9e`, `page-hygiene.smoke.mjs`, `check-instance.py`, and the logs under `scripts/audit_2026_10_13_teil2/`, `scripts/referenzen_2026_10_13/`, `scripts/datenkorrektur_2026_10_13/` and `scripts/encoding_reparatur_2026_10_13/`. Every encoding repair gives back the original when damaged again.

## 2026-09-30 to 2026-10-09 integriert production go-live, theme page 8 and knowledge by function

- Trigger: the operator took the frontend overhaul into production on 2026-10-09.
- Decided: development runs on `develop`, `main` carries the published state and is never rewritten, because the GAMS updater only moves forward ([deployment-architecture](deployment-architecture.md#release-flow)). The timeline is switched off by `timelineView`. Commit messages of gams-www are English, where the former `AGENTS.md` had asked for German ones.
- Changed: theme page 8 is linked first in the menu and read by person and full-text search. The documents of gams-www are ordered by function.
- Corrected: statements the code no longer supported left the documents, among them the live timeline and the namespaces `dcterms:partOf` and `owl:sameAs`. The live check corrected news images, the jump bar for digits and the footer link to Salzburg.
- Found: three index objects that reference include files kept serving the output from before the release, which suggests that GAMS does not notice changes in included stylesheets. Two Cirilo refreshes of `o:szd.thema.8` logged a UTF-8 error and left its `TEI_SOURCE` unchanged.
- Evidence: gams-www `2ea2145`, `329ad7c`, `6f47a8d`, `f5edb52`, `5baf289`, `0dbcef3`, `ee8ee90`. The finding inventory of 2026-09-11 and the older session narratives are kept only at `ee8ee90`.

## 2026-09-22 to 2026-09-24 integriert complete Konvolute, cleaned indexes and first staging packages

- Trigger: the archive checkup of September 2026, its colour-coded list for the person index, and the preparation of a staging ingest.
- Decided by the operator: the first editions (SZDPUB) are abandoned. Both versions carried the same PID `o:szd.publikation`, differed in content and named no source, the object never existed in production, and the RDF transformation had no branch for it. They remain in the Git history.
- Decided by the operator: persons without any reference leave the index after a deterministic check, "England" becomes "Großbritannien" in both indexes, because the country switch showed two groups for one country, and the news entries are not ingested on staging.
- Decided by the main agent on 2026-09-22 after delegation by the operator, revisably: for SZ-SHB/W3 `o:szd.359` stays and the byte-identical `o:szd.375` is deleted. For SZ-AP2/W-H206 `o:szd.2939` stays as the object in the newer cataloguing standard, and `o:szd.263` becomes dispensable once its signature and date are taken over. For Berger and Oppeln-Bronikowski the identifier with `-von`, to which the index points, stays and takes up the curated content of the other.
- Decided: `SZDORG.67` ("Britain in Pictures") continues the numbering, because the identifiers are part of the RDF URIs. Country and place come from the GND record, never estimated and never combined across levels. For Herbert Reichner Verlag (`SZDORG.24`) they stay open, because the record lists Wien, Zürich and Leipzig with equal rank. Archive-internal notes stay outside the repository.
- Changed: every Konvolut of production is in the repository, taken over byte for byte from `TEI_SOURCE`. Before, it held only those edited here. A name without reference is linked only where it equals exactly one index entry.
- Corrected: Kesten and Pilnjak are merged, because 1185617155 does not exist and 1089928157 redirects to 118594397. Four author references of the autographs lost a second identifier that `c1a9a34e` had removed from the index in 2022. The work index had linked `SZDMSK.299` to "Amerigo" (`o:szd.358`).
- Found: the import brought back Konvolute already decided for deletion ([plan](plan.md#production-ingest)). The timeline lanes gave ids twice, because several Konvolut files reuse the `xml:id` values of another, and now add the file slug.
- Evidence: `e1b156fa`, `2d085b98`, `81a56e58`, `f2bb270c`, `82da76ee`, `c63379f6`, `0b1328e7`, `10728679`, `aac08670`, `faeda672`. Indexes and Konvolute on staging matched the repository in content after the ingest of 2026-09-24.

## 2026-09-23 to 2026-09-24 integriert SZDO 2.0.0 with English identifiers

- Trigger: operator decision of 2026-09-23 and 2026-09-24 that the ontology carries English identifiers only.
- Decided: where the GAMS vocabulary already has an English term with the same meaning, that term is canonical, so live data conform unchanged. A missing shelfmark became a SHACL warning, since privately held books have inventory numbers only.
- Rejected: deprecated aliases for the German identifiers of v1.2.0, because they would keep German identifiers in the ontology and no live data use v1.x.
- Corrected: sample instances and Klawiter links wrote entry IRIs as prefixed names with `#`, which Turtle reads as a comment, so every entry collapsed onto its collection node and the instance shapes never fired.
- Evidence: `8f54aeed`, `ontology/migration-v2.csv`, `python ontology/validate.py`.

## 2026-09-17 to 2026-09-24 integriert shared indexes, organisations and search of the theme pages

- Trigger: the archive checkup of September 2026, the new organisation index and operator decisions of 2026-09-23 and 2026-09-24.
- Changed: `szd-Index.xsl` renders the four indexes, the RDF writes `szd:Organisation`, and theme pages are found by person and full-text search. Superseded person identifiers carry `subtype="superseded"`, so that they can be told apart from live cross-references. The gallery and Konvolut pages handle partners that are organisations and sort undated pieces last.
- Corrected: `RDF_autograph` grouped person terms over the absolute path `//t:textClass` and related every autograph to the persons of all entries. The fault dates from 2024 and became visible when the data normalisation of September put index references on the terms. The vendored Popper 2 had kept the glossary dropdowns closed.
- Decided: the organisation index is read from the first of derived host, production and staging that serves it, because the ingest of `o:szd.bibliothek` on staging had resolved no corporate body ([rdf-mapping](rdf-mapping.md#index-hosts)).
- Evidence: gams-www `8ec067b`, `ef9a4ce`, `07ba5d4`, `e668732`, `8e52646`, `e7acd7d`, `15b7f26`, `f70882d`, `ec8cc3d`, `bb663e1`, `f5c10f4`, `2f116c0`, `6a13df9`, `c537c05`, `0465b95`, `npm run test:rdf-fallback`. The golden test allows exactly the removal of the wrong relations against `faa784a`. Full pages and RDF were compared byte for byte before and after the refactorings.

## 2026-09-10 to 2026-09-11 integriert recovery of the clone, frontend overhaul and timeline

- Trigger: the recovery of the local clone from ZimLab (state of 2026-06-16), and the inventory and decisions of 2026-09-11.
- Found: an unpushed commit of 2026-06-19 and some June edits of the documentation are lost for good. The Konvolut mode, its knowledge document, its smoke test and the prototypes were written back from the session.
- Changed: the correspondence gallery groups by B shelfmark in a second mode. The overhaul in six packages covers usability, loading, CSS, entry and header structure, visible details and maintainability, with the integrated timeline and the asset path derived from the stylesheet location.
- Evidence: gams-www `67fd924`, `a260ff4`, `b616496`, `06382eb`, `3cb6596`, `c23f0c5`. The metadata rendering of the fixtures was byte-identical in both languages. A staging link of the timeline went to the project partners as information.

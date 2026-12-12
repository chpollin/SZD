---
title: Journal
project:
  name: Stefan Zweig Digital, data repository
  repository: https://github.com/chpollin/SZD
method:
  name: Promptotyping
  url: https://dhcraft.org/Promptotyping/
status: active
created: 2026-09-18
updated: 2026-12-12
---

# Journal

Work diary of the data repository, one short entry per substantive session, newest first. It records what changed, what was decided and what stayed open at the time. Durable findings stand in the documents listed in the [index](INDEX.md), current open work in the [plan](plan.md). The entries up to the organisation places of 2026-09-24 were written in German and translated on 2026-09-24, and Git keeps their wording.

## Open

- Merge and push of branch `ontology-assertion-layer` (operator decision): branch is ahead of `origin/master` and 4 commits behind local `master`, which already repoints `SZDPER.2321` to Donald Prater (`SZDPER.2329`, `74e08d03`) and dissolved `handoff.md` into `journal.md` (`703638b1`). Expect merge conflicts in `knowledge/`. Once merged, remove the "in preparation" note on `docs/project/index.html`, regenerate `docs/lebenskalender/lanes/` without `--no-docs` (resolving the 1 remaining failing test `test_generated_payload_matches_corpus_and_docs_copy`), and remove the temporary `SZDPER.2321` known exception in `scripts/check_data.py`.
- Assertion-layer namespace (operator decision): keep `nla:` (`https://w3id.org/nachlass/assertion#`, collides with National Library of Australia and references `https://chpollin.github.io/findbuch#`) or move to `https://w3id.org/grounds#` (`grounds:`, Variant 1b with native `statusList`/`gapKindList` and `skos:exactMatch` to `findbuch:`).
- Licence alignment (operator decision): root `README.md` lists ontology under MIT, whereas `ontology/README.md`, `docs/downloads/index.html`, and `dcterms:license` in the `.ttl` files state CC BY 4.0.
- External grounding for `RICO-EXTENSION-PROPOSAL.md`: complete a full survey of published RiC-O 1.x extensions beyond BoDi 1.0.1 and M3GIM 0.2, and read Giagnolini et al. (2025) in full before citing them.
- Planned implementation next steps (after operator decisions): build `ontology/nachlass-vocab.ttl` (Pillar 3 SKOS profiles), run a measured TEI/RDF/CMIF loss test on the anchor cases, review the new German prose on `docs/ontology/nachlass-ontology.html` and `nachlass-assertion.html`, and vendor local fonts if custom typography is desired after removing Google Fonts.
- Companion Paper Grounded Vaults instantiated locally (no remotes): `C:\Users\Chrisi\Documents\GitHub\szd-rico-evaluation` (`5d81d0c`, Paper A: *Representing Evidence and Uncertainty in Literary Estates: An Evaluation of a RiC-O Extension*) and `C:\Users\Chrisi\Documents\GitHub\szd-publishing-exile` (`e765a11`, Paper B: *Publishing Stefan Zweig in Exile: Reconstructing Relationships across Correspondence, Contracts and Bibliographic Records*). Both share Step 1 (full quantitative SZD inventory).
- Data findings recorded in [plan](plan.md) awaiting editorial/operator decision: duplicate `SZ-SAM/B10.12` in `szd.korrespondenzen.zweig-lotte.xml`, `correspDesc type="toZweig"` on non-incoming letters, date strings inside `<placeName type="postmark">`, and whether the 47 `SZ-LAS` entries carrying `Ankauf Christie's London 2014` belong to the same 2014 purchase as `SZ-AAP`.

## 2026-12-12 Source recovery experiment

The separate local project `szd-rico-evaluation` at `be4f355` tested description recovery against this checkout at `e7838ac5`. The [schema questions](ONTOLOGY.md#10-competency-questions) and [fixture checks](ONTOLOGY.md#14-validation) establish structural conditions. Source tests ask which distinctions can be retrieved. In [AK.31](../data/Correspondence/konvolute/szd.korrespondenzen.bull-wolfgang.xml#L74) the uncertainty note sits outside the sender field. The positive test requires the sent relation, the person reference and the note in one description. Removing the target edge or the note fails the test. The scope of the uncertainty is an archival question. The qualified relation test uses a local convention for roles. The result leaves the need for additional vocabulary open.

A local XML identifier can repeat across files. The [calendar exporter](../scripts/lebenskalender_lanes/build_lanes.py#L557) appends the file slug for affected rows. Preserving that context resolves the apparent join loss. It does not change a GAMS PID. No ontology, source data or publication output changed.

## 2026-12-12 Selection by bibliographic relation

An agent reproduced the [candidate comparison](ONTOLOGY.md#comparing-candidate-sets-for-publication-history) at `f2aaaf4a` with a one-to-one join of 119 work and page pairs. Of 14 pairs dated 1934–1942, each of the first two criteria selected 13, with 12 in common. The retrospective type rule selected exactly the same pairs as the LLM review in that interval. Across all years the rule retained 105 pairs, including all 69 supported by the LLM agent and 36 others. The review recorded 29 doubts and 21 rejections across the full set. These are selection differences among proposals. No human adjudication or independent test of the retrospective rule took place.

## 2026-12-12, Klawiter identifiers and review scope

Aligned the identifier tables in [ONTOLOGY](ONTOLOGY.md#8-klawiter-integration) with the Turtle namespace. Checked the interview proposal against the matcher, stored result and description review. Clarified PID reuse in the README after checking the references to `o:szd.1733` in two Konvolute.

## 2026-12-11, curate review, three-page ontology frontend and session handoff

- Trigger: Promptotyping `curate` (against the project and fresh-context review) and `handoff` after completing ontology 2.1.1, `nachlass:` 0.3.1, the RiC-O 1.1 extension proposal, and the documentation site refactor.
- Found: An independent review of commits `737d6b45`..`63b5fa1e` surfaced 15 defects: `WP2 / RQ2` instead of `WP3 / RQ2` in the proposal and journal, a `scribalHand`/`rico:hasCreator` contradiction in `generate_docs.py` and the journal, invented statuses (`released`, `superseded`) in `grounds:statusList`, Case A letters `SZ-AAP/B1.111` and `SZ-AAP/B1.115` mislabelled as enclosures instead of letters carrying enclosures, Case D misattributed to `szd-anchor-assertions.ttl` instead of `klawiter-assertions.ttl`, a breaking `cache: 'pip'` line and missing `generate_graph.py` step in `.github/workflows/deploy-ontology-docs.yml`, `extent` instead of `hasExtent` in `generate_docs.py` and the proposal, correspondence index PIDs instead of per-person Konvolut PIDs in `szd-anchor-assertions.ttl`, stale sections in `ONTOLOGY.md` and `ARCHITECTURE.md`, inverted `v2.1.1`/`v2.1.0` order in `ontology/README.md`, missing links to the new ontology pages and `materialise-confirmed.rq` on `docs/index.html` and `docs/downloads/index.html`, five house-style `ruff` findings, missing LRMer glosses `R5`/`R6`/`R7`, and remaining em-dashes in TTL, CSS and JS.
- Changed: Rebuilt the ontology frontend into three TTL-driven pages (`index.html`, `nachlass-ontology.html`, `nachlass-assertion.html`) with vendored D3 7.9.0 and zero CDN requests (`f1b14123`), curated `docs/project/index.html`, `docs/index.html` and `docs/downloads/index.html` (`18f5ad35`, `63b5fa1e`), and fixed all 15 audit findings (`1284584e`). Licence wording in root `README.md` was intentionally left unchanged for operator decision.
- Evidence: Verified locally before handoff: `python -X utf8 ontology/validate.py` exit 0 (0 errors, 3 pre-existing warnings, 22/22 CQs, 33 negative assertion fixtures, 4 negative instance fixtures under `inference="none"`, Stage 7d EWA non-assertion 0 leaks, 11 anchor assertions + 2 gaps 0 projected); `python -X utf8 ontology/check_alignment_owlrl.py` exit 0 (0 errors across 93,695 expanded triples against SHA-256-verified RiC-O 1.1, LRMer and CIDOC CRM 7.1.3; canary pass; OWL-RL is evidence, not OWL-DL proof); `python scripts/check_data.py` exit 0; `ruff` with house rule set exit 0 on all ontology and generator scripts; `python -m pytest -q scripts` 95 passed, 1 expected failure (`test_generated_payload_matches_corpus_and_docs_copy` due to stale `docs/lebenskalender/lanes/`, deferred until after merge with `master`). Curation kinds carried out: against the project, fresh-context review, and grounding against RiC-O 1.1, LRMer, CIDOC CRM 7.1.3, BoDi 1.0.1 and M3GIM 0.2; not yet carried out: full survey of further RiC-O extensions and full-text reading of Giagnolini et al. (2025).

## 2026-12-11, repository metadata, knowledge audit and the four failing tests

Changed. The three lane tests that read `data/derived/lebenskalender/` now fail with the instruction to run `build_lanes.py --no-docs` when the gitignored files are absent, and the docs-copy comparison ignores line endings, because Git stores the copy with LF and a checkout with `autocrlf` writes CRLF. The dangling reference `SZDPER.2321` in theme page 8 is a documented known exception in `scripts/check_data.py`, since `master` repoints it to `SZDPER.2329` (`74e08d03`) and the merge closes it. `CITATION.cff` states both licences and no longer names an ontology version, `codemeta.json` lists the four authors of `CITATION.cff` and its modification date. [INDEX](INDEX.md), [PROJECT](PROJECT.md) and [plan](plan.md) are brought to the state of ontology 2.1.1 and the open decisions of the day, and four script READMEs name their test command.

Found. After regeneration the lane tests pass except the comparison with `docs/lebenskalender/lanes/`, which predates the corrections of 2026-10-13 and needs a run of the generator without `--no-docs`. `SZDKOR.zweig-lotte.8` duplicates `SZ-SAM/B10.12` of `SZDKOR.meingast-anna.B.120`. Three letters carry `correspDesc type="toZweig"` although Zweig is not the recipient, and two `placeName type="postmark"` elements hold date strings. The `ruff` run with the house rule set finds issues only in scripts not touched here. `staging_package/` and `datenkorrektur_2026_09_29/` have no README.

Open. All data findings above stay unchanged and sit in the [plan](plan.md) for an editorial or operator decision, together with the layer name, the merge of the branch and the release metadata of `CITATION.cff`.

## 2026-12-11, RiC-O 1.1 extension proposal and ontology 2.1.1

Changed. [RICO-EXTENSION-PROPOSAL.md](RICO-EXTENSION-PROPOSAL.md) specifies the formal community extension blueprint titled *Nachlass Ontology: A RiC-O Extension for Literary and Personal Archives* for WP3 / RQ2 and ICA EGAD following RiC-AG sections 4, 6b, 6c, 6f, 6g, 8.8 and 8.10. Auditing `nachlass:` 0.3.0 against RiC-O 1.1 (`2025-05-22`), LRMer, CIDOC CRM 7.1.3, BoDi 1.0.1, M3GIM 0.2 and `findbuch-template` 0.9.1 separates 30 classes, 27 object properties and 26 datatype properties as replaceable standard wrappers and 11 classes, 10 object properties and 6 datatype properties with conceptual defects from five genuine RiC-O 1.1 extension pillars (LRM work-to-archive bridge, `recordSetBasis`, literary SKOS profiles in `nachlass-vocab.ttl`, CIDOC CRM library provenance, and orthogonal Layer-B assertions). Four empirical SZD validation cases from live TEI XML (the 26 October 1937 publishing-rights dispute, dating uncertainty with writing date versus postmark and `absenceStated`, the Montaigne work-to-instantiation-to-library provenance chain on `SZDWRK.4` and `SZDBIB.212`, and Klawiter automated linking errors on `SZDWRK.111` and `SZDWRK.140`) ground the specification.

Changed. [ONTOLOGY.md](ONTOLOGY.md) and [INDEX.md](INDEX.md) are updated for `szdo:` v2.1.1 and `nachlass:` 0.3.1, recording the title alignment, `ProvenanceFeatureInstance` under `crm:E25_Human-Made_Feature`, `scribalHand` scoped exclusively to `rico:Instantiation` (keeping `rico:hasCreator`, which RiC-O 1.1 defines on an instantiation as a contribution to production), verified LRMer alignments (`R24`, `R27i`, `R7`, `R22`, `R12i`), SHACL Stage 3 with `inference="none"`, Stage 7d EWA non-assertion verification, the real SZD anchor assertions in `ontology/szd-anchor-assertions.ttl`, and the reproducible OWL RL closure script `check_alignment_owlrl.py`. Resolved items are removed from the known-gaps table.

Open. Operator decision on Variant 1b to elevate the assertion layer from `nla:` (`https://w3id.org/nachlass/assertion#`, colliding with the National Library of Australia prefix and coupled to `https://chpollin.github.io/findbuch#`) to a domain-neutral `https://w3id.org/grounds#` (`grounds:`) defining `grounds:statusList` and `grounds:gapKindList` natively with `skos:exactMatch` to `findbuch:`, leaving `findbuch-template` 0.9.1 undisturbed until v1.0. Also open for `nachlass:` 0.4.0 are retiring redundant RiC-O wrapper classes and extracting `nachlass-vocab.ttl`.

## 2026-12-11, ontology 2.1.0 and assertion layer

Changed. The object layer (`szdo:` 2.1.0, `nachlass:` 0.3.0) showed no clash in a one-off OWL RL closure over the full RiC-O 1.1, LRMer and CIDOC CRM 7.1.3 vocabularies, whose script is not in the repository. On 2.0.0 the same check had shown collections and works inferred as records, repositories as places and an organisation sender as person and group. Equivalences became subproperties, repositories became agents, Konvolute and correspondence bundles record sets, carriers instantiations, date ranges literals, and LRM alignments use the LRMer element IRIs. The new assertion module `nla:` 0.1.0 holds statements about estate resources with producer, evidence, status and kind of not-knowing, reusing the Findbuch status and gap concepts, and replaces the object-level certainty and date evidence. Its SHACL shapes let only a person confirm, reject or release, and only a rule program a person validated confirm by rule. `validate.py` has a seventh stage with one-fault fixtures and the projection `materialise-confirmed.rq`. An independent review found that the first version let a proposal remove a confirmed fact and any deterministic script confirm by rule; both are fixed and covered by fixtures.

Changed. The 119 Klawiter links of the title matcher stood in `ontology/reconciliation.ttl` as facts. An LLM agent compared titles and descriptions on 2026-12-11 and judged 61 of the 109 manifestation links plausible, 28 doubtful and 20 wrong. Of the 10 secondary-literature links it found 8 to be editions of Zweig's own books, which the matcher had typed as historical studies, one wrong and one doubtful. The links are now proposals in `ontology/klawiter-assertions.ttl` with that review attached and no status change, the unmatched works gaps of kind `noResult`, also as proposals, and `reconciliation.ttl` is retired. Klawiter entries are addressed by the klawiter-rescue IRIs `id/wiki-N` and linked with `nachlass:hasBibliographicRecord`.

Open. Whether future link proposals come only from the klawiter-rescue reconciliation, the namespace of the assertion instances, and confirmation of any link by a person. Four script tests (`lebenskalender_lanes`, `test_check_data`) fail on this branch independently of the change.

## 2026-10-13, second batch of live-site audit findings

Changed. `scripts/audit_2026_10_13_teil2/fix_audit_findings_2.py` corrects findings whose value the repository evidences. Theme page 6 (English) takes the German column's letter PIDs `o:szd.996` and `o:szd.990` for the reply of December 1929 and the last letter of September 1939, the https scheme for the eulogy link, the gallery anchor `freud-sigmund` in both columns and six missing spaces. Theme page 4 loses a stray `">`, theme page 1 (English) takes the current NLI URL and the heading "Principal Ledger" of `SZDLEB.3`, theme page 7 (English) links the catalogues with `locale=en`. `SZDLEB.40` takes "Publishing Contracts" like its siblings, `SZDMSK.289` "Drei Dichter" after its own work reference, `webpage/ABOUT.xml` loses three typos. Eleven Konvolut dates in 2027 to 2030 take the 19xx year their display text gives, and the lane test no longer pins them.

Open. Editorial wording on theme page 6 and the Konvolut dates from 1951 to 2026 are in the [plan](plan.md).

## 2026-10-13, dead references of the live-site audit

Changed. `scripts/referenzen_2026_10_13/fix_dead_references.py` repoints references to objects production does not serve. `SZDKOR.857` follows the live PID `podbieliki-gert-rene` (same signature `SZ-SAM/B16`), `SZDKOR.696` links `unidentified`, the only Konvolut with the `SZ-SAM/AK` pieces of unknown senders. Theme page 1 (English) takes `o:szd.143` for the Hauptbuch, theme page 2 replaces the pre-2022 PIDs with `o:szd.233`, `o:szd.234` and `o:szd.278`, identified by its image files and an image match. The pins of `check_data.py` and the lane tests follow.

Open. Duplicate and unlinked Konvolute ([DATA](DATA.md#unlinked-and-duplicate-konvolute)), the piece count of `SZDKOR.696`, the re-ingest and the lane regeneration are in the [plan](plan.md). The news item on Dostojewski in `webpage/MISCELLANEOUS.xml` still links `o:szd.8250` for `o:szd.306`.

## 2026-10-13, data findings of the live-site audit

Changed. `scripts/datenkorrektur_2026_10_13/fix_audit_findings.py` repairs four findings of the live audit. The English news items in `webpage/MISCELLANEOUS.xml` take the numbers of the German items with the same image, which removes the duplicate `miscellaneous.2`. The blank typed provenance of `SZDAUT.218` and the empty Wikidata `idno` of `SZDPER.2299` are removed, as entries without these values omit the element. The Aufsatzablage entry with the empty id `SZDESS.` (SZ-AAP/W-AA212.3, `o:szd.2838`) is no duplicate, its row in the source table had no ID, and it takes the next free number `SZDESS.624`, because the ids run without gap and are never renumbered.

Open. The GND `@ref` of `SZDPER.2143` starts with a space and stays until the operator decides the trimming ([plan](plan.md#person-index)).

## 2026-10-13, remaining double-encoded UTF-8

Changed. `scripts/encoding_reparatur_2026_10_13/fix_double_encoding.py` reverses the double-encoded UTF-8 per character run that `fix_mojibake.py` of 2026-09-29 left in mixed text nodes and in the excluded Rascher file, 22 runs in `freud-sigmund`, `unidentified` and `rascher-und-cie`, the Rascher header damaged twice. Correct characters beside them stay as written, and every repair is checked to give back the original when damaged again. A scan of all other files under `data/` outside `data/Library/` found no further case, and none was ambiguous.

## 2026-09-29, script repairs and a data check before staging

Changed. The script part of the refactoring plan of the presentation layer (phase 4) is done in `scripts/`, one commit per repair. `list_unlinked_persons.py` no longer stops when `--csv` points outside the repository, and `unlinked_persons.csv` is regenerated without the persons removed on 2026-09-24. `find_unlinked_persons.py` normalises names and text to NFC before it splits them into words, because the person index writes names such as that of `SZDPER.21` decomposed and the word index never found them. Twelve scripts wrote their console output in the ANSI code page and lost umlauts in a pipe, and `console_utf8()` in `_szd_io.py` now sets stdout and stderr to UTF-8. The staging package reads its files from `HEAD`, names uncommitted changes under `data/`, refuses an `--out` inside the repository and lists staging answers other than a redirect, 400 or 404 as errors with exit code 1, where it used to count them as new objects. `fix_titles.py`, `add_bundle_signatures.py` and `fix_classification.py` append every applied change to a CSV log beside them, and `fix_classification.py` checks well-formedness before it writes. The newer scripts take namespaces, `text_of`, `head_revision` and `gnd_ids` from `_szd_io.py`, while the finished checkup scripts keep their copies as provenance.

Changed. `scripts/check_data.py` checks every TEI file under `data/` read-only and returns an exit code. The open findings of the decided checks are frozen in the script as known exceptions, each group with the place in the [plan](plan.md) where its question stands, so that only a new finding fails. `build_staging_package.py` runs it over the `HEAD` files before it writes and stops on a file that is not well formed or on a new finding. Tests cover the century rule of `fix_titles.py` on `SZDKOR.freud-sigmund.5` and `SZDKOR.heidelbach-paul.B.1` at a fixed data commit, the group order and PID rule of the package, the reading of staging answers and the corpus state of the check.

Decided. NFC, correspondence dates after 1950 and whitespace in `@ref` only warn in `check_data.py`, because the operator has not decided them. `fix_titles.py --apply` was not run. The deterministic data corrections of the same day ran in a separate session under `scripts/datenkorrektur_2026_09_29/`.

Open. The check found a date that does not exist, two GND numbers on one index person, a name in `@ref`, an eleven-digit GND number and `@ref` values with leading whitespace, all in the [plan](plan.md). The NFC question, the tooling of the repository and the unexplained red `--verify` of `fix_konvolut_defects.py` are there too.

## 2026-09-24, staging ingest of the data package

Checked. The operator ingested the whole package on staging, and Cirilo created the Konvolute missing there. Indexes and Konvolute on staging match the repository in content, the person index without the removed persons and the organisation index with places and "Großbritannien". The RDF of the holdings still lacks the corporate bodies, because they went in before the organisation fallback of `szd-TORDF.xsl` reached the mirror, and many objects carry `TORDF` references that end in an illegal character. The package README now lists the references per object, treats the include stylesheets of the registers as valid and leaves the Cirilo log in the package folder alone when the package is rebuilt (`faeda672`). The renewed ingest is in the [plan](plan.md#staging-ingest).

## 2026-09-24, timeline lanes on the complete Konvolute

Changed. `build_lanes.py` ran on the complete Konvolute, and the corpus tests pin the new state with values read from the run. Correspondence events from the index carry three new fields, `konvolut` with the detail page of the named Konvolut where its file exists, `repository` for bundles held outside the Literaturarchiv Salzburg and `extent` with the pieces per direction ([Lebenskalender-Lanes](Lebenskalender-Lanes.md#event-schema)). `extent` is a list, because some bundles carry a measure for letters sent and one for letters received. Event ids are unique across all lanes, because several Konvolut files reuse the `xml:id` values of another Konvolut and the view uses ids as DOM ids and fragments. Such an id carries the file slug after a tilde in every occurrence, unique ids stay unchanged. The `href` of a Konvolut record takes its PID from the file name, so the defective Jugendverein and Rascher objects link to the objects GAMS holds. The lane files went to `docs/lebenskalender/lanes/` and to `ZIMLAB/szd/data/lebenskalender/`.

Open. The conflicting facsimile groups, the Konvolut files with shared ids, the two index entries whose Konvolut PID has no file and the Konvolut dates after 1950 are in the [plan](plan.md#timeline-lanes).

## 2026-09-24, complete Konvolute, person index clean-up, staging package

Changed.

- Every correspondence Konvolut of GAMS production is in `data/Correspondence/konvolute/` (`e1b156fa`), taken over byte for byte from `TEI_SOURCE` by `scripts/konvolute_import/fetch_konvolute.py`, and the three new Konvolute of the staging package of 2026-09-23 from that package. Before, the repository held only the Konvolute edited here. Three defective production objects are recorded in the import README.
- 41 corrections of the Konvolut files that the archive checkup reported and that the verification notes or the facsimile objects on GAMS prove (`2d085b98`, `scripts/checkup_2026_09_konvolute/`), among them wrong and missing facsimile PIDs, the `correspDesc/@type` of the Freud letters, title dates and a duplicate entry in the Hirschfeld Konvolut. Cases without an established value stay unchanged.
- Person index. `verify_orphan_persons.py` (`81a56e58`) takes the persons without text hit from `find_unlinked_persons.py` and checks identifier, GND and the person search on production and staging. `remove_orphan_persons.py` (`f2bb270c`) removed the 230 persons that pass every check. The removed entries stay unchanged in `scripts/checkup_2026_09_index/removed_persons.xml`, and their identifiers are never assigned again.
- Organisation index with country and place from the GND (`82da76ee`, entry below). Afterwards "England" became "Großbritannien" in the organisation and the location index (`c63379f6`), because the country switch of the index pages showed two groups for one country, and the script writes "Großbritannien" for `XA-GB` throughout.
- `scripts/staging_package/build_staging_package.py` (`0b1328e7`) writes the staging ingest package outside the repository, in the order indexes, holdings, Konvolute, with checksums and the `STYLESHEET` and `TORDF` references each object still needs, read live from staging. A Konvolut whose file does not name its own PID stays out.
- SZDO 2.0.0 with English identifiers (`8f54aeed`, entry below).
- Documentation refactored after the model of the frontend knowledge base. `knowledge/README.md` became the [index](INDEX.md) with a glossary, the [plan](plan.md) and the [handoff](handoff.md) inbox are new, the journal is English throughout, the open lists of DATA.md and of the journal moved into the plan, and CLAUDE.md became a compact rules file. `reconcile_org_places.py` and its test moved into `scripts/organisationen_index/`.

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

## 2026-09-23, review list of unlinked persons, staging package, knowledge documents

Changed. `scripts/checkup_2026_09_index/find_unlinked_persons.py` (`10728679`) lists the index persons the person search does not find because no object references them, and searches the element text of the holdings for places that name them without a reference, on request also in the Konvolute of the staging package not yet ingested. The output is an archive-internal review list under `Documents/PROJECTS/szd/checkup-2026-09/` outside the repository.

The staging package under `Documents/PROJECTS/szd/ingest_staging_2026-09-23/` stands at `aac08670`. Since the merges of the day it again contains the person index and in addition the Konvolute of the newly linked correspondence partners. The Masereel theme page is now on staging, and its `TEI_SOURCE` there carries the tagged person references.

Integrated. The knowledge documents are brought to this state and deduplicated, with `10728679` as predecessor. The organisation index is described in [COLLECTIONS.md](COLLECTIONS.md) instead of DATA.md, and delivery state and coverage of the Lebenskalender lanes stand only in [Lebenskalender-Lanes.md](Lebenskalender-Lanes.md). [DATA.md](DATA.md) carries the counting conventions, the findings of the day and the collected open points instead of the collection statistics. Examples in COLLECTIONS and DATA_MODEL now come from the data, and invented signatures and date forms are replaced. ARCHITECTURE describes the two-repository topography instead of general platform details. The licence statement in PROJECT follows the README (code MIT), and the Zenodo link points to the public record. Outside the journal no document names the first editions as a collection any more. At the operator's request the knowledge documents and script READMEs that had been German were translated into English, as CLAUDE.md provides, while the journal stayed German.

Presentation layer. The organisation page links every corporate body, repositories to the location search and the others to the person search, and shows place and country in the heading line (`ZIMLAB/szd` `e7acd7d`).

Open. The RDF transformation in `ZIMLAB/szd` is being adapted for several identifiers in one `@ref` and for GND references with `https`. Until then `GetPersonlist` reads only the first token, and a corporate-body reference resolves only if it matches the index character for character. ONTOLOGY.md and `ontology/README.md` are revised in a separate session with English identifiers, and there the organisation index is still missing from the mapping of the TEI files. The root document `mail.md`, a mail text on the SZ-AAL/B correspondence from July 2026, has no function in the repository.

## 2026-09-23, dead person references and unlinked correspondence partners

Changed. In `SZDAUT.xml` four author references carried, beside the valid identifier, a second one that `c1a9a34e` had removed from the index as a GND duplicate in 2022, namely Michelangelo twice (1579 beside 194), Joachim Murat (1623 beside 1009) and Gounod (1617 beside 1588). The dead identifiers are deleted. From the candidate list of unlinked persons only the unambiguous cases are linked, meaning a `persName` without reference whose surname and forename equal the index entry exactly while no other entry carries the same name. This applies to the correspondence partners Kahn, Mayer, Süssland, Birman, Monath, Sambat and Garcés, each in the collective line of `SZDKOR.xml` and in their own Konvolut, plus pieces in `altmann-eva` and `zweig-lotte`. The persons without reference thereby go down from 354 to 347. Birman and Sambat stand in index and holdings with an initial only, and their entries are the only ones of that surname.

Open. Neydisser (`SZDPER.1026`) has been only a name variant of Lernet-Holenia (`SZDPER.818`) since `a108c6f3` of April 2025, but the library names the pseudonym's own GND. `SZDPER.1304` never existed, and what is meant is the Selbsthilfevereinigung der jüdischen Blinden in Deutschland, a corporate body without an entry in the organisation index. Seven correspondence partners carry a GND in `SZDKOR.xml` that their index entry lacks. Also with the operator are divergent forenames (Altmann, Miller, Bischoff), mentions in titles and running text, and Kuro Masu and Králík, whose envelope already points to another entry. The check script does not recognise identifiers with a letter suffix such as `SZDPER.2080a` as references.

## 2026-09-23, colour coding of the person index list evaluated

Changed. The colour coding of the archive list for the person index is read from the Word original, because it was lost in the text export. What follows unambiguously from the data is carried out. Kesten and Pilnjak are each merged into the entry with the valid GND after a check with the DNB (`merge_person_duplicates.py`, log extended), because 1185617155 does not exist and 1089928157 redirects to 118594397. The non-existent Kesten GND in `SZDKOR.xml` is replaced by 118561715. The persons Frenkel, Kaufmann and Tomaselli, marked yellow by the archive as wrongly unlinked, now point to their index entry in the Konvolute `frenkel-lotte`, `kaufmann-charlotte` and `zweig-lotte` and in `SZDKOR.xml`. Kaufmann appears in the data as Charlotte and in the index as Lotte, and the identification follows the archive's marking.

"Britain in Pictures", marked green by the archive as a corporate body, is added by hand to the organisation index as `SZDORG.67` and removed from the person index by `migrate_org_references.py`. The numbering continues instead of restarting, because the identifiers are part of the RDF URIs. Because the script rewrote its migration log, the older rows are put back in front from the Git history.

The knowledge documents are updated. [DATA.md](DATA.md) carries the colour coding as a source, the results and the open points in the section on the archive checkup, and the statements on organisation and person index in COLLECTIONS, PROJECT, README and the README of the organisation script are brought up to date. The organisation section in DATA.md still described `GetOrglist` as never called, which frontend commit `ef9a4ce` had made obsolete.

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

## 2026-09-18, superseded person identifiers, checkup notes moved out

Changed. The sixteen back-references of the organisation index to former entries of the person index carry `subtype="superseded"`, so that they can be told apart from the live cross-references `idno type="SZDSTA"`. `build_org_index.py` writes this form, and the README of the script folder explains it. The RDF transformation of the presentation layer outputs `dcterms:replaces` from it, pointing to the old person resource.

Decided. The archive-internal verification notes of the checkup of September 2026 lie under `Documents/PROJECTS/szd/checkup-2026-09/` outside the repository, and the pattern `reports/checkup-*/` is ignored. The durable result stands in [DATA.md](DATA.md) in the section on the archive checkup.

Checked. Person, location, work and organisation index were ingested on GAMS staging the same day. No holding points to a superseded person identifier any more, and the migration log of the organisation index matches the targets that the RDF harness of the presentation layer resolves for the library.

Open. The organisation index must be ingested again after the change. Most corporate bodies lack country and place, because they come from the person index. Proposed and not begun are a GND-to-Wikidata reconciliation for persons with a GND and without a Wikidata identifier, and a place list with GeoNames identifiers as a first step towards a places index, with the autographs as the starting holding. `data/derived/lebenskalender/` is untracked although the lanes contract provides the files there, and the delivered copy under `docs/lebenskalender/lanes/` has the same content.

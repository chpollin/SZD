---
title: Plan
project:
  name: Stefan Zweig Digital, data repository
  repository: https://github.com/chpollin/SZD
method:
  name: Promptotyping
  url: https://dhcraft.org/Promptotyping/
status: active
created: 2026-09-24
updated: 2026-12-11
---

# Plan

Open technical work on the data repository and the questions that need a decision by the operator or the archive. A finished item leaves this list, and its outcome goes into the [journal](journal.md). The presentation layer keeps its own plan in `ZIMLAB/szd` (`knowledge/plan.md`), which also lists the Cirilo reference readings of staging.

## Ontology

The ontology work of 2026-12-11 (SZDO 2.1.1, `nachlass:` 0.3.1, assertion layer 0.1.0) stands on the branch `ontology-assertion-layer`, which is not merged and not pushed, and `master` has four commits that the branch lacks, so the merge is no fast-forward. Open decisions for the operator:

- Merge and push of the branch `ontology-assertion-layer` into `master`. The GitHub Pages workflow regenerates the ontology documentation from `master`, so the live documentation shows the new state only after the merge.
- Name of the assertion layer. Its prefix `nla:` collides with the National Library of Australia. The proposal is a domain-neutral `https://w3id.org/grounds#` with prefix `grounds:` (Variant 1b in [RICO-EXTENSION-PROPOSAL](RICO-EXTENSION-PROPOSAL.md)), which would define its status and gap-kind lists natively and leave `findbuch-template` untouched until its version 1.0.

## Staging ingest

The ingest runs from a package that `scripts/staging_package/build_staging_package.py --out <folder>` writes outside the repository from the current `HEAD`, in the order indexes, holdings, Konvolute, because `szd-TORDF.xsl` resolves persons, repositories and corporate bodies against the index objects at ingest time. The operator ingests each folder with Cirilo ([ARCHITECTURE](ARCHITECTURE.md#ingesting-tei-with-cirilo)).

The package of the data state of 2026-09-24 went in completely that afternoon, and Cirilo created the Konvolute missing on staging. Indexes and Konvolute on staging match the repository. Still open:

- Set the references the package README lists per object, read live from staging. Most existing Konvolute and several holdings carry a `TORDF` reference that ends in an illegal character, so their RDF is not regenerated, and the Konvolute created by the ingest carry the generic `tei.xsl` as `STYLESHEET` instead of `szd-Konvolut.xsl`.
- Then ingest the folders `2-bestaende` and `3-konvolute` again. The holdings went in before the organisation fallback of `szd-TORDF.xsl` was on the mirror, so the RDF of library, correspondence and personal documents still lacks the corporate bodies resolved by GND. Their `RDF` datastreams show afterwards whether the ingest reaches the staging organisation index.

On staging after the ingest:

- Delete `o:szd.375`, `o:szd.263`, the two sister Konvolute, `o:szd.publikation` and `o:szd.korrespondenzen.ferencak-mirko-m.`, and carry signature and date into `o:szd.2939` (decisions of 2026-09-22 and 2026-09-23).
- Re-ingest the prepared book sources of `scripts/iiif_structure_labels/prepared/` into `o:szd.174`, `o:szd.67`, `o:szd.939`, `o:szd.2935`, `o:szd.2409` and `o:szd.2291`, then check that each manifest is valid JSON.
- The fix of the autograph RDF in `szd-TORDF.xsl` is on the mirror. `o:szd.autographen` still points its `TORDF` to the dead path `trunk/www` and gets its corrected RDF with the renewed ingest of `2-bestaende` once the reference is set.

## Production ingest

The corrections reach production only after the archive has approved them on staging, in the same order as on staging. Until then `o:szd.personen` in production keeps the persons removed from the repository on 2026-09-24, and the production Konvolute keep the defects corrected here. Partner review and publication of the timeline are pending as well, see [Lebenskalender-Lanes](Lebenskalender-Lanes.md#delivery-state).

- Re-ingest `o:szd.korrespondenzen`, `o:szd.thema.1` and `o:szd.thema.2`, whose dead object references were repointed on 2026-10-13 ([scripts/referenzen_2026_10_13/](../scripts/referenzen_2026_10_13/README.md)), first on staging, then on production.
- Re-ingest `o:szd.thema.1`, `o:szd.thema.4`, `o:szd.thema.6`, `o:szd.thema.7`, `o:szd.lebensdokumente`, `o:szd.werke` and the Konvolute `freud-sigmund`, `kaemmerer-maria`, `mees-friedrich-siegbert` and `unidentified`, corrected on 2026-10-13 ([scripts/audit_2026_10_13_teil2/](../scripts/audit_2026_10_13_teil2/README.md)), and upload the corrected `webpage/ABOUT.xml` when the operator decides to.
- Theme page 6, English: "Maylan egiving it" (comma or "and"), "Neue Freien Presse" and "Münchener Neuesten Nachrichten" in English sentences, and in the German column the missing space in "in den<ref" before the Münchener Neueste Nachrichten link. Editorial.
- Theme page 2 links the notebook image `SZ_AAP_W45_081` (H1/2 of example 1, German and English) to the Beilage `o:szd.234`, as its pre-2022 PID did, while the other notebook images link `o:szd.233`. Whether the link should go to the notebook, editorial.

## Konvolute

- Three production objects are defective and stay out of the staging package, because their files do not name their own PID. `o:szd.korrespondenzen.judischer-jugendverein` and `o:szd.korrespondenzen.judischer-jugendverein-dusseldorf` are two objects for one body, and both name the obsolete PID `o:szd.korrespondenzen.judischer-jugendverein-(dusseldorf)`. `o:szd.korrespondenzen.rascher-und-cie` carries the content of `alberts-margot` and no PID of its own. Operator question, which of the two Jugendverein objects stays, and where the correct content of the Rascher Konvolut can be recovered from.
- Left untouched by `scripts/checkup_2026_09_konvolute/fix_konvolut_defects.py` because the correct value is not established. Specht Richard `SZ-SEF/B9.1` (recipient Richard Specht or Lotte Altmann, archive at the original). `SZ-SAM/B18.1–3` (which date belongs to which piece, archive). `SZ-LAS/B3.33–35`, carried by both `fleischer-max` and `fleischer-victor` with diverging content (which object is canonical, operator). The remaining `needs-archive` and `needs-operator` items of the archive-internal operator report.
- Thalhuber `SZ-SAM/B17`. The defect lies in the correspondence index `SZDKOR.xml`, which the Konvolut script does not write. Technical, a correction with evidence in the index scripts.
- Dates after 1950. The imported Konvolute `bahr-hermann`, `feld-leo`, `freud-sigmund`, `heidelbach-paul`, `jeanrenaud`, `kaemmerer-ami`, `kaemmerer-maria`, `kubin-alfred`, `mees-friedrich-siegbert`, `unidentified` and `winternitz-friderike-von` carry `@when` values after 1950 (read on 2026-09-24). The eleven values from 2027 on were corrected on 2026-10-13 from their two-digit display text ([scripts/audit_2026_10_13_teil2/](../scripts/audit_2026_10_13_teil2/README.md)); the values from 1951 to 2026 remain. Most look like the century error of two-digit years described in [DATA](DATA.md#century-error-in-two-digit-years), while family letters may genuinely be later. Where title or display text proves the year, `scripts/korrespondenz_titel/fix_titles.py` corrects it, the rest needs an editorial decision. Its dry run is ready and logs every change, the run with `--apply` waits on the operator.
- Duplicate record of `SZ-SAM/B10.12` in `szd.korrespondenzen.zweig-lotte.xml`. The entry `SZDKOR.zweig-lotte.8` has no PID and is titled "Stefan Zweig an Zweig Lotte, [Date Unknown]", although its own `correspDesc` names Lotte Zweig as sender and Anna Meingast as recipient on 26 October 1937 in London. The primary record is `SZDKOR.meingast-anna.B.120` (`o:szd.1134`, title "Lotte Altmann an Anna Meingast"). Operator decision whether the duplicate entry is removed and how the PID-less object is handled.
- `correspDesc type="toZweig"` on letters that Zweig did not receive. `SZDKOR.meingast-anna.B.120` (Lotte Zweig to Anna Meingast), `SZDKOR.reichner-herbert.B.111` (Zweig to Herbert Reichner) and `SZDKOR.csokor-franz-theodor.1` (Zweig to Franz Theodor Csokor) carry it, and `SZDKOR.zweig-lotte.8` carries it too. A correction needs an editorial rule for the type values, since the value drives the correspondence direction.
- `placeName type="postmark"` that holds a date string. `SZDKOR.fontana-oskar-maurus.252` has "16. JUN 18" and `SZDKOR.csokor-franz-theodor.1` has "11 6 08" in it, while the first also records the stamp in `note type="postalStamp"`. The values are postmark dates, not places, and belong in a date element. Which element takes them is an encoding decision.
- `SZDKOR.reitter-eugenie.65` is dated 29 February 1934, a day that does not exist. Only the original can give the date.
- Konvolut files that no index entry links, among them pairs of production objects that hold the same letters under two PIDs, such as `moeller-rudolf` and `moller-rudolf` or `weisflog` and `weisflog-heinrich` (list in [DATA](DATA.md#unlinked-and-duplicate-konvolute)). Operator decision, which object of each pair stays, whether the other is deleted on GAMS and whether an unlinked single object gets an index entry.
- `SZDKOR.696` counts 66 pieces of `SZ-SAM/AK` from unknown senders, while `unidentified` holds 51 pieces of that group. Which count is right, archive.
- The `dc:title` values of the Konvolut objects follow several patterns (frontend `knowledge/Facsimiles-Korrespondenzen.md`). The header titles of the Konvolut files are their source.

## Timeline lanes

The lanes are generated from the complete Konvolute, and the corpus tests pin that state. The run messages leave editorial work in the Konvolut data.

- Facsimile groups whose records conflict and therefore stay separate, listed in `CONFLICTING_FACSIMILES` of the test. About half concern places that the Konvolut `zweig-friderike` gives as Salzburg against the sender's place in `fleischer-victor` and `fleischer-max`. Others involve the pairs `glucksmann-heinrich` and `gluecksmann-heinrich` or `meulenhoff` and `meulenhoff-johannes-marius`, which look like duplicate objects, and coarser dates in `reichner-herbert` and `meingast-anna` against day dates of the partner's record. In the two Jugendverein files one copy of `SZDKOR.judischer-jugendverein.1` carries a date as its place. `o:szd.3204` and `o:szd.3317` stand at records with different signatures and dates, and at `o:szd.909` one record dates 2019 for 1919 and one sits in the file `masereel-frans` with a `reichner-herbert` identifier.
- Regenerate the lanes with `scripts/lebenskalender_lanes/build_lanes.py`. The committed copy under `docs/lebenskalender/lanes/` predates the corrections of 2026-10-13. It still lacks the Konvolut link of `SZDKOR.696` and shows the century error in the dates of several Konvolute, and the test that compares the copy fails until the generator has run without `--no-docs` and the result is committed.
- Konvolut dates after 1950 whose display text gives a two-digit year that `@when` places in the twenty-first century.
- Konvolut files that reuse the `xml:id` values of another Konvolut, which the run lists and the lanes resolve with a file suffix. The largest group is `friedenthal-richard`, `masereel-frans` and `reichner-herbert`, the others involve `czech-suzanne`, `suzanne-czech`, `international-copyright-bureau-ltd.-the`, `heilbron-george`, `fleischer-max`, `fleischer-victor` and `max-und-victor-fleischer`, and the pairs `judischer-jugendverein` and `judischer-jugendverein-dusseldorf`, `meulenhoff` and `meulenhoff-johannes-marius`, `muller` and `muller-einigen-hans`, `weisflog` and `weisflog-heinrich`. Correcting the ids in the Konvolut files is editorial work.

## Person index

- `scripts/checkup_2026_09_index/find_unlinked_persons.py` classified 45 persons as "Kandidat gefunden" and 68 as "nur Nachname" in the run of 2026-09-24. The review list is archive-internal and stays outside the repository. A person is linked only where the text hit identifies the index entry unambiguously.
- Operator decisions on the colour-coded archive list. The entries "Filed as …", "Unidentified signatures" and "Zweig Family", the names marked bold, and whether unlinked names the archive wants removed leave the index beyond the certainly unreferenced persons removed on 2026-09-24. Also with the operator are the divergent forenames between holdings and index (Altmann, Miller, Bischoff), persons named only in titles and running text, and Kuro Masu and Králík, whose envelope already points to another entry.
- Archive question, whether the entry for Neumann means the writer or the architect of that name.
- `SZDPER.1026` (Neydisser) has been a name variant of `SZDPER.818` (Lernet-Holenia) since `a108c6f3`, while the library still names the pseudonym's own GND. `SZDPER.1304` never existed, and the body it means, the Selbsthilfevereinigung der jüdischen Blinden in Deutschland, has no entry in the organisation index.
- Correspondence partners whose GND in `SZDKOR.xml` is missing from their index entry, and person references in `SZDKOR.xml` that carry `gnd/placeholder`.
- `SZDPER.1680` carries two GND numbers on one `persName`, separated by " / ", and `SZDKOR.zweig-friderike.89` has the name "Zweig, Friderike" in `@ref` instead of a reference. `SZDKOR.371` and `SZDPER.1858` carry the eleven-digit number 11055719711, which fits no GND form.
- Several `@ref` values in `SZDKOR.xml`, `SZDPER.xml`, `SZDMSK.xml`, `SZDAUT.xml` and the Konvolut `kaemmerer-ami` begin or end with whitespace. Because `GetPersonlist` takes the part before the first space, a leading space probably leaves the mapping an empty value and loses the person. Trimming is deterministic, but the operator has not yet decided it. The live audit of 2026-10-13 confirms the effect on `SZDPER.2143` (Kaemmerer, Ami), whose GND `@ref` starts with a space and renders as an empty GND link; it stays until the trimming is decided.
- The check scripts do not read identifiers with a letter suffix such as `SZDPER.2080a` as references.
- Theme page 8 (`data/Issue/Familienkorrespondenz/szd-thema8.xml`) names the Zweig biographer Donald Prater with `#SZDPER.2321`, an identifier that belonged to Johann Thalhuber and was retired in the duplicate merge `92b51549`. On this branch `check_data.py` carries the reference as a known exception. `master` has resolved it since `74e08d03`, which adds Prater as `SZDPER.2329` with the GND 123392888 and repoints the theme page, so the merge of `master` into the branch closes the finding and the known exception in `scripts/check_data.py` then goes. Nothing is added to the person index on the branch.

## Organisation and location index

- Entries still without country or place after the GND reconciliation, because their GND record gives no geographic code, names several places (Herbert Reichner Verlag, `SZDORG.24`) or is missing.
- `SZDORG.15` joins the British Museum and the dealer David H. Lowenherz under GND 38379-X, which belongs to the museum. The dealer needs a number of its own or none. GND 117322695 at "Schweizerisches Vereinssortiment Olten" in `SZDKOR.xml` is a person's number. Both are recorded in [scripts/organisationen_index/](../scripts/organisationen_index/README.md#open-findings-in-the-source-data) for an editorial ruling.
- `SZDSTA.xml` has had no `geo` elements since the data update of June 2021 (`1ed133c2`), so the location RDF carries no coordinates.

## Reconciliation

- A reconciliation script adds Wikidata identifiers through the GND (Wikidata property P227) and writes only unambiguous hits, each with its provenance. It checks the existing GND numbers against the German National Library (DNB) or lobid for existence and redirects and reports contradictions to Wikidata. Persons without GND receive only a suggestion list. Corporate bodies carry no Wikidata identifier yet, and `szd-TORDF.xsl` has no `szd:wikidata` output for them (presentation layer).
- A place list with GeoNames identifiers as the first step of a places index, starting with the autographs (proposed 2026-09-18, not begun).
- The Klawiter links in `ontology/klawiter-assertions.ttl` are proposals of a title matcher, reviewed only by an LLM agent. Open are a decision whether future proposals come only from the klawiter-rescue reconciliation, and confirmation by a person.

## Operator questions

- Ontology identifiers. The namespace `https://w3id.org/nachlass#` keeps its German name, and `szd:glossar`, the hybrid `szd:objecttyp` and glossary concepts such as `szdg:DatumEvidenz` keep German-derived identifiers, because they belong to the live GAMS vocabulary and the glossary. Rename them together with the glossary and the presentation layer, or keep them?
- Einheitssachtitel. The former repository rules required `title[@type="Einheitssachtitel"]` in German and English, while the renderer groups a language-neutral one correctly in both languages ([COLLECTIONS](COLLECTIONS.md#rendering-contract-grouped-lists)). Is the bilingual form an editorial obligation?
- Rights. Every TEI header states CC BY 4.0 in `availability`, while the [README](../README.md#licence) says the rights of the archival research data remain with the archive. Which statement applies, and does the other change?
- Glossary. The German and English definitions of `Enclosures` and `AdditionalMaterial` are crossed ([DATA](DATA.md#glossary)). Which language version is canonical?
- Editorial rulings from the archive checkup. Whether an index entry counts an archival bundle or a correspondence relationship, what bracketed title dates mean, one notation for unidentified senders, and the classification vocabulary of the Aufsatzablage.
- Archive questions on missing scans and on dates only the originals can supply.
- NFC. The person index writes a large part of its names decomposed, and a few further files carry single decomposed characters. Normalise all TEI files to NFC, or leave the form as delivered?
- The root file `mail.md`, a mail text of July 2026 on the SZ-AAL/B correspondence, has no function in the repository. Remove it?

## Scripts and documentation

- `reconcile_klawiter.py` and `generate_instances.py` with `reconciliation_report.md` and `reconciliation_results.json` stay at the top level of `scripts/`. They belong with the ontology, and a move changes the generator comments of `ontology/klawiter-assertions.ttl` and `ontology/sample-instances.ttl`, `ontology/README.md` and [ONTOLOGY](ONTOLOGY.md), so it goes together with the next ontology regeneration.
- `scripts/check_data.py` runs before every staging package. Its checks for NFC, for correspondence dates after 1950 and for whitespace in `@ref` only warn until the operator decides NFC normalisation, the century corrections and the trimming. A decided check then moves into the enforced set with its remaining findings as known exceptions. The known exceptions of the enforced checks are the open findings listed in this plan.
- `scripts/checkup_2026_09_konvolute/fix_konvolut_defects.py --verify` finds, for several of its entries, neither the old nor the new value any more. Which later change replaced them is not yet traced.
- The Python tooling of the repository (`pyproject.toml`, `uv`, `ruff` configuration, pre-commit) is an operator decision. Until then the scripts touched in September 2026 are checked with the `ruff` rule set of the house style from the command line, and the formatter has not been run over the holdings.
- `scripts/staging_package/` and `scripts/datenkorrektur_2026_09_29/` have no README yet, although the [index](INDEX.md#scripts) names the first and the second holds three finished repair scripts with their logs.
- The release metadata in `CITATION.cff` (version and release date) names the state of the last Zenodo deposit and cannot be derived from the repository, which has no release tags. It needs the operator's confirmation with the next deposit.
- `scripts/SZ-AAL-Pipeline/` holds a second, diverging `szd_pipeline.py` beside `scripts/Processing Pipeline/` and has no README. Which one stays?

---
title: Handoff
project:
  name: Stefan Zweig Digital
  repository: https://github.com/chpollin/SZD
method:
  name: Promptotyping
  url: https://dhcraft.org/Promptotyping/
status: active
language: en
created: 2026-09-24
updated: 2026-12-23
---

# Handoff

The inbox for points handed over from other sessions, lanes or repositories, among them gams-www, that wait for integration or rejection. Each point carries `Received`, `Source`, `Target` and `Context`. Before a point is used, its source and current target are checked. Its durable content goes into the responsible document, the [journal](journal.md) records subject, source, target and result or reason for rejection, and the point is then removed here.

## Open handoff points

### Errors in the person and organisation indexes

- Received: 2026-10-31
- Source: szd-teiCrafter, LLM annotation run of 2026-10-31, checked against `data/register/szd-persons.json` and the GAMS TEI_SOURCE of `o:szd.organisation`
- Target: `data/Index/Person/SZDPER.xml`, `data/Index/Organisation/SZDORG.xml`, [data-quality](data-quality.md)
- Context: `SZDPER.2226` (Weisflog, Heinrich) carries GND 116402873, which is the GND of Herbert Reichner (`SZDPER.2188`). `SZDORG.15` has a private autograph dealer as main name and „The British Museum“ as its variants, which looks like a merge error. Seventeen organisation entries record superseded `SZDPER` identifiers in `idno[@subtype="superseded"]`; none of them is still in the person index, so references to them are stale.
- State on 2026-12-23: The shared GND and `SZDORG.15` stand in the [plan](plan.md#person-index), the second under the [organisation and location index](plan.md#organisation-and-location-index). The superseded identifiers are kept on purpose, because the RDF emits them as `dcterms:replaces` ([collections](collections.md#organisation-index-szdorg)), and no TEI file refers to them. The point can leave this inbox with its record in the journal.

### The project ODD has to allow agent provenance

- Received: 2026-10-31
- Source: szd-teiCrafter, ADR-016 and `knowledge/annotation.md`
- Target: the planned project ODD ([governance](governance.md)), [data-model](data-model.md)
- Context: The editor writes accepted agent proposals with `@resp="#resp-agent-annotation #resp-editor-review"` on `persName`, `placeName`, `orgName` and `date` in the body, and declares both roles as `respStmt` in `titleStmt`, a part of the header this repository owns. The ODD has to allow `@resp` there and the two `respStmt`, and a Schematron rule should check that every `@resp` token resolves, since RELAX NG does not. Person references are written as `#SZDPER.n` as in the holdings, places as GND and GeoNames in one `@ref`, organisations as the GND of the index entry or the SZDORG URI. These annotation rules (`knowledge/annotation.md` of szd-teiCrafter) are proposed as part of the ODD.

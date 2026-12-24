---
title: Stefan Zweig Digital Estate Ontology (SZDO)
project:
  name: Stefan Zweig Digital
  repository: https://github.com/chpollin/SZD
method:
  name: Promptotyping
  url: https://dhcraft.org/Promptotyping/
status: complete
language: en
created: 2026-03-29
updated: 2026-12-24
---

# Stefan Zweig Digital Estate Ontology (SZDO)

The SZDO is the formal OWL ontology for the digital estate (Nachlass) of Stefan Zweig. It models archival, bibliographic and biographical entities and their relations. Its archival backbone follows Records in Contexts (RiC-O), the work layer follows the IFLA Library Reference Model (LRM), and events and provenance follow the CIDOC Conceptual Reference Model (CRM). The Turtle sources are in [../ontology/](../ontology/), the generated reference is at https://chpollin.github.io/SZD/ontology/.

## 1. Two-layer architecture

Since v1.2.0 the SZDO builds on a generic estate ontology that other estate projects can reuse. As of v2.1.0 (`nachlass:` 0.3.0), every active `szdo:` class and shared property aligns to `nachlass:` via `rdfs:subClassOf` or `rdfs:subPropertyOf`, enforced by `ontology/validate.py`.

| Layer | Namespace and prefix | File | Purpose |
|-------|----------------------|------|---------|
| Generic | `https://w3id.org/nachlass#` (`nachlass:`) | `nachlass-ontology.ttl` (0.3.0) | Reusable core for any estate project |
| SZD | `https://gams.uni-graz.at/o:szd.ontology#` (`szdo:`) | `szd-ontology.ttl` (2.1.0) | GAMS PIDs, Klawiter integration, work types, legacy GAMS terms |

The SZDO imports `nachlass:` via `owl:imports` and specialises its core classes.

```
nachlass:Estate            <--- szdo:Estate
nachlass:Collection        <--- szdo:Collection
nachlass:Record            <--- szdo:Record (+ SZD record types, CorrespondenceItem)
nachlass:DigitalObject     <--- szdo:DigitalObject
nachlass:Work              <--- szdo:WorkIndexEntry (+ work types, Klawiter)
nachlass:Agent             <--- szdo:Agent (+ SZDPER, SZDORG)
nachlass:Event             <--- szdo:Event (+ BiographicalEvent, PublicationEvent, ScholarlyEvent)
nachlass:Place             <--- szdo:Place (+ SZDSTA)
```

## 2. Design principles

1. Archive first. RiC-O is the foundation for describing the estate material.
2. LRM-compatible work layer for the intellectual works.
3. CIDOC-CRM-compatible events for provenance and biography.
4. Linked data through GND, Wikidata, GeoNames and VIAF.
5. Bilingual labels and definitions in German and English.
6. Extensible for the Klawiter bibliography and later projects.
7. English identifiers that coincide with the production GAMS vocabulary wherever the meaning is the same (section 3).

## 3. Naming convention

- Identifiers are English and ASCII. Classes are UpperCamelCase, properties lowerCamelCase. The SHACL shapes 11 and 12 in `szd-shapes.ttl` enforce this for both `szdo:` and `nachlass:` OWL classes, object properties, datatype properties, annotation properties and plain `rdf:Property` declarations.
- The production vocabulary of GAMS (v0.x) lives in the same namespace and is produced by `szd-TORDF.xsl` in the presentation-layer repository (`ZIMLAB/szd`), which binds the namespace to the prefix `szd:`. Where a GAMS term has the same meaning as an SZDO concept, the GAMS term is the canonical SZDO identifier. This is why agent-role properties are bare role nouns (`author`, `sender`, `previousOwner`) and why some canonical names keep GAMS wording (`signature` for the shelfmark, `when` for the date, `page` for the page count, `writerForeword`). Live GAMS RDF nevertheless remains a legacy v0.x search projection (including undeclared wrapper classes and deprecated Part 10 terms) until a coordinated GAMS migration.
- Where GAMS uses a term with a different meaning, datatype or spelling, the SZDO concept has its own English name and the GAMS term stays as an `owl:deprecated` legacy term (section 11.3).
- Concepts without a GAMS term take their name from the English label or, where the ontology aligns with RiC-O or LRM, from that standard (`Record`, `Expression`, `Item`). Other object properties use `has`/`is` verbs (`hasPart`, `isPartOf`).
- Labels (`rdfs:label`) and definitions (`rdfs:comment`) stay bilingual. Only identifiers are English.
- Documentation uses the prefix `szdo:` throughout. `szd:` appears only when quoting the GAMS XSLT, and denotes the same namespace.
- The glossary concepts in `szdg:` are defined in `data/Glossary/szd-Glossary.xml` and keep their identifiers (for example `szdg:DatumEvidenz`).

## 4. External vocabularies

| Prefix | Namespace | Role |
|--------|-----------|------|
| `rico:` | `https://www.ica.org/standards/RiC/ontology#` | Archival core model |
| `lrm:` | `http://iflastandards.info/ns/lrm/lrmer/` | Work, expression, manifestation, item |
| `crm:` | `http://www.cidoc-crm.org/cidoc-crm/` | Events, provenance, actors |
| `skos:` | `http://www.w3.org/2004/02/skos/core#` | Controlled vocabularies (glossary) |
| `dc:` | `http://purl.org/dc/elements/1.1/` | Dublin Core elements |
| `dcterms:` | `http://purl.org/dc/terms/` | Dublin Core terms |
| `foaf:` | `http://xmlns.com/foaf/0.1/` | Basic person data |
| `schema:` | `https://schema.org/` | Schema.org bridge, mainly for Klawiter |
| `gams:` | `https://gams.uni-graz.at/o:gams-ontology#` | GAMS platform ontology |
| `szdg:` | `https://gams.uni-graz.at/o:szd.glossar#` | SZD glossary (SKOS) |
| `klawiter:` | `https://chpollin.github.io/klawiter-rescue/vocab/` | Klawiter bibliography |
| `gnd:` | `http://d-nb.info/standards/elementset/gnd#` | GND authority data |
| `wdt:` | `http://www.wikidata.org/prop/direct/` | Wikidata properties |
| `iiif:` | `http://iiif.io/api/presentation/3#` | IIIF Presentation API |

## 5. Class hierarchy

### 5.1 Archival layer

```
szdo:Estate                          ⊂ rico:RecordSet (fonds)
│
├── szdo:Collection                  ⊂ rico:RecordSet (series)
│   ├── szdo:WorksCollection         # manuscripts, typescripts, drafts
│   ├── szdo:CorrespondenceCollection
│   ├── szdo:AutographCollection     # autographs by third parties
│   ├── szdo:LibraryCollection       # reconstructed personal library
│   ├── szdo:PersonalDocumentsCollection
│   ├── szdo:EssayCollection
│   └── szdo:ThematicCollection      # curated theme pages
│
├── szdo:Record                      ⊂ rico:Record
│   ├── szdo:Manuscript
│   ├── szdo:Typescript
│   ├── szdo:CarbonCopyTypescript
│   ├── szdo:Notebook
│   ├── szdo:Ensemble                # Konvolut
│   ├── szdo:GalleyProof
│   ├── szdo:BundleOfCorrespondence
│   ├── szdo:CorrespondenceItem      # individual letter or postcard
│   ├── szdo:Autograph
│   ├── szdo:Book
│   └── szdo:PersonalDocument
│
└── szdo:DigitalObject               ⊂ rico:Instantiation
    ├── szdo:METSObject
    ├── szdo:IIIFManifest
    └── szdo:Facsimile
```

Since v2.1.0 (`nachlass:` 0.3.0), `szdo:Extent` is a subclass of `crm:E54_Dimension` and `szdo:Enclosure` is a subclass of `rico:RecordPart`; neither is a subclass of `szdo:Record`.

### 5.2 Work layer

```
szdo:WorkIndexEntry                  ⊂ lrm:E2, nachlass:Work
│  # abstract work, one entry of the work index SZDWRK
├── szdo:Expression                  ⊂ lrm:E3 (original text, translation, adaptation)
├── szdo:Manifestation               ⊂ lrm:E4 (published edition, Klawiter)
└── szdo:Item                        ⊂ lrm:E5 (physical copy)
```

The work types by content are `FictionalWork`, `EssayisticWork`, `BiographicalWork`, `HistoricalWork`, `DramaticWork`, `PoeticWork`, `CollectedWork` (with `szdo:hasPart`), `TranslationWork` (Zweig's translations of other authors) and `ForewordAfterword`. They are subclasses of `szdo:WorkIndexEntry` and intentionally not pairwise disjoint, because a work (for example *Montaigne* or *Sternstunden der Menschheit*) can belong to several genre categories at once. `szdo:SecondaryLiterature` (⊂ `schema:CreativeWork`) covers scholarly and journalistic works (monographs, dissertations, articles, reviews) about Zweig that are not part of the estate.

The abstract work is named `WorkIndexEntry` because GAMS types the SZDWRK entries with that class. The GAMS class `szd:Work` denotes the physical items of the works collection and therefore stays a legacy term under `szdo:Record` (section 11.3).

### 5.3 Agent layer

```
szdo:Agent                           ⊂ rico:Agent, crm:E39_Actor
├── szdo:Person                      ⊂ rico:Person, crm:E21_Person (SZDPER)
└── szdo:Organisation                ⊂ rico:CorporateBody, crm:E74_Group (SZDORG)
```

GAMS types the SZDPER entries as `szd:Agent` and the SZDORG entries as `szd:Organisation`.

Agent roles are properties.

| Property | Domain | Range | Meaning |
|----------|--------|-------|---------|
| `szdo:author` | owl:Thing | Agent | Author (person or organisation) |
| `szdo:editor` | Manifestation | Agent | Editor |
| `szdo:translator` | owl:Thing | Agent | Translator |
| `szdo:composer` | Expression | Agent | Composer of a setting |
| `szdo:illustrator` | Manifestation | Agent | Illustrator |
| `szdo:writerForeword` | Manifestation | Agent | Author of a foreword |
| `szdo:writerAfterword` | Manifestation | Agent | Author of an afterword |
| `szdo:sender` | Record | Agent | Sender (person or organisation, on bundle or single letter) |
| `szdo:receiver` | Record | Agent | Receiver (person or organisation, on bundle or single letter) |
| `szdo:scribalHand` | Record | Person | Person whose hand is identified on the document |
| `szdo:partyInvolved` | owl:Thing | Agent | Superproperty of all active roles |
| `szdo:affectedPerson` | Record | Person | Person the object is about, not an active participant |

The ten active roles above are subproperties of `szdo:partyInvolved` (`nachlass:partyInvolved`), which spans both archival records and LRM works/expressions/manifestations. `szdo:affectedPerson` is a subproperty of `rico:hasOrHadSubject` and not of `szdo:partyInvolved`.

### 5.4 Biographical and event layer

```
szdo:Event                           ⊂ crm:E5_Event
├── szdo:BiographicalEvent           (SZDBIO)
│   ├── szdo:Birth                   ⊂ crm:E67_Birth
│   ├── szdo:Death                   ⊂ crm:E69_Death
│   ├── szdo:Journey
│   ├── szdo:Encounter
│   ├── szdo:InstitutionalEvent
│   └── szdo:ExileEvent
├── szdo:PublicationEvent            # lifetime or posthumous publication
└── szdo:ScholarlyEvent              # symposia, conferences, exhibitions
```

### 5.5 Place layer

```
szdo:Place                           ⊂ rico:Place, crm:E53_Place
├── szdo:GeographicalPlace           # GeoNames-linked
├── szdo:Location                    # repository, one entry of SZDSTA
└── szdo:PlaceOfOrigin               # role-like class, not disjoint with GeographicalPlace
```

`szdo:Location` keeps the GAMS class name for the repositories of SZDSTA. Its English label is "Repository", and the generic layer calls the class `nachlass:Repository`. The three subclasses of `szdo:Place` are not declared disjoint, because one city can serve both as a `GeographicalPlace` and as a `PlaceOfOrigin`.

### 5.6 Provenance layer

```
szdo:ProvenanceEvent                 ⊂ szdo:Event, crm:E7_Activity (seeAlso crm:E8_Acquisition, crm:E10_Transfer_of_Custody)
    szdo:previousOwner → Agent
    szdo:subsequentOwner → Agent
szdo:ProvenanceFeatureInstance       ⊂ crm:E26_Physical_Feature (seeAlso crm:E37_Mark)
    szdo:hasFeatureType → skos:Concept (under szdg:ProvenanceFeature)
```

### 5.7 Physical description

| Property | Domain | Range | Glossary concept |
|----------|--------|-------|------------------|
| `szdo:writingMaterial` | Record | rdfs:Literal | `szdg:WritingMaterial` |
| `szdo:writingInstrument` | Record | rdfs:Literal | `szdg:WritingInstrument` |
| `szdo:extent` | Record | Extent | |
| `szdo:format` | Record | xsd:string | `szdg:PhysicalDescription` |
| `szdo:binding` | Book | rdfs:Literal | |
| `szdo:objectType` | Record | rdfs:Literal | |
| `szdo:identifyingInscription` | Record | rdfs:Literal | `szdg:IdentifyingInscription` |
| `szdo:incipit` | | xsd:string | `szdg:Incipit` |
| `szdo:enclosures` | Record | Enclosure | `szdg:Enclosures` |
| `szdo:language` | owl:Thing | owl:Thing (ISO 639-2 URI) | |
| `szdo:languageLabel` | | rdfs:Literal (uncoded fallback) | |

`szdo:Extent` carries `szdo:leafCount`, `szdo:page` and `szdo:piecesOfCorrespondence`. `szdo:language` is an `owl:ObjectProperty` for Library of Congress ISO 639-2 URIs, paired with the `owl:DatatypeProperty` `szdo:languageLabel` for uncoded literal fallbacks (preserving OWL 2 DL property disjointness). All text and temporal properties use datatypes from the W3C OWL 2 Datatype Map (`rdfs:Literal`, `xsd:string`, `xsd:integer`, `xsd:anyURI`); `szdo:title` and `szdo:name` are active `owl:DatatypeProperty` declarations with range `rdfs:Literal`, accommodating language-tagged estate titles/organisation names as well as untagged Klawiter titles and unparsed contributor blank nodes.

### 5.8 Glossary

The SKOS glossary (`szdg:`, `data/Glossary/szd-Glossary.xml`) stays the controlled vocabulary. Its main groups are the work terms (`szdg:Title`, `szdg:Incipit`, `szdg:WritingMaterial`, `szdg:WritingInstrument`, `szdg:PartiesInvolved`, `szdg:Date`, `szdg:IdentifyingInscription`, `szdg:PhysicalDescription`, `szdg:AdditionalMaterial`, `szdg:Enclosures`), the provenance features of the library (`szdg:ProvenanceFeature` with `Autograph`, `Binding`, `Insertion`, `Bookplate`, `Marginalia`, `Marker`, `Note`, `Stamp`, `Overpasting`, `RemovedPage`, `PresentationInscription`) and the date evidence scheme `szdg:DatumEvidenz`.

## 6. Identification

### 6.1 URI patterns

| Entity | URI pattern | Example |
|--------|-------------|---------|
| Estate (fonds) | `gams:{context-pid}` | `gams:context:szd` |
| Collection | `gams:{collection-pid}` | `gams:o:szd.werke` |
| Record | `gams:{object-pid}` | `gams:o:szd.270` |
| Record (catalogue entry) | `gams:{collection-pid}#{item-id}` | `gams:o:szd.werke#SZDMSK.6` |
| Work index entry | `gams:o:szd.werkindex#{id}` | `gams:o:szd.werkindex#SZDWRK.4` |
| Person | `gams:o:szd.personen#{id}` | `gams:o:szd.personen#SZDPER.1560` |
| Organisation | `gams:o:szd.organisation#{id}` | `gams:o:szd.organisation#SZDORG.1` |
| Location (repository) | `gams:o:szd.standorte#{id}` | `gams:o:szd.standorte#SZDSTA.1` |
| Glossary concept | `gams:o:szd.glossar#{id}` | `gams:o:szd.glossar#WritingMaterial` |
| Klawiter publication (GAMS) | `gams:o:szd.klawiter#{id}` | `gams:o:szd.klawiter#SZDKLA.3.1` |
| Klawiter entry (`reconciliation.ttl`) | `klawiter:entry/{id}` | `klawiter:entry/52` |

The patterns use the prefix `gams:` for `https://gams.uni-graz.at/` as shorthand. Turtle files write patterns with a fragment as full IRIs (`<https://gams.uni-graz.at/o:szd.werke#SZDMSK.6>`), because Turtle reads `#` in a prefixed name as the start of a comment.

### 6.2 External identifiers

| System | Property | URI pattern |
|--------|----------|-------------|
| GND | `szdo:gndIdentifier` | `http://d-nb.info/gnd/{id}` |
| Wikidata | `szdo:wikidataIdentifier` | `http://www.wikidata.org/entity/{id}` |
| VIAF | `szdo:viafIdentifier` | `http://viaf.org/viaf/{id}` |
| GeoNames | `szdo:geonamesIdentifier` | `https://sws.geonames.org/{id}/` |
| Shelfmark | `szdo:signature` | literal, for example `SZ-AAP/W4.1` |
| GAMS PID | `szdo:gamsIdentifier` | `o:szd.{number}` |

## 7. Core relations

### 7.1 Estate hierarchy

```turtle
szdo:contains          rdfs:domain szdo:Estate ;  rdfs:range szdo:Collection ;
                       rdfs:subPropertyOf nachlass:contains , rico:includesOrIncluded .
szdo:isPartOf          rdfs:domain szdo:Record ;  rdfs:range szdo:Collection ;
                       owl:inverseOf szdo:containsRecord ;
                       rdfs:subPropertyOf nachlass:isPartOf , rico:isOrWasIncludedIn .
szdo:hasDigitalObject  rdfs:domain szdo:Record ;  rdfs:range szdo:DigitalObject ;
                       rdfs:subPropertyOf nachlass:hasDigitalObject , rico:hasOrHadInstantiation .
```

The three properties use `rdfs:subPropertyOf` (not `owl:equivalentProperty`) against RiC-O 1.0, because `rico:includesOrIncluded` and `rico:hasOrHadInstantiation` carry broader domains and ranges than the SZD estate hierarchy and would otherwise cause unintended class inferences under OWL reasoning.

### 7.2 Records and works

`szdo:relationToWork` links a physical record (SZDMSK and other catalogues) to the abstract work it witnesses (SZDWRK). Its inverse is `szdo:hasManuscriptWitness`. GAMS already emits `szd:relationToWork` from the TEI keywords of type `work`.

```
szdo:WorkIndexEntry (SZDWRK.4 "Montaigne")
    ├── szdo:hasManuscriptWitness → szdo:Notebook (SZDMSK.6, SZ-AAP/W4.1)
    │   └── szdo:hasDigitalObject → szdo:METSObject (o:szd.271)
    │       └── szdo:hasFacsimile → szdo:Facsimile
    ├── szdo:hasManuscriptWitness → szdo:Manuscript (SZDMSK.7, SZ-AAP/W4.2)
    └── szdo:hasManuscriptWitness → szdo:Ensemble (SZDMSK.8, SZ-AAP/W4.3)
        └── szdo:scribalHand → Stefan Zweig, Lotte Zweig, Richard Friedenthal
```

### 7.3 Provenance

```
szdo:Book (SZDBIB.42)
    szdo:hasProvenance → szdo:ProvenanceEvent [
        szdo:previousOwner → Stefan Zweig ;
        szdo:subsequentOwner → later owner ] ;
    szdo:hasProvenanceFeature → szdo:ProvenanceFeatureInstance [
        szdo:hasFeatureType → szdg:Stamp ;
        szdo:description → "Bibliotheksstempel Zweig"@de ] .
```

### 7.4 Biographical events

A `szdo:BiographicalEvent` carries `szdo:when`, `szdo:hasPlace`, `szdo:concernsPerson` and `szdo:description`.

### 7.5 Date evidence

`szdo:certainty` records how certain a date is (TEI `@cert`). `szdo:dateEvidence` records where the date comes from and points to a concept of `szdg:DatumEvidenz`, which distinguishes a date from the document itself (`szdg:AusDokument`), inferred from context (`szdg:AusKontext`), from an external source (`szdg:AusExternerQuelle`) or unknown (`szdg:Unbekannt`). `szdo:notBefore` and `szdo:notAfter` take TEI `@notBefore` and `@notAfter`. The pattern follows the metadata model of the M³GIM project.

### 7.6 Holdings

`szdo:location` links a record to its `szdo:Location` (repository place) and is a subproperty of `nachlass:isHeldAt` and `rico:hasOrHadLocation` (`rdfs:seeAlso rico:hasOrHadHolder`, whose RiC-O range is `rico:Agent` rather than `rico:Place`). `szdo:signature` holds the shelfmark.

## 8. Klawiter integration

The Klawiter bibliography adds the reception and publication history and connects through the work layer.

| Klawiter entry type | SZDO |
|---------------------|------|
| `fiction` | `szdo:Manifestation` of a `szdo:FictionalWork` |
| `essay` | `szdo:Manifestation` of a `szdo:EssayisticWork` |
| `poetry` | `szdo:Manifestation` of a `szdo:PoeticWork` |
| `drama` | `szdo:Manifestation` of a `szdo:DramaticWork` |
| `collected-works` | `szdo:Manifestation` of a `szdo:CollectedWork` |
| `correspondence` | `szdo:Manifestation` (letter editions) |
| `film`, `dramatic-reading` | `szdo:Expression` (adaptation, performance) |
| `translation` | `szdo:Expression` (Zweig's translations) |
| `foreword` | `szdo:ForewordAfterword` |
| `historical-study` | `szdo:Manifestation` of `szdo:HistoricalWork` or `szdo:BiographicalWork` (operator decision 2026-11-29 in `klawiter-rescue`; `szd-ontology.ttl` v2.1.0 reflects this, while the unconfirmed draft `scripts/reconcile_klawiter.py` / `ontology/reconciliation.ttl` still lists it under secondary literature) |
| `secondary-literature` | `szdo:SecondaryLiterature` |
| `symposium` | `szdo:ScholarlyEvent` |

| Klawiter property | SZDO | Schema.org |
|-------------------|------|------------|
| `klawiter:title` | `szdo:title` | `schema:name` |
| `klawiter:year` | `szdo:dateOfPublication` | `schema:datePublished` |
| `klawiter:publisher` | `szdo:hasPublisher` (live `o:szd.klawiter` emits literal `szd:publisher` while authority links remain unconfirmed) | `schema:publisher` |
| `klawiter:location` | `szdo:hasPublicationPlace` (live `o:szd.klawiter` emits literal `szd:pubPlace` while authority links remain unconfirmed) | `schema:locationCreated` |
| `klawiter:pageCount` | `szdo:extent` → `szdo:Extent` / `szdo:page` (on records; `schema:numberOfPages` on manifestations) | `schema:numberOfPages` |
| `klawiter:translator` | `szdo:translator` | `schema:translator` |
| `klawiter:timePeriod` | `szdo:timePeriod` | |
| `klawiter:seeAlso` | `szdo:seeAlso` | `schema:isRelatedTo` |
| `klawiter:reprints` | `szdo:isReprintOf` | |
| `klawiter:translations` | `szdo:isTranslationOf` (at `szdo:Expression` level, linked to `Manifestation` via `szdo:isEmbodiedIn`) | `schema:workTranslation` |
| `klawiter:contentItems` | `szdo:hasPart` (at `szdo:CollectedWork` → `szdo:WorkIndexEntry` level; `schema:hasPart` on manifestations) | `schema:hasPart` |
| `klawiter:categories` | `szdo:category` | |

`scripts/reconcile_klawiter.py` matches Klawiter entries to SZDWRK by exact, normalised and fuzzy title matching (`difflib >= 0.85`, no GND matching) and writes unreviewed draft links to `ontology/reconciliation.ttl` (`szdo:hasManifestation` for primary works, `szdo:isSubjectOf` for secondary literature). The match report is `scripts/reconciliation_report.md`. These links are unconfirmed automated proposals (including false positives and `historical-study` misclassifications) pending an operator decision on retiring or replacing `reconciliation.ttl` with `klawiter-rescue`'s work-decision outputs ([plan](plan.md#reconciliation)).

Three conditions apply to a full semantic integration of the bibliography. They were taken over from project notes on 2026-12-23. How the present RDF of `o:szd.klawiter` maps entries and roles is described in [rdf-mapping](rdf-mapping.md#klawiter-bibliography).

- Expression level. SZDO follows LRM with work, expression, manifestation and item, while the Klawiter data link a work directly to a publication. Where the same translated text was reprinted in many editions, an expression between work and publication is needed to keep the translated text apart from the single edition.
- Level of the match. The printed volumes number single editions and contributions, while the wiki dump of 2021 mostly has pages that collect several editions. Equivalences between the sources and the reconciliation with SZDWRK therefore have to start from the single publication (`#entry=<id>&pub=<n>`) and not from the page.
- Roles. Secondary literature and works by others that Zweig edited, introduced or translated need an explicit role in place of a general `schema:author`, in line with the participation roles of SZDO.

## 9. Data sources

| TEI file | PID | SZDO class | GAMS class (v0.x) |
|----------|-----|------------|-------------------|
| `Work/SZDMSK.xml` | `o:szd.werke` | `szdo:Manuscript`, `szdo:Typescript`, `szdo:Notebook`, `szdo:Ensemble`, `szdo:GalleyProof` | `szd:Work` |
| `Correspondence/SZDKOR.xml` | `o:szd.korrespondenzen` | `szdo:BundleOfCorrespondence` | `szd:BundleOfCorrespondence` |
| `Correspondence/konvolute/*.xml` | `o:szd.korrespondenzen.*` | `szdo:CorrespondenceItem` | `szd:Correspondence` |
| `Autograph/SZDAUT.xml` | `o:szd.autographen` | `szdo:Autograph` | `szd:Autograph` |
| `Library/SZDBIB.xml` | `o:szd.bibliothek` | `szdo:Book` | `szd:Book` |
| `PersonalDocument/SZDLEB.xml` | `o:szd.lebensdokumente` | `szdo:PersonalDocument` | `szd:PersonalDocument` |
| `Aufsatzablage/SZDESS.xml` | `o:szd.aufsatzablage` | `szdo:Record` (essay material) | `szd:Essay` |
| `Biography/SZDBIO.xml` | `o:szd.lebenskalender` | `szdo:BiographicalEvent` | `szd:BiographicalEvent` |
| `Index/Person/SZDPER.xml` | `o:szd.personen` | `szdo:Person` | `szd:Agent` |
| `Index/Organisation/SZDORG.xml` | `o:szd.organisation` | `szdo:Organisation` | `szd:Organisation` |
| `Index/Location/SZDSTA.xml` | `o:szd.standorte` | `szdo:Location` | `szd:Location` |
| `Index/Werke/SZDWRK.xml` | `o:szd.werkindex` | `szdo:WorkIndexEntry` | `szd:WorkIndexEntry` |
| `Glossary/szd-Glossary.xml` | `o:szd.glossar` | `skos:ConceptScheme` (`szdg:`) | |
| `Klawiter/SZDKLA.xml` | `o:szd.klawiter` | `szdo:Manifestation` | `szd:Manifestation` |
| theme files | `o:szd.thema.*` | `szdo:ThematicCollection` | `szd:Collection` |
| METS files | `o:szd.{N}` | `szdo:METSObject` | |

The organisation index SZDORG is its own GAMS object. The template `Organisationen` in `szd-TORDF.xsl` selects it by PID and types its entries as `szd:Organisation`, because the repository list SZDSTA is also a `listOrg`. Collection details are in [collections.md](collections.md). GAMS v0.x classes without a dedicated SZDO counterpart (`szd:Essay`, `szd:PhysicalDescription`, `szd:Binding`, `szd:pubDateStmt`, `szd:creationStmt`) are not modelled in the formal ontology (`szd:Correspondence` corresponds conceptually to `szdo:CorrespondenceItem` since v2.1.0, without a deprecated alias in Part 10).

## 10. Competency questions

`ontology/validate.py` executes 21 SPARQL ASK queries: 6 TBox checks against the merged ontology and 15 ABox queries against the OWL 2 RL deductive closure of `sample-instances.ttl` (which exercises estate collections, `owl:inverseOf`-inferred manuscript witnesses via generic `nachlass:`, full WEMI traversal through `lrm:R2`/`R3`/`R4` and `isEmbodiedIn`, translation expressions via `isTranslationOf`, multi-genre works, provenance chains and physical provenance features, scribal hands and shelfmarks, Klawiter manifestations with language URIs, uncoded `languageLabel` fallbacks and typed `szdo:Person` blank nodes via `szdo:name`, corporate senders and publishers, active `partyInvolved` superproperty inference vs thematic `affectedPerson`, SKOS date evidence, `Extent` and `Enclosure` non-`Record` typing, overlapping `GeographicalPlace`/`PlaceOfOrigin`, non-biographical `ScholarlyEvent`, and `SecondaryLiterature`). Of the 17 narrative design questions below, numbers 8, 10, 11, 12, 14 and 15 do not yet have dedicated SPARQL queries in `validate.py` (numbers 8, 14 and 15 are not yet modelled as executable paths in `sample-instances.ttl`).

Archive
1. Which collections does the estate comprise?
2. Which manuscript witnesses exist for a work?
3. What is the provenance chain of a library book?
4. Which scribal hands appear on a manuscript?
5. Where is an object held and under which shelfmark?

Work
6. Which published editions exist for a work? (Klawiter)
7. Into which languages was a work translated? (Klawiter)
8. How did a text develop from notebook to print?
9. Which secondary literature exists on a work? (Klawiter)

Biography
10. Which life events are linked to a place?
11. Which correspondence partners did Zweig have in a period?
12. Which works were written in a phase of his life?

Linking
13. Can a Klawiter entry be assigned to an SZD work index entry?
14. Which GND entity connects a Klawiter author with an SZD person?
15. Are there SZD manuscript witnesses for first editions recorded by Klawiter?
16. Can active participants be told apart from persons an object is about? (`szdo:partyInvolved` against `szdo:affectedPerson`)
17. Can the evidence of a date be qualified? (`szdo:dateEvidence`, `szdo:when`, `szdo:certainty`)

## 11. Versions and GAMS alignment

### 11.1 Versions

| Version | Location | Change |
|---------|----------|--------|
| v0.x | GAMS (stefanzweig.digital) | Implicit in `szd-TORDF.xsl`, English camelCase terms, in production |
| v1.0.0 | GitHub Pages | Formal OWL ontology with German identifiers, RiC-O, LRM and CRM alignments, GAMS compatibility layer |
| v1.1.0 | GitHub Pages | Date evidence (SKOS), agent role hierarchy, RiC-O alignments, SHACL shape for date evidence, Klawiter corrections |
| v1.2.0 | GitHub Pages | Two layers, generic `nachlass:` ontology extracted and imported, generalisation competency questions |
| v2.0.0 | GitHub Pages | English identifiers only, GAMS terms canonical where the meaning is the same, compatibility layer reduced to legacy GAMS terms, `nachlass:` 0.2.0 with English identifiers |
| v2.1.0 | GitHub Pages | Strict OWL 2 DL remediation (W3C OWL 2 Datatype Map, §5.8.1 external entity declarations), complete `szdo:`-to-`nachlass:` alignment, official IFLA LRM-ER IRIs (`E2`–`E5`, `R2`–`R4`), `isEmbodiedIn`, `CorrespondenceItem`, `Event` above `BiographicalEvent`/`PublicationEvent`/`ScholarlyEvent`/`ProvenanceEvent`, non-conflicting RiC-O 1.0 `subClassOf`/`subPropertyOf` alignments (`rico:hasOrHadInstantiation`), taxonomic fixes (`Extent` ⊂ `crm:E54_Dimension`, `Enclosure` ⊂ `rico:RecordPart`, `ProvenanceEvent` ⊂ `crm:E7_Activity`, `ProvenanceFeatureInstance` ⊂ `crm:E26_Physical_Feature`, `SecondaryLiterature` ⊂ `schema:CreativeWork`, WEMI disjointness, non-disjoint genres and places), active `szdo:name`, `szdo:language` as `owl:ObjectProperty` + `szdo:languageLabel`, `o:szd.aufsatzablage` PID fix, 16 SHACL shapes and 7-stage OWL 2 DL/RL validator; `nachlass:` 0.3.0 |

```turtle
owl:versionInfo "2.1.0" ;
owl:versionIRI <https://gams.uni-graz.at/o:szd.ontology/2.1.0> ;
owl:priorVersion <https://gams.uni-graz.at/o:szd.ontology/2.0.0> ;
owl:incompatibleWith <https://gams.uni-graz.at/o:szd.ontology/1.2.0> ;
owl:imports <https://w3id.org/nachlass> ;
```

### 11.2 Decisions of v2.0.0

- The German identifiers of v1.2.0 are dropped without `owl:deprecated` aliases. The operator decided on 2026-09-23 and 2026-09-24 that the formal ontology carries no German identifiers, and deprecated aliases would keep them in it. v1.x was published only as files and documentation of this repository, no live data, script or validation step uses its identifiers, and `migration-v2.csv` (section 11.4) translates old IRIs for anyone who holds them.
- The v2.0.0 migration changed neither `szd-TORDF.xsl` in `ZIMLAB/szd` nor the live RDF of GAMS. Shared canonical terms coincide in name with GAMS, while live GAMS RDF remains a legacy v0.x search projection (including undeclared wrapper classes and deprecated Part 10 terms) rather than full v2.x OWL/SHACL conformance.
- The v1.x compatibility layer declared equivalences from the GAMS terms to the German terms. For every pair with the same meaning the GAMS term is now itself the canonical term, so live data needs no equivalence axiom.
- `szd:Work` (physical items of the works collection) was declared equivalent to the record class. v2.0.0 makes it a subclass of `szdo:Record`, because books, letters and autographs are records but not `szd:Work`.
- `szd:ProvenanceCharacteristic` aggregates all features of one book as literals, while `szdo:ProvenanceFeatureInstance` describes one feature. The former equivalence is replaced by `rdfs:seeAlso`, and the same holds for `szd:provenanceCharacteristic` and `szdo:hasProvenanceFeature`.
- `szd:secretarialHand` and `szd:pubPlace` are literal-valued, their SZDO successors `szdo:scribalHand` and `szdo:hasPublicationPlace` are object properties. An `owl:equivalentProperty` between a datatype and an object property is not valid OWL 2 DL, so both link with `rdfs:seeAlso`.
- `szd:relationToPerson` (any person keyword) is broader than `szdo:affectedPerson` (keywords of type `person_affected`). It keeps `rico:hasOrHadSubject` as superproperty instead of the former equivalence.
- Where GAMS has two terms for one concept with matching property kind, one becomes canonical and the other stays equivalent (`szdo:description` with `szd:content` and `szd:desc`; `szd:pubDate` links to `szdo:dateOfPublication` via `rdfs:seeAlso` since v2.1.0 because live GAMS emits `szd:pubDate` as an object property pointing to a `szd:pubDateStmt` wrapper).
- GAMS spellings that are not English words stay legacy terms (`szd:Enclosur` for `szdo:Enclosure`, `szd:objecttyp` for `szdo:objectType`).
- `szdo:Organisation` corresponds to the organisation index (`o:szd.organisation`) and `szdo:Location` to the repository list (`o:szd.standorte`), as GAMS produces them.

### 11.3 Legacy GAMS terms (PART 10 of `szd-ontology.ttl`)

These GAMS terms stay in live data and are `owl:deprecated` for new modelling.

| GAMS term | Relation to v2.1.0 |
|-----------|--------------------|
| `szd:Work` | `rdfs:subClassOf szdo:Record` |
| `szd:Enclosur` | `owl:equivalentClass szdo:Enclosure` |
| `szd:PublicationStmt` | `rdfs:subClassOf szdo:Manifestation` |
| `szd:ProvenanceCharacteristic` | `rdfs:seeAlso szdo:ProvenanceFeatureInstance` |
| `szd:OriginalShelfmark` | `rdfs:subClassOf szdo:Record` |
| `szd:objecttyp` | `owl:equivalentProperty szdo:objectType` |
| `szd:content`, `szd:desc` | `owl:equivalentProperty szdo:description` |
| `szd:pubDate` | `owl:ObjectProperty`, `rdfs:seeAlso szdo:dateOfPublication` (live GAMS points to `szd:pubDateStmt` wrapper resource) |
| `szd:gnd`, `szd:wikidata` | `owl:ObjectProperty`, `rdfs:seeAlso szdo:gndIdentifier`, `szdo:wikidataIdentifier` (live GAMS emits `rdf:resource` URIs, whereas `*Identifier` are datatype properties) |
| `szd:relationToPerson` | `rdfs:subPropertyOf rico:hasOrHadSubject`, `rdfs:seeAlso szdo:affectedPerson` |
| `szd:secretarialHand` | `rdfs:seeAlso szdo:scribalHand` |
| `szd:pubPlace` | `rdfs:seeAlso szdo:hasPublicationPlace` |
| `szd:publisher` | `rdfs:seeAlso szdo:hasPublisher` |
| `szd:provenanceCharacteristic` | `rdfs:seeAlso szdo:hasProvenanceFeature` |
| `szd:facsimile` | `rdfs:seeAlso szdo:hasDigitalObject` |
| `szd:hasContentRelation` | `rdfs:seeAlso szdo:seeAlso` |
| `szd:acquired`, `szd:provenance`, `szd:stamp` | `rdfs:seeAlso` to the provenance properties |
| `szd:relationTo`, `szd:glossar`, `szd:settlement`, `szd:text`, `szd:head`, `szd:additionalMaterial`, `szd:edition`, `szd:series`, `szd:piecesOfEnclosures` | no direct counterpart, documented in the comment (`szdo:name` moved to Part 8.2 as an active canonical `owl:DatatypeProperty` in v2.1.0) |

`szd:glossar` and the hybrid spelling `szd:objecttyp` are the only German-derived identifiers left in the ontology. Both are live GAMS terms, declared here only as deprecated legacy terms, and can only disappear together with a change of `szd-TORDF.xsl`. The concepts of the date evidence scheme (`szdg:DatumEvidenz` and its members) also keep German identifiers, because they belong to the SKOS glossary of GAMS (section 5.8), not to the ontology.

### 11.4 Mapping of the v1.2.0 identifiers

[../ontology/migration-v2.csv](../ontology/migration-v2.csv) maps every retired identifier of `szdo:` v1.2.0 and `nachlass:` 0.1.0 to its successor, with full IRIs, the kind of term and the source of the new name. The source is the GAMS term where one with the same meaning exists, the RiC-O or LRM term where the ontology aligns with that standard, and otherwise the English label. `validate.py` reads the file and fails if a retired identifier reappears in the ontology or in the generated RDF.

One retired name needs care. v1.2.0 `szdo:Werk` (the abstract work) becomes `szdo:WorkIndexEntry`, while `szdo:Work` is the deprecated GAMS class for the physical items of the works collection.

The generic layer uses the same names except where the SZD name follows a GAMS peculiarity. There `nachlass:` 0.3.0 uses plain English names, which are `Work` (SZD `WorkIndexEntry`), `Repository` (`Location`), `isManifestationOf` (`relationToWork`), `isHeldAt` (`location`), `hasEnclosure` (`enclosures`), `hasExtent` (`extent`), `shelfmark` (`signature`), `originalTitle` (`originaltitle`), `pageCount` (`page`), `pieceCount` (`piecesOfCorrespondence`), `date` (`when`), `dateOfBirth` (`birth`), `dateOfDeath` (`death`). Unchanged identifiers are `Autograph`, `IIIFManifest`, `Manifestation`, `Organisation`, `Person`, `format`, `incipit`, the external identifier properties and `gamsIdentifier`.

## 12. Known gaps

| Gap | Possible approach |
|-----|-------------------|
| Address structure is not modelled | `schema:PostalAddress` |
| Name variants and pseudonyms beyond `szdo:nameVariant` | `skos:altLabel` |
| Work relations of compilations are only schema-level (`szdo:hasPart`, `szdo:isPartOfWork`) | instance data from SZDWRK |
| `ontology/reconciliation.ttl` holds unconfirmed title-only draft links (including `historical-study` under `SecondaryLiterature` and stale `klawiter:` namespace) | operator decision to retire or rebuild from `klawiter-rescue` work decisions ([plan](plan.md#reconciliation)) |
| Live GAMS RDF (`szd-TORDF.xsl`) remains a legacy v0.x search projection with 6 undeclared classes (`Essay`, `Correspondence`, `PhysicalDescription`, `Binding`, `pubDateStmt`, `creationStmt`), 16 undeclared predicates (including `publicationStmt`) and 25 deprecated Part 10 predicates required by live SPARQL queries; `szd-TORDF.xsl` for Klawiter (`041254c`) also emits literal `szd:language` for `sh` and `xsd:gYear` on `szd:dateOfPublication` | coordinated future GAMS relaunch migrating `szd-TORDF.xsl` and SPARQL queries together |
| Latent WEMI `Item` vs `Manifestation` disjointness tension on `szdo:Book`: `szdo:Item` describes itself as a bridge to `szdo:Record`, while `editor`, `illustrator`, `writerForeword`, `writerAfterword` and `dateOfPublication` carry domain `Manifestation`, so dual-typing a library `Book` as `Item` with those properties triggers an OWL disjointness clash (`curate review`, 2026-12-24) | operator modelling choice: widen those domains to `owl:Thing` or link `Book`/`Record` to `Manifestation`/`Item` via an explicit property instead of dual typing |
| Legacy Part 10.1 classes `szdo:OriginalShelfmark` and `szdo:PublicationStmt` retain `rdfs:subClassOf` (`Record`, `Manifestation`) rather than `rdfs:seeAlso` | replace with `rdfs:seeAlso` in the next ontology edit |
| `scripts/generate_instances.py` is outdated (emits `xsd:date` and only 5 collections) and would overwrite the hand-curated `ontology/sample-instances.ttl` and break `validate.py` | retire or rewrite to emit multi-layer v2.1.0 sample instances |
| Documentation site drift: `generate_docs.py` omits the 5 deprecated Part 10.1 classes and `owl:AllDisjointClasses` and leaves German labels in the EN sidebar; `generate_graph.py` drops `owl:Thing`-domain and `skos:Concept`-range edges; static `docs/{index,project,downloads}` pages still cite `v1.2.0` and `o:szd.essays` | align generators and static `docs/` pages in a documentation pass |
| `data/Glossary/szd-Glossary.xml` uses non-standard `skos:Schema` (required while `szd-static.xsl` matches `//skos:Schema[1]/@rdf:about`), has a dangling `skos:hasTopConcept` `#Standorte` and crossed DE/EN definitions for `Enclosures` / `AdditionalMaterial` | operator decision on glossary wording ([plan](plan.md#data-questions)) and coordinated `szd-static.xsl` update |
| `klawiter-rescue` maintains four frozen local research SHACL pilots beside its three active production contracts (now registered in `klawiter-rescue/data/schema/README.md`) | operator lifecycle decision on retaining or archiving the frozen pilots |

## 13. Serialisation

- Turtle (`.ttl`) is the primary format.
- JSON-LD (`docs/ontology/szd-ontology.jsonld`) is generated for web use.
- The glossary stays in `szd-Glossary.xml`.

## 14. Validation

`python ontology/validate.py` runs seven stages.

| Stage | Method | Checks |
|-------|--------|--------|
| 1. Syntax | rdflib Turtle parser | valid Turtle for both ontology layers, SHACL shapes and sample instances |
| 2. Metrics & alignment | structural inspection | active class/property counts and strict check that every active `szdo:` class and shared property aligns to `nachlass:` |
| 3. SHACL | pySHACL (`inference="rdfs"`) with 16 shapes in `szd-shapes.ttl` | bilingual labels, comments, property domains and ranges, instance constraints (including `Person` `surname|name`, `Manifestation`, `ProvenanceFeatureInstance`, ISO dates), ASCII naming convention across all property types, plus non-vacuous check that every instance shape executes on >=1 node |
| 4. OWL 2 DL & OWL 2 RL | profile checks + `owlrl` deductive closure | strict W3C OWL 2 DL checks (property punning, object/datatype axiom crossings, W3C OWL 2 Datatype Map across ranges and sample literals, §5.8.1 external entity declarations, cycles, inverse symmetry, retired v1.2.0 IRI guard) plus `owlrl` OWL 2 RL ABox closure over `sample-instances.ttl` with embedded RiC-O 1.0, IFLA LRM-ER and CIDOC-CRM axioms and a planted-clash self-test (checks instantiated sample nodes only; uninstantiated TBox classes are not tableau-checked, and `nachlass-ontology.ttl` is not validated standalone) |
| 5. OntoClean | transitive graph check | rigidity propagation across the class hierarchy and category boundaries (`Extent`/`Enclosure` not under `Record`, `ProvenanceFeatureInstance` not under `Event`) |
| 6. Competency questions | SPARQL ASK (21 queries) | 6 TBox checks and 15 ABox queries executed against the OWL-RL-expanded `sample-instances.ttl` |
| 7. Glossary diagnostics | XML/RDFLib check | non-blocking warnings for `data/Glossary/szd-Glossary.xml` (`skos:Schema`, dangling `hasTopConcept`) and explicit validation scope statement |

Deprecated legacy terms are excluded from the label, domain and hierarchy checks, but not from the naming convention. A missing shelfmark on a record is a SHACL warning, not a violation, because books in private ownership carry inventory numbers but no shelfmark. `reconciliation.ttl` is an unconfirmed draft link set without entity descriptions and is not SHACL-validated.

## 15. Documentation site

`ontology/generate_docs.py` builds https://chpollin.github.io/SZD/ontology/ with rdflib, including a German and English toggle, anchors per class and property (`#Manuscript`, `#scribalHand`), Turtle and JSON-LD downloads and the interactive graph `visualize.html`. The workflow `.github/workflows/deploy-ontology-docs.yml` validates and regenerates the site when the ontology changes. The canonical namespace stays `https://gams.uni-graz.at/o:szd.ontology#`, and the site is linked through `rdfs:isDefinedBy`.

## References

- Records in Contexts (RiC-O), https://www.ica.org/standards/RiC/ontology
- IFLA LRM, https://www.ifla.org/publications/ifla-library-reference-model
- CIDOC-CRM, https://www.cidoc-crm.org/
- SKOS, https://www.w3.org/TR/skos-reference/
- TEI P5, https://tei-c.org/guidelines/
- GAMS ontology, https://gams.uni-graz.at/o:gams-ontology
- Regeln zur Erschließung von Nachlässen und Autographen (RNA), http://kalliope-verbund.info

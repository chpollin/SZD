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
updated: 2026-12-27
---

# Stefan Zweig Digital Estate Ontology (SZDO)

The SZDO is the formal OWL ontology for the digital estate (Nachlass) of Stefan Zweig. It models archival, bibliographic and biographical entities and their relations. Its archival backbone follows Records in Contexts (RiC-O 1.1), the work layer follows the IFLA Library Reference Model (LRM), and events and provenance follow the CIDOC Conceptual Reference Model (CRM 7.1.3). The generic estate core `nachlass:` is specified as a RiC-O extension for literary and personal archives in the [RiC-O extension proposal](RICO-EXTENSION-PROPOSAL.md). The Turtle sources are in [../ontology/](../ontology/), the generated reference is at https://chpollin.github.io/SZD/ontology/.

## 1. Layers

Since v1.2.0 the SZDO builds on a generic estate ontology that other estate projects can reuse. Every active `szdo:` class and shared property aligns to `nachlass:` via `rdfs:subClassOf` or `rdfs:subPropertyOf`, enforced by `ontology/validate.py`.

| Layer | Namespace and prefix | File | Purpose |
|-------|----------------------|------|---------|
| Generic | `https://w3id.org/nachlass#` (`nachlass:`) | `nachlass-ontology.ttl` (0.4.0) | Reusable RiC-O extension for any estate project |
| SZD | `https://gams.uni-graz.at/o:szd.ontology#` (`szdo:`) | `szd-ontology.ttl` (2.2.0) | GAMS PIDs, Klawiter integration, work types, legacy GAMS terms |
| Assertions | `https://w3id.org/grounds#` (`grounds:`) | `grounds.ttl` (0.2.0) | Statements about a resource with producer, evidence, status and kind of not-knowing |

The SZDO imports `nachlass:` via `owl:imports` and specialises its core classes.

```
nachlass:Estate            <--- szdo:Estate
nachlass:Collection        <--- szdo:Collection
nachlass:Record            <--- szdo:Record (+ SZD record types, CorrespondenceItem)
nachlass:DigitalObject     <--- szdo:DigitalObject
nachlass:Work              <--- szdo:WorkIndexEntry (+ work types, Klawiter)
nachlass:Agent             <--- szdo:Agent (+ SZDPER, SZDORG)
nachlass:Event             <--- szdo:Event (+ BiographicalEvent, PublicationEvent, ScholarlyEvent)
nachlass:Place             <--- szdo:Place
nachlass:Repository        <--- szdo:Location (SZDSTA, an agent)
```

The two object layers describe what the estate holds. The assertion module `grounds:` (on W3C PROV-O) holds what is said about it whenever the saying needs grounds of its own, such as a dating, an identification, a catalogue contradiction or a link to an external bibliography. A `grounds:Assertion` names the resource it is about (`grounds:about`), the object-layer property it proposes (`grounds:property`) with its value, the run that produced it, its evidence and its status.

The operator chose on 2026-12-27 to publish the module under a namespace of its own instead of `https://w3id.org/nachlass/assertion#`. An assertion attaches to any resource that has an IRI, so the module does not presuppose an estate, and the former prefix `nla:` is in use for the National Library of Australia. Status values (`grounds:StatusScheme`) and the three kinds of not-knowing `notChecked`, `noResult` and `absenceStated` (`grounds:GapKindScheme`) are concepts of the module, mapped to their counterparts in the Findbuch core model with `skos:exactMatch` or `skos:closeMatch`.

Only a person confirms, rejects or releases, and never against another person's opposite verdict. A rule program confirms by rule only when a person has validated it (`grounds:validatedBy`), meaning that the person ran it over the real data and checked it against known cases. An LLM agent may propose and review, and its review leaves the status unchanged. The verdict of a review concerns the proposed value, while a correction of its qualification, such as the relation kind, goes into `grounds:suggestedRelationKind`. `grounds-shapes.ttl` states these rules in SHACL. `materialise-confirmed.rq` projects confirmed and validly rule-confirmed assertions into the object layer as plain triples, except confirmed date ranges, which have no single value. A confirmed assertion leaves the object layer only when a confirmed later assertion supersedes it.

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
| `klawiter:` | `https://chpollin.github.io/klawiter-rescue/id/` | Klawiter records |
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
├── szdo:Ensemble                    ⊂ rico:RecordSet (Konvolut)
├── szdo:BundleOfCorrespondence      ⊂ rico:RecordSet
│
├── szdo:Record                      ⊂ rico:Record
│   ├── szdo:Manuscript
│   ├── szdo:Typescript
│   ├── szdo:CarbonCopyTypescript
│   ├── szdo:Notebook
│   ├── szdo:GalleyProof
│   ├── szdo:CorrespondenceItem      # individual letter or postcard
│   ├── szdo:Autograph
│   ├── szdo:Book                    ⊂ szdo:Item, nachlass:Book as well
│   └── szdo:PersonalDocument
│
└── szdo:DigitalObject               ⊂ nachlass:Instantiation
    └── szdo:Facsimile
```

A record is the content, an instantiation one of its carriers (carbon copy, typescript, facsimile, digital surrogate, see `nachlass:InstantiationKindScheme`). Properties for physical description, shelfmark, extent and provenance take a record resource or an instantiation as subject, so a bundle or ensemble is not inferred to be a record. `nachlass:recordSetBasis` states whether a record set is a transmitted order, an archival arrangement or a thematic view (`nachlass:RecordSetBasisScheme`). `szdo:METSObject` and `szdo:IIIFManifest` describe digital surrogates (`nachlass:DigitalSurrogateDocument`) and are not instantiations. `szdo:Extent` is a subclass of `rico:Extent` and `crm:E54_Dimension`, `szdo:Enclosure` of `rico:RecordPart`.

The record types are not declared disjoint since v2.2.0, because they mix carrier form (notebook, galley proof) and writing technique (manuscript, typescript), and one record can fall under several of them.

### 5.2 Work layer

```
szdo:WorkIndexEntry                  ⊂ lrm:E2, nachlass:Work
│  # abstract work, one entry of the work index SZDWRK
├── szdo:Expression                  ⊂ lrm:E3 (original text, translation, adaptation)
├── szdo:Manifestation               ⊂ lrm:E4 (published edition, Klawiter)
└── szdo:Item                        ⊂ lrm:E5 (physical copy)
```

The work types by content are `FictionalWork`, `EssayisticWork`, `BiographicalWork`, `HistoricalWork`, `DramaticWork`, `PoeticWork`, `CollectedWork` (with `szdo:hasPart`) and `ForewordAfterword`. They are subclasses of `szdo:WorkIndexEntry` and intentionally not pairwise disjoint, because a work (for example *Montaigne* or *Sternstunden der Menschheit*) can belong to several genre categories at once. `szdo:TranslationWork` is deprecated, because a translation is an expression of the translated work (`szdo:Expression`). `szdo:SecondaryLiterature` (⊂ `schema:CreativeWork`) covers scholarly and journalistic works (monographs, dissertations, articles, reviews) about Zweig that are not part of the estate.

The LRMer classes are addressed by their element numbers, because LRMer declares no `lrm:Work`. Verified subproperty alignments cover `hasExpression` (`lrm:R2`), `isEmbodiedIn` (`lrm:R3`), `hasItem` (`lrm:R4`), `hasPublisher` (`lrm:R7`), `isSubjectOf` (`lrm:R12i`), `hasPart` (`lrm:R18`), `isAdaptationOf` (`lrm:R22`), `isTranslationOf` (`lrm:R24`) and `isReprintOf` (`lrm:R27i`).

The abstract work is named `WorkIndexEntry` because GAMS types the SZDWRK entries with that class. The GAMS class `szd:Work` denotes the physical items of the works collection and stays a legacy term (section 11.3).

### 5.3 Agent layer

```
szdo:Agent                           ⊂ rico:Agent, crm:E39_Actor
├── szdo:Person                      ⊂ rico:Person, crm:E21_Person (SZDPER)
├── szdo:Organisation                ⊂ rico:CorporateBody, crm:E74_Group (SZDORG)
└── szdo:Location                    ⊂ nachlass:Repository, holder of records (SZDSTA)
```

GAMS types the SZDPER entries as `szd:Agent` and the SZDORG entries as `szd:Organisation`.

Agent roles are properties.

| Property | Domain | Range | Meaning |
|----------|--------|-------|---------|
| `szdo:author` | record resource, instantiation, work, expression or manifestation | Agent | Author (person or organisation) |
| `szdo:editor` | Manifestation | Agent | Editor |
| `szdo:translator` | as `szdo:author` | Agent | Translator |
| `szdo:composer` | Expression | Agent | Composer of a setting |
| `szdo:illustrator` | Manifestation | Agent | Illustrator |
| `szdo:writerForeword` | Manifestation | Agent | Author of a foreword |
| `szdo:writerAfterword` | Manifestation | Agent | Author of an afterword |
| `szdo:sender` | Record or BundleOfCorrespondence | Agent | Sender (person or organisation, on bundle or single letter) |
| `szdo:receiver` | Record or BundleOfCorrespondence | Agent | Receiver (person or organisation, on bundle or single letter) |
| `szdo:scribalHand` | Instantiation | Person | Person whose hand is identified on the carrier |
| `szdo:partyInvolved` | as `szdo:author` | Agent | Superproperty of all active roles |
| `szdo:affectedPerson` | RecordResource | Person | Person the object is about, not an active participant |

The ten active roles above are subproperties of `szdo:partyInvolved`. `sender` aligns with `rico:hasSender`, `receiver` with `rico:hasAddressee` and `composer` with `lrm:R6`. `author` and `translator` have no LRMer superproperty, because the data use them on records and manifestations as well, and the LRMer domains of `lrm:R5` and `lrm:R6` would type those as work or expression. `scribalHand` applies to a carrier only. RiC-O 1.1 defines `rico:hasCreator` on an instantiation as a contribution to its production, so a secretary or copyist is not inferred to be the intellectual creator of the record. `szdo:affectedPerson` is a subproperty of `rico:hasOrHadSubject` and stands outside `szdo:partyInvolved`.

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
└── szdo:PlaceOfOrigin               # deprecated, use szdo:hasPlaceOfOrigin with a place
```

`szdo:Location` keeps the GAMS class name for the repositories of SZDSTA. Its English label is "Repository", and the generic layer calls the class `nachlass:Repository`. Since v2.2.0 it is an agent and no longer a place, because RiC-O requires the holder of a record to be an agent. SZDSTA includes private owners, so the class is a subclass of `szdo:Agent` and not of `szdo:Organisation`. The city of a repository is linked with `rico:agentHasOrHadLocation`.

### 5.6 Provenance layer

```
szdo:ProvenanceEvent                 ⊂ szdo:Event, crm:E7_Activity (seeAlso crm:E8_Acquisition, crm:E10_Transfer_of_Custody)
    szdo:previousOwner → Agent
    szdo:subsequentOwner → Agent
szdo:ProvenanceFeatureInstance       ⊂ crm:E25_Human-Made_Feature (seeAlso crm:E37_Mark)
    szdo:hasFeatureType → skos:Concept (under szdg:ProvenanceFeature)
```

Physical marks such as stamps, bookplates and marginalia stay in the object layer as physical features (`crm:P56_bears_feature`, typed with `crm:P2_has_type`), while the attribution of a mark to a person is an assertion. `szdo:previousOwner` and `szdo:subsequentOwner` are subproperties of `crm:P23` and `crm:P22`, so an event that uses them is a transfer of title, while a change of custody without them stays a plain `szdo:ProvenanceEvent`.

### 5.7 Physical description

| Property | Domain | Range | Glossary concept |
|----------|--------|-------|------------------|
| `szdo:writingMaterial` | record resource or instantiation | rdfs:Literal | `szdg:WritingMaterial` |
| `szdo:writingInstrument` | record resource or instantiation | rdfs:Literal | `szdg:WritingInstrument` |
| `szdo:extent` | record resource or instantiation | Extent | |
| `szdo:format` | record resource or instantiation | xsd:string | `szdg:PhysicalDescription` |
| `szdo:binding` | Book | rdfs:Literal | |
| `szdo:objectType` | record resource or instantiation | rdfs:Literal | |
| `szdo:identifyingInscription` | record resource or instantiation | rdfs:Literal | `szdg:IdentifyingInscription` |
| `szdo:incipit` | | xsd:string | `szdg:Incipit` |
| `szdo:enclosures` | record resource | Enclosure | `szdg:Enclosures` |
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
| Klawiter entry | `klawiter:wiki-{id}` | `klawiter:wiki-6769` |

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
szdo:contains          rdfs:domain rico:RecordSet ;  rdfs:range szdo:Collection ;
                       rdfs:subPropertyOf nachlass:contains , rico:includesOrIncluded .
szdo:isPartOf          rdfs:domain [ owl:unionOf ( rico:Record rico:RecordSet ) ] ;
                       rdfs:range rico:RecordSet ;
                       owl:inverseOf szdo:containsRecord ;
                       rdfs:subPropertyOf nachlass:isPartOf , rico:isOrWasIncludedIn .
szdo:hasDigitalObject  rdfs:domain rico:RecordResource ;  rdfs:range szdo:DigitalObject ;
                       rdfs:subPropertyOf nachlass:hasDigitalObject , rico:hasOrHadDigitalInstantiation .
```

The properties are subproperties and not equivalents of their RiC-O counterparts, because the wider RiC-O domains and ranges would otherwise be read back into the estate hierarchy under OWL reasoning.

### 7.2 Records and works

`szdo:relationToWork` links a physical record (SZDMSK and other catalogues) to the abstract work it witnesses (SZDWRK). Its inverse is `szdo:hasManuscriptWitness`. GAMS already emits `szd:relationToWork` from the TEI keywords of type `work`.

```
szdo:WorkIndexEntry (SZDWRK.4 "Montaigne")
    ├── szdo:hasManuscriptWitness → szdo:Notebook (SZDMSK.6, SZ-AAP/W4.1)
    │   └── szdo:hasDigitalObject → szdo:DigitalObject (o:szd.271)
    │       └── szdo:hasFacsimile → szdo:Facsimile
    ├── szdo:hasManuscriptWitness → szdo:Manuscript (SZDMSK.7, SZ-AAP/W4.2)
    └── szdo:hasManuscriptWitness → szdo:Ensemble (SZDMSK.8, SZ-AAP/W4.3)
        └── nachlass:hasInstantiation → nachlass:Instantiation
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

### 7.5 Dates and date evidence

`szdo:when`, `szdo:notBefore` and `szdo:notAfter` take TEI `@when`, `@notBefore` and `@notAfter` as ISO 8601 or EDTF literals, partial dates allowed (range `rdfs:Literal`, because `xsd:gYear` is not an OWL 2 datatype).

How certain a date is and where it comes from is a statement about the date, so it belongs to the assertion layer, as a `grounds:Assertion` with `grounds:property szdo:when`, `grounds:certainty` (TEI `@cert`) and `grounds:evidence`, which may point to a concept of `szdg:DatumEvidenz` (`szdg:AusDokument`, `szdg:AusKontext`, `szdg:AusExternerQuelle`, `szdg:Unbekannt`). `grounds:refersTo` keeps writing date and postmark apart. The object-level `szdo:certainty` and `szdo:dateEvidence` are deprecated, and the assertion shapes reject them on data.

### 7.6 Holdings

`szdo:location` links a record resource or instantiation to its `szdo:Location` and is a subproperty of `nachlass:isHeldAt` and `rico:hasOrHadHolder`. `szdo:signature` holds the shelfmark.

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
| `historical-study` | `szdo:Manifestation` of `szdo:HistoricalWork` or `szdo:BiographicalWork` (operator decision 2026-11-29 in `klawiter-rescue`, while the matcher run of 2026-03-29 typed these entries as secondary literature) |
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

A Klawiter entry is a wiki page that describes one or more editions, not the edition itself. Its stable IRI is `https://chpollin.github.io/klawiter-rescue/id/wiki-N` (prefix `klawiter:` in `szd-ontology.ttl`), and a work links to it with `nachlass:hasBibliographicRecord` (⊂ `dcterms:isReferencedBy`). The earlier namespace `https://klawiter-rescue.github.io/vocab/` does not resolve.

`scripts/reconcile_klawiter.py` matches Klawiter entries to SZDWRK by title only (exact, normalised, fuzzy) and writes `scripts/reconciliation_results.json` and `scripts/reconciliation_report.md`. It does not use GND identifiers. Its normaliser strips parentheses and cuts titles at a colon or dash, which produces false matches. The links are therefore proposals, not facts. `scripts/build_klawiter_assertions.py` restates them in `ontology/klawiter-assertions.ttl` as one `grounds:Assertion` per link with status proposal, generated by the matcher run of 2026-03-29 (`333484e3`), with the score as sorting value and a review by an LLM agent of 2026-12-11 from `ontology/klawiter-link-review-2026-12-11.csv` (verdict on the link, grounds, suggested relation kind, scope limited to titles and descriptions). The matcher typed Klawiter's historical studies as secondary literature, so editions of Zweig's own biographies and of the Sternstunden have the relation kind `about`. The review supports these links and suggests `manifestation`. A work the matcher searched without a match is a `grounds:Gap` of kind `noResult`, a work added to the index later one of kind `notChecked`. Links and gaps stay proposals, because the matcher has not been validated and no link is confirmed by a person, so nothing reaches the object layer. The bare triples of the former `ontology/reconciliation.ttl` are retired.

Three conditions apply to a full semantic integration of the bibliography. They were taken over from project notes on 2026-12-23. How the present RDF of `o:szd.klawiter` maps entries and roles is described in [rdf-mapping](rdf-mapping.md#klawiter-bibliography).

- Expression level. SZDO follows LRM with work, expression, manifestation and item, while the Klawiter data link a work directly to a publication. Where the same translated text was reprinted in many editions, an expression between work and publication is needed to keep the translated text apart from the single edition.
- Level of the match. The printed volumes number single editions and contributions, while the wiki dump of 2021 mostly has pages that collect several editions. Equivalences between the sources and the reconciliation with SZDWRK therefore have to start from the single publication (`#entry=<id>&pub=<n>`) and not from the page.
- Roles. Secondary literature and works by others that Zweig edited, introduced or translated need an explicit role in place of a general `schema:author`, in line with the participation roles of SZDO.

### 8.1 Comparing candidate sets for publication history

To reproduce the [selection comparison](journal.md#2026-12-12-selection-by-bibliographic-relation), join every item in `matches` in [the stored results](../scripts/reconciliation_results.json) to [the review](../ontology/klawiter-link-review-2026-12-11.csv) by `work_id` and the numeric suffix of `klawiter_id` matched to `klawiter_page`. Require unique keys and identical key sets. Restrict the comparison to `1934 <= klawiter_year <= 1942` and compare the sets of keys selected independently by each criterion.

- The original matcher assigned `matcher_relation = manifestation`.
- The LLM agent recorded both `verdict = supports` and `suggested_relation = manifestation`.
- A retrospective rule excludes `klawiter_type` values `film`, `secondary-literature` and `symposium`.

The first selection includes the 1941 film [*Volpone*](https://chpollin.github.io/klawiter-rescue/#entry=3678) linked to `SZDWRK.175`. The other two include the 1938 French translation of [*Magellan*](https://chpollin.github.io/klawiter-rescue/#entry=3036) linked to `SZDWRK.3` in its place. The unit is a work and page pair. A page may list several editions and the year filter uses only the stored year. For a history of printed translations, check each publication against the entry before counting it. Repeat the comparison without the year filter to test whether agreement extends beyond this interval. Assessing accuracy requires independent scholarly judgement on each candidate.

### 8.2 Interview sketch for the Jornal do Brasil

The [manuscript catalogue](../data/Work/SZDMSK.xml) links `SZDMSK.327` to `SZDWRK.206` and qualifies publication in 1941 as probable. The [matcher](../scripts/reconcile_klawiter.py) compared the normalised work title with the title of `klawiter:wiki-6769`. For `fuzzy_title` it multiplied the `SequenceMatcher` ratio by 0.9 and rounded to three decimal places. The [stored result](../scripts/reconciliation_results.json) calls this ranking score `confidence`. Its value of `0.868` gives no probability that the newspaper printed the surviving text.

In [klawiter-assertions.ttl](../ontology/klawiter-assertions.ttl), `a:klawiter-SZDWRK.206-wiki-6769` proposes `nachlass:hasBibliographicRecord`. The agent supported the link after comparing descriptions. To determine which passages appeared in print, compare the manuscript with the newspaper itself.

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

`ontology/validate.py` runs SPARQL ASK queries of two kinds. The TBox checks read the merged ontologies. The ABox queries read the OWL 2 RL closure of `sample-instances.ttl`, which covers estate collections, inferred manuscript witnesses, the WEMI path with translations, genres, provenance events and features, scribal hands on carriers, holders and shelfmarks, Klawiter manifestations, corporate senders and publishers, active against thematic participation, bundles as record sets, extents and enclosures, places of origin, scholarly events and secondary literature. Of the design questions below, numbers 8, 10, 11, 12, 14 and 15 have no query of their own yet.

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
17. Can the evidence of a date be qualified? (`grounds:evidence` and `grounds:certainty` of an assertion about `szdo:when`)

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
| v2.2.0 | GitHub Pages | OWL 2 DL repair of 2.1.0 joined with the alignment to RiC-O 1.1, LRMer and CIDOC CRM 7.1.3 that was drafted in parallel. Repositories as agents, ensembles and bundles as record sets, records separated from their instantiations, METS and IIIF documents separated from the surrogates they describe, record types no longer disjoint, `szdo:TranslationWork`, `szdo:PlaceOfOrigin`, `szdo:certainty` and `szdo:dateEvidence` deprecated, SHACL without inference. `nachlass:` 0.4.0, assertion module `grounds:` 0.2.0 |

The parallel draft used the numbers 2.1.0, 2.1.1, 0.3.0 and 0.3.1 for states that were never published. The published 2.1.0 and 0.3.0 are the versions of 2026-12-24.

```turtle
owl:versionInfo "2.2.0" ;
owl:versionIRI <https://gams.uni-graz.at/o:szd.ontology/2.2.0> ;
owl:priorVersion <https://gams.uni-graz.at/o:szd.ontology/2.1.0> ;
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

| GAMS term | Relation to v2.2.0 |
|-----------|--------------------|
| `szd:Work` | `rdfs:subClassOf rico:RecordResource` (GAMS types every SZDMSK entry with it, Konvolute included) |
| `szd:Enclosur` | `owl:equivalentClass szdo:Enclosure` |
| `szd:PublicationStmt` | `rdfs:seeAlso szdo:Manifestation` (a publication statement describes a manifestation and is not one) |
| `szd:ProvenanceCharacteristic` | `rdfs:seeAlso szdo:ProvenanceFeatureInstance` |
| `szd:OriginalShelfmark` | `rdfs:seeAlso szdo:signature` (a shelfmark is not a record) |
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

The generic layer uses the same names except where the SZD name follows a GAMS peculiarity. There `nachlass:` uses plain English names, which are `Work` (SZD `WorkIndexEntry`), `Repository` (`Location`), `isManifestationOf` (`relationToWork`), `isHeldAt` (`location`), `hasEnclosure` (`enclosures`), `hasExtent` (`extent`), `shelfmark` (`signature`), `originalTitle` (`originaltitle`), `pageCount` (`page`), `pieceCount` (`piecesOfCorrespondence`), `date` (`when`), `dateOfBirth` (`birth`), `dateOfDeath` (`death`). Unchanged identifiers are `Autograph`, `IIIFManifest`, `Manifestation`, `Organisation`, `Person`, `format`, `incipit`, the external identifier properties and `gamsIdentifier`.

## 12. Known gaps

| Gap | Possible approach |
|-----|-------------------|
| Address structure is not modelled | `schema:PostalAddress` |
| Name variants and pseudonyms beyond `szdo:nameVariant` | `skos:altLabel` |
| Work relations of compilations are only schema-level (`szdo:hasPart`, `szdo:isPartOfWork`) | instance data from SZDWRK |
| Klawiter links are unconfirmed proposals of a title matcher | candidate review in the klawiter-rescue reconciliation, confirmation by a person in the assertion layer |
| Live GAMS RDF (`szd-TORDF.xsl`) remains a legacy v0.x search projection with 6 undeclared classes (`Essay`, `Correspondence`, `PhysicalDescription`, `Binding`, `pubDateStmt`, `creationStmt`), 16 undeclared predicates (including `publicationStmt`) and 25 deprecated Part 10 predicates required by live SPARQL queries; `szd-TORDF.xsl` for Klawiter (`041254c`) also emits literal `szd:language` for `sh` and `xsd:gYear` on `szd:dateOfPublication` | coordinated future GAMS relaunch migrating `szd-TORDF.xsl` and SPARQL queries together |
| `szdo:Book` is a subclass of both `szdo:Record` and `szdo:Item`, because GAMS types library books and catalogue records alike. `editor`, `illustrator`, `writerForeword`, `writerAfterword` and `dateOfPublication` have the domain `Manifestation`, which is disjoint with `Item`, so these properties must not be used on a library book | model library copies in the generic layer as `nachlass:Book` and link them to their manifestation with `szdo:hasItem` |
| `nachlass:` keeps redundant wrappers of RiC-O classes and editorial roles scoped to `Manifestation` | leaner `nachlass:` 0.5.0 with a vocabulary module `nachlass-vocab.ttl` ([RiC-O extension proposal](RICO-EXTENSION-PROPOSAL.md)) |
| The w3id.org redirects for `nachlass:` and `grounds:` are not registered, so neither namespace resolves yet | pull request to `perma-id/w3id.org` by the operator ([plan](plan.md#ontology)) |
| `scripts/generate_instances.py` is outdated (emits `xsd:date` and only 5 collections) and would overwrite the hand-curated `ontology/sample-instances.ttl` and break `validate.py` | retire or rewrite to emit multi-layer sample instances |
| `generate_graph.py` drops edges with an `owl:Thing` domain or a `skos:Concept` range | extend the generator when the graph is next revised |
| `data/Glossary/szd-Glossary.xml` uses non-standard `skos:Schema` (required while `szd-static.xsl` matches `//skos:Schema[1]/@rdf:about`), has a dangling `skos:hasTopConcept` `#Standorte` and crossed DE/EN definitions for `Enclosures` / `AdditionalMaterial` | operator decision on glossary wording ([plan](plan.md#data-questions)) and coordinated `szd-static.xsl` update |
| `klawiter-rescue` maintains four frozen local research SHACL pilots beside its three active production contracts (now registered in `klawiter-rescue/data/schema/README.md`) | operator lifecycle decision on retaining or archiving the frozen pilots |

## 13. Serialisation

- Turtle (`.ttl`) is the primary format.
- JSON-LD (`docs/ontology/szd-ontology.jsonld`) is generated for web use.
- The glossary stays in `szd-Glossary.xml`.

## 14. Validation

`python ontology/validate.py` runs eight stages.

| Stage | Method | Checks |
|-------|--------|--------|
| 1. Syntax | rdflib Turtle parser | valid Turtle for both ontology layers, SHACL shapes and sample instances |
| 2. Metrics and alignment | structural inspection | class and property counts, and every active `szdo:` class and shared property aligns to `nachlass:` |
| 3. SHACL | pySHACL (`inference="none"`) with `szd-shapes.ttl` | bilingual labels, comments, domains and ranges, instance constraints, naming convention, every instance shape runs on at least one node, and each mistyped object in `instance-negative-fixtures.ttl` is rejected. RDFS inference is off because it would type a wrong object as the expected class |
| 4. OWL 2 DL and OWL 2 RL | profile checks and `owlrl` closure | property punning, object and datatype crossings, OWL 2 datatype map, declaration of external terms, cycles, inverse symmetry, retired v1.2.0 IRIs, and a closure over `sample-instances.ttl` with embedded RiC-O, LRMer and CIDOC CRM axioms and a planted clash as self-test |
| 5. OntoClean | transitive graph check | rigidity and category boundaries |
| 6. Competency questions | SPARQL ASK | section 10 |
| 7. Assertion layer | pySHACL (`inference="none"`) with `grounds-shapes.ttl`, SPARQL CONSTRUCT | `klawiter-assertions.ttl` and `szd-anchor-assertions.ttl` conform, each `fx:invalid-*` case of `assertion-fixtures.ttl` raises the violation its `fx:expects` names and no other resource raises one, `materialise-confirmed.rq` yields exactly the triples `fx:projects` lists, and no unconfirmed proposal, doubt, rejection or gap appears as an object-layer triple |
| 8. Glossary diagnostics | rdflib | non-blocking warnings for `data/Glossary/szd-Glossary.xml` and the scope statement |

`python ontology/check_alignment_owlrl.py` runs the closure over the full RiC-O 1.1, LRMer and CIDOC CRM 7.1.3 vocabularies together with the three modules, the sample instances and probe instances. `--fetch` downloads the vocabularies into a cache outside version control and verifies them against pinned checksums. OWL 2 RL is incomplete for OWL 2 DL, so a clean closure is evidence of consistency and not a proof, and classes without instances are not tested by it.

Deprecated legacy terms are excluded from the label, domain and hierarchy checks, but not from the naming convention. A missing shelfmark on a record is a SHACL warning, not a violation, because books in private ownership carry inventory numbers but no shelfmark.

## 15. Documentation site

`ontology/generate_docs.py` builds the three reference pages at https://chpollin.github.io/SZD/ontology/ with rdflib (`index.html` for `szdo:`, `nachlass-ontology.html` for `nachlass:` and `grounds.html` for `grounds:`), including a German and English toggle, anchors per class and property (`#Manuscript`, `#scribalHand`), Turtle, JSON-LD and `materialise-confirmed.rq` downloads, alongside the interactive graph `visualize.html` (fed by `generate_graph.py`). The workflow `.github/workflows/deploy-ontology-docs.yml` validates and regenerates the documentation pages and graph data when the ontology changes. The canonical namespace stays `https://gams.uni-graz.at/o:szd.ontology#`, and the site is linked through `rdfs:isDefinedBy`.

## References

- [Nachlass Ontology, RiC-O extension proposal](RICO-EXTENSION-PROPOSAL.md)
- Records in Contexts (RiC-O) 1.1, https://www.ica.org/standards/RiC/ontology
- IFLA LRM, https://www.ifla.org/publications/ifla-library-reference-model
- CIDOC-CRM, https://www.cidoc-crm.org/
- SKOS, https://www.w3.org/TR/skos-reference/
- TEI P5, https://tei-c.org/guidelines/
- GAMS ontology, https://gams.uni-graz.at/o:gams-ontology
- Regeln zur Erschließung von Nachlässen und Autographen (RNA), http://kalliope-verbund.info

---
title: Stefan Zweig Digital Estate Ontology (SZDO)
project:
  name: Stefan Zweig Digital
  repository: https://github.com/chpollin/SZD.git
method:
  name: Promptotyping
  url: https://dhcraft.org/promptotyping
status: complete
created: 2026-03-29
updated: 2026-12-12
---

# Stefan Zweig Digital Estate Ontology (SZDO)

The SZDO is the formal OWL ontology for the digital estate (Nachlass) of Stefan Zweig. It models archival, bibliographic and biographical entities and their relations. Its archival backbone follows Records in Contexts (RiC-O 1.1), the work layer follows the IFLA Library Reference Model (LRM), and events and provenance follow the CIDOC Conceptual Reference Model (CRM 7.1.3). The generic estate core (`nachlass:` 0.3.1, titled *Nachlass Ontology: A RiC-O Extension for Literary and Personal Archives*) is specified as a community RiC-O 1.1 extension blueprint in [RICO-EXTENSION-PROPOSAL.md](RICO-EXTENSION-PROPOSAL.md). The Turtle sources are in [../ontology/](../ontology/), and the generated reference is at https://chpollin.github.io/SZD/ontology/.

## 1. Two-layer architecture

Since v1.2.0 the SZDO builds on the generic Nachlass Ontology (`nachlass:`) that other literary and personal archive projects can reuse.

| Layer | Namespace and prefix | File | Purpose |
|-------|----------------------|------|---------|
| Generic | `https://w3id.org/nachlass#` (`nachlass:`) | `nachlass-ontology.ttl` | Reusable RiC-O 1.1 extension core for literary and personal archives (*Nachlass Ontology: A RiC-O Extension for Literary and Personal Archives*) |
| SZD | `https://gams.uni-graz.at/o:szd.ontology#` (`szdo:`) | `szd-ontology.ttl` | GAMS PIDs, Klawiter integration, work types, legacy GAMS terms |
| Assertions | `https://w3id.org/nachlass/assertion#` (`nla:`) | `nachlass-assertion.ttl` | Statements about estate resources with producer, evidence, status and kind of not-knowing |

The SZDO imports `nachlass:` via `owl:imports` and specialises its core classes.

The two object layers describe what the estate holds. The assertion module `nla:` (0.1.0, on W3C PROV-O) holds what is said about it whenever the saying needs grounds of its own, such as a dating, an identification, a catalogue contradiction or a link to an external bibliography. An `nla:Assertion` names the resource it is about (`nla:about`), the object-layer property it proposes (`nla:property`) with its value, the run that produced it, its evidence and its status. Status and the three kinds of not-knowing (`notChecked`, `noResult`, `absenceStated`) currently reuse the concept IRIs of the Findbuch core model (`https://chpollin.github.io/findbuch#`), while [RICO-EXTENSION-PROPOSAL.md](RICO-EXTENSION-PROPOSAL.md) proposes Variant 1b to elevate the module to the domain-neutral namespace `https://w3id.org/grounds#` (`grounds:`) pending operator decision. Only a person confirms, rejects or releases, and never against another person's opposite verdict. A rule program confirms by rule only when a person has validated it (`nla:validatedBy`), meaning it was run over the real data and checked against known cases. An LLM agent may propose and review, and its review leaves the status unchanged. A review's verdict concerns the proposed value, while a correction of its qualification, such as the relation kind, goes into `nla:suggestedRelationKind`. `nachlass-assertion-shapes.ttl` enforces these rules in SHACL, covering both `klawiter-assertions.ttl` and the four empirical SZD anchor cases in `szd-anchor-assertions.ttl`. `materialise-confirmed.rq` projects confirmed and validly rule-confirmed assertions into the object layer as plain triples, except confirmed date ranges, which have no single value. A confirmed assertion leaves the object layer only when a confirmed later assertion supersedes it, and Stage 7d checks the Extended World Assumption (EWA) non-assertion guarantee so no unconfirmed statement leaks into Layer A. No OWL reasoning is needed.

```
nachlass:Estate            <--- szdo:Estate
nachlass:Collection        <--- szdo:Collection
nachlass:Record            <--- szdo:Record (+ SZD record types)
nachlass:DigitalObject     <--- szdo:DigitalObject
nachlass:Work              <--- szdo:WorkIndexEntry (+ work types, Klawiter)
nachlass:Agent             <--- szdo:Agent (+ SZDPER, SZDORG)
nachlass:BiographicalEvent <--- szdo:BiographicalEvent (+ SZDBIO)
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

- Identifiers are English and ASCII. Classes are UpperCamelCase, properties lowerCamelCase. The SHACL shapes 11 and 12 in `szd-shapes.ttl` enforce this for every `szdo:` term.
- The production vocabulary of GAMS (v0.x) lives in the same namespace and is produced by `szd-TORDF.xsl` in the presentation-layer repository (`ZIMLAB/szd`), which binds the namespace to the prefix `szd:`. Where a GAMS term has the same meaning as an SZDO concept, the GAMS term is the canonical SZDO identifier. Live GAMS data therefore conforms to v2.0.0 without a mapping layer. This is why agent-role properties are bare role nouns (`author`, `sender`, `previousOwner`) and why some canonical names keep GAMS wording (`signature` for the shelfmark, `when` for the date, `page` for the page count, `writerForeword`).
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
| `dc:` / `dcterms:` | `http://purl.org/dc/terms/` | Dublin Core metadata |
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
├── szdo:Ensemble                    ⊂ rico:RecordSet (Konvolut, RiC record set type File)
├── szdo:BundleOfCorrespondence      ⊂ rico:RecordSet
│
├── szdo:Record                      ⊂ rico:Record
│   ├── szdo:Manuscript
│   ├── szdo:Typescript
│   ├── szdo:CarbonCopyTypescript
│   ├── szdo:Notebook
│   ├── szdo:GalleyProof
│   ├── szdo:Autograph
│   ├── szdo:Book                    ⊂ szdo:Item as well
│   └── szdo:PersonalDocument
│
└── szdo:DigitalObject               ⊂ rico:Instantiation, nachlass:DigitalObject ⊂ nachlass:Instantiation
    └── szdo:Facsimile
```

A record is the content, an instantiation one of its carriers (carbon copy, typescript, facsimile, digital surrogate, `nachlass:InstantiationKindScheme`). Draft and fair copy are textual states of the record (`rico:RecordState`) and not carriers; the planned vocabulary module of the RiC-O extension separates them ([RICO-EXTENSION-PROPOSAL](RICO-EXTENSION-PROPOSAL.md)). Physical description, shelfmark, extent and provenance properties take a record resource or an instantiation as subject, so a bundle or ensemble is not inferred to be a record. The legacy GAMS class `szd:Work`, with which GAMS types every SZDMSK entry including Konvolute, implies only `rico:RecordResource` for the same reason. `nachlass:recordSetBasis` states whether a record set is a transmitted order, an archival arrangement or a thematic view (`nachlass:RecordSetBasisScheme`). `szdo:METSObject` and `szdo:IIIFManifest` describe digital surrogates (`schema:DigitalDocument`) and are not instantiations. `szdo:Extent` is a subclass of `rico:Extent`, `szdo:Enclosure` of `rico:RecordPart`.

### 5.2 Work layer

```
szdo:WorkIndexEntry                  ⊂ lrm:E2 (Work), nachlass:Work
│  # abstract work, one entry of the work index SZDWRK
├── szdo:Expression                  ⊂ lrm:E3 (original text, translation, adaptation)
├── szdo:Manifestation               ⊂ lrm:E4 (published edition)
└── szdo:Item                        ⊂ lrm:E5 (physical copy)
```

The LRMer classes are addressed by their element numbers (`http://iflastandards.info/ns/lrm/lrmer/E2`), because LRMer declares no `lrm:Work`. Verified subproperty alignments cover `hasExpression` (`lrm:R2`), `hasItem` (`lrm:R4`), `hasPart` (`lrm:R18`), `hasPublisher` (`lrm:R7`), `isSubjectOf` (`lrm:R12i`), `isAdaptationOf` (`lrm:R22` on `lrm:E2`), `isTranslationOf` (`lrm:R24`) and `isReprintOf` (`lrm:R27i`, whose polarity in LRMer is opposite to `R24`).

The work types by content are `FictionalWork`, `EssayisticWork`, `BiographicalWork`, `HistoricalWork`, `DramaticWork`, `PoeticWork`, `CollectedWork` (with `szdo:hasPart`) and `ForewordAfterword`. They are subclasses of `szdo:WorkIndexEntry` and not disjoint, because a collected volume of essays is both. `szdo:TranslationWork` is deprecated: a translation is an expression of the translated work (`szdo:Expression`). `szdo:SecondaryLiterature` (⊂ `schema:CreativeWork`) covers research about Zweig that is not part of the estate.

The abstract work is named `WorkIndexEntry` because GAMS types the SZDWRK entries with that class. The GAMS class `szd:Work` denotes the physical items of the works collection and therefore stays a legacy term under `szdo:Record` (section 11.3).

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
| `szdo:author` | WorkIndexEntry | Person | Author |
| `szdo:editor` | Manifestation | Person | Editor |
| `szdo:translator` | Expression | Person | Translator |
| `szdo:composer` | Expression | Person | Composer of a setting |
| `szdo:illustrator` | Manifestation | Person | Illustrator |
| `szdo:writerForeword` | Manifestation | Person | Author of a foreword |
| `szdo:writerAfterword` | Manifestation | Person | Author of an afterword |
| `szdo:sender` | BundleOfCorrespondence | Agent | Sender |
| `szdo:receiver` | BundleOfCorrespondence | Agent | Receiver |
| `szdo:scribalHand` | Instantiation | Person | Person whose hand is identified on the physical carrier |
| `szdo:partyInvolved` | RecordResource, Instantiation, LRM work, expression or manifestation | Agent | Superproperty of all active roles |
| `szdo:affectedPerson` | RecordResource | Person | Person the object is about, not an active participant |

The ten active roles are subproperties of `szdo:partyInvolved`, whose domain covers record resources, instantiations and the LRM entities, so that a role on a work does not make the work a record. RiC-O declares no `hasOrHadContributor`, so the roles align individually, linking `sender` with `rico:hasSender`, `receiver` with `rico:hasAddressee`, `author` with `lrm:R5`, and `translator` and `composer` with `lrm:R6`. Since v2.1.1 (`nachlass:` 0.3.1), `scribalHand` is scoped strictly to `rico:Instantiation`. It stays a subproperty of `rico:hasCreator`, which RiC-O 1.1 defines for a contributor to the production of an instantiation, so a secretary or copyist is no longer inferred as the intellectual creator of a record. In LRMer, `lrm:R7` models manifestation production (`hasPublisher`), whereas `editor`, `illustrator`, `writerForeword` and `writerAfterword` represent expression-level intellectual contributions (`lrm:R6` / `lrm:R25`, detailed in [RICO-EXTENSION-PROPOSAL.md](RICO-EXTENSION-PROPOSAL.md)). `szdo:affectedPerson` is a subproperty of `rico:hasOrHadSubject` and stands outside `szdo:partyInvolved`.

### 5.4 Biographical and event layer

```
szdo:BiographicalEvent               ⊂ crm:E5_Event (SZDBIO)
├── szdo:Birth                       ⊂ crm:E67_Birth
├── szdo:Death                       ⊂ crm:E69_Death
├── szdo:Journey
├── szdo:PublicationEvent
├── szdo:Encounter
├── szdo:InstitutionalEvent
├── szdo:ExileEvent
└── szdo:ScholarlyEvent              # symposia, conferences, exhibitions
```

### 5.5 Place layer

```
szdo:Place                           ⊂ rico:Place, crm:E53_Place
├── szdo:GeographicalPlace           # GeoNames-linked
└── szdo:PlaceOfOrigin               # deprecated
```

`szdo:Location` keeps the GAMS class name for the repositories of SZDSTA. Its English label is "Repository", and the generic layer calls the class `nachlass:Repository`. Since v2.1.0 it is an agent and no longer a place, because RiC-O requires the holder of a record to be an agent. SZDSTA includes private owners, so the class is `szdo:Agent` rather than `szdo:Organisation`. The city of a repository belongs to `rico:agentHasOrHadLocation`.

### 5.6 Provenance layer

```
szdo:ProvenanceEvent                 ⊂ crm:E8_Acquisition
    szdo:previousOwner → Agent
    szdo:subsequentOwner → Agent
szdo:ProvenanceFeatureInstance       ⊂ crm:E25_Human-Made_Feature
    szdo:hasFeatureType → szdg:ProvenanceFeature (SKOS)
```

Since v2.1.1 (`nachlass:` 0.3.1), `ProvenanceFeatureInstance` is aligned under `crm:E25_Human-Made_Feature` (linked from the carrier via `crm:P56_bears_feature` and typed via `crm:P2_has_type`) instead of `crm:E13_Attribute_Assignment`. Physical marks such as stamps, bookplates and marginalia therefore stay on Layer A as physical features, while scholarly attributions of who applied or owned a mark belong on Layer B.

### 5.7 Physical description

| Property | Domain | Range | Glossary concept |
|----------|--------|-------|------------------|
| `szdo:writingMaterial` | `rico:RecordResource` or `rico:Instantiation` | langString | `szdg:WritingMaterial` |
| `szdo:writingInstrument` | `rico:RecordResource` or `rico:Instantiation` | langString | `szdg:WritingInstrument` |
| `szdo:extent` | `rico:RecordResource` or `rico:Instantiation` | Extent | |
| `szdo:format` | `rico:RecordResource` or `rico:Instantiation` | string | `szdg:PhysicalDescription` |
| `szdo:binding` | Book | langString | |
| `szdo:identifyingInscription` | `rico:RecordResource` or `rico:Instantiation` | langString | `szdg:IdentifyingInscription` |
| `szdo:incipit` | | string | `szdg:Incipit` |
| `szdo:enclosures` | `rico:RecordResource` | Enclosure | `szdg:Enclosures` |
| `szdo:language` | | string (ISO 639-3) | |

`szdo:Extent` carries `szdo:leafCount`, `szdo:page` and `szdo:piecesOfCorrespondence`.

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
| Klawiter entry | `klawiter:wiki-{id}` | `klawiter:wiki-6769` |

The patterns use the prefix `gams:` for `https://gams.uni-graz.at/` as shorthand. Turtle files write patterns with a fragment as full IRIs (`<https://gams.uni-graz.at/o:szd.werke#SZDMSK.6>`), because Turtle reads `#` in a prefixed name as the start of a comment.

### 6.2 External identifiers

| System | Property | URI pattern |
|--------|----------|-------------|
| GND | `szdo:gndIdentifier` | `http://d-nb.info/gnd/{id}` |
| Wikidata | `szdo:wikidataIdentifier` | `http://www.wikidata.org/entity/{id}` |
| VIAF | `szdo:viafIdentifier` | `http://viaf.org/viaf/{id}` |
| GeoNames | `szdo:geonamesIdentifier` | `http://www.geonames.org/{id}` |
| Shelfmark | `szdo:signature` | literal, for example `SZ-AAP/W4.1` |
| GAMS PID | `szdo:gamsIdentifier` | `o:szd.{number}` |

## 7. Core relations

### 7.1 Estate hierarchy

```turtle
szdo:contains          rdfs:domain rico:RecordSet ;  rdfs:range szdo:Collection ;
                       rdfs:subPropertyOf rico:includesOrIncluded .
szdo:isPartOf          rdfs:domain [ owl:unionOf ( rico:Record rico:RecordSet ) ] ;
                       rdfs:range rico:RecordSet ;
                       owl:inverseOf szdo:containsRecord ;
                       rdfs:subPropertyOf rico:isOrWasIncludedIn .
szdo:hasDigitalObject  rdfs:domain rico:RecordResource ;  rdfs:range szdo:DigitalObject ;
                       rdfs:subPropertyOf rico:hasOrHadDigitalInstantiation .
```

Until v2.0.0 these were equivalences, which made every estate, collection and bundle a record under the RiC-O axioms. Subproperties keep the alignment without that inference.

### 7.2 Records and works

`szdo:relationToWork` links a physical record (SZDMSK and other catalogues) to the abstract work it witnesses (SZDWRK). Its inverse is `szdo:hasManuscriptWitness`. GAMS already emits `szd:relationToWork` from the TEI keywords of type `work`.

```
szdo:WorkIndexEntry (SZDWRK.4 "Montaigne")
    ├── szdo:hasManuscriptWitness → szdo:Notebook (SZDMSK.6, SZ-AAP/W4.1)
    │   └── szdo:hasDigitalObject → szdo:METSObject (o:szd.271)
    │       └── szdo:hasFacsimile → szdo:Facsimile
    ├── szdo:hasManuscriptWitness → szdo:Manuscript (SZDMSK.7, SZ-AAP/W4.2)
    └── szdo:hasManuscriptWitness → szdo:Ensemble (SZDMSK.8, SZ-AAP/W4.3)
        └── rico:hasOrHadInstantiation → rico:Instantiation (flap binder / typescript carrier)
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

How certain a date is and where it comes from is a statement about the date, so it lives in the assertion layer: an `nla:Assertion` with `nla:property szdo:when`, `nla:certainty` (TEI `@cert`) and `nla:evidence`, which may point to a concept of `szdg:DatumEvidenz` (`szdg:AusDokument`, `szdg:AusKontext`, `szdg:AusExternerQuelle`, `szdg:Unbekannt`). `nla:refersTo` keeps writing date and postmark apart. The object-level `szdo:certainty` and `szdo:dateEvidence` are deprecated, and the assertion shapes reject them on data.

### 7.6 Holdings

`szdo:location` links a record resource or instantiation to its `szdo:Location` and is a subproperty of `rico:hasOrHadHolder`. `szdo:signature` holds the shelfmark.

## 8. Klawiter integration

The tables describe candidate mappings for the entities that a bibliographic record describes. A single record can describe several publications. Check the source text before assigning fields to a particular edition.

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
| `secondary-literature`, `historical-study` | `szdo:SecondaryLiterature` |
| `symposium` | `szdo:ScholarlyEvent` |

| Klawiter source field | SZDO | Schema.org |
|-------------------|------|------------|
| `klawiter:title` | `szdo:title` | `schema:name` |
| `klawiter:year` | `szdo:dateOfPublication` | `schema:datePublished` |
| `klawiter:publisher` | `szdo:hasPublisher` | `schema:publisher` |
| `klawiter:location` | `szdo:hasPublicationPlace` | `schema:locationCreated` |
| `klawiter:pageCount` | `szdo:page` | `schema:numberOfPages` |
| `klawiter:translator` | `szdo:translator` | `schema:translator` |
| `klawiter:timePeriod` | `szdo:timePeriod` | |
| `klawiter:seeAlso` | `szdo:seeAlso` | `schema:isRelatedTo` |
| `klawiter:reprints` | `szdo:isReprintOf` | |
| `klawiter:translations` | `szdo:isTranslationOf` | `schema:workTranslation` |
| `klawiter:contentItems` | `szdo:hasPart` | `schema:hasPart` |
| `klawiter:categories` | `szdo:category` | |

A Klawiter entry is a wiki page that describes one or more editions, not the edition itself. Its stable IRI is `https://chpollin.github.io/klawiter-rescue/id/wiki-N` (prefix `klawiter:` in `szd-ontology.ttl`), and a work links to it with `nachlass:hasBibliographicRecord` (⊂ `dcterms:isReferencedBy`). The earlier namespace `https://klawiter-rescue.github.io/vocab/` does not resolve.

`scripts/reconcile_klawiter.py` matches Klawiter entries to SZDWRK by title only (exact, normalised, fuzzy) and writes `scripts/reconciliation_results.json` and `scripts/reconciliation_report.md`; it does not use GND identifiers. Its normaliser strips parentheses and cuts titles at a colon or dash, which produces false matches. The links are therefore proposals, not facts. `scripts/build_klawiter_assertions.py` restates them in `ontology/klawiter-assertions.ttl`: one `nla:Assertion` per link with status proposal, generated by the matcher run of 2026-03-29 (`333484e3`), with the score as sorting value and a review by an LLM agent of 2026-12-11 from `ontology/klawiter-link-review-2026-12-11.csv` (verdict on the link, grounds, suggested relation kind, scope limited to titles and descriptions). The matcher typed Klawiter's historical studies as secondary literature, so editions of Zweig's own biographies and of the Sternstunden carry the relation kind `about`; the review supports these links and suggests `manifestation`. A work the matcher searched without a match is an `nla:Gap` of kind `noResult`, a work added to the index later one of kind `notChecked`. Links and gaps stay proposals, because the matcher has not been validated and no link is confirmed by a person, so nothing reaches the object layer. The bare triples of the former `ontology/reconciliation.ttl` are retired.

### Comparing candidate sets for publication history

To reproduce the [selection comparison](journal.md#2026-12-12-selection-by-bibliographic-relation), join every item in `matches` in [the stored results](../scripts/reconciliation_results.json) to [the review](../ontology/klawiter-link-review-2026-12-11.csv) by `work_id` and the numeric suffix of `klawiter_id` matched to `klawiter_page`. Require unique keys and identical key sets. Restrict the comparison to `1934 <= klawiter_year <= 1942` and compare the sets of keys selected independently by each criterion.

- The original matcher assigned `matcher_relation = manifestation`.
- The LLM agent recorded both `verdict = supports` and `suggested_relation = manifestation`.
- A retrospective rule excludes `klawiter_type` values `film`, `secondary-literature` and `symposium`.

The first selection includes the 1941 film [*Volpone*](https://chpollin.github.io/klawiter-rescue/#entry=3678) linked to `SZDWRK.175`. The other two include the 1938 French translation of [*Magellan*](https://chpollin.github.io/klawiter-rescue/#entry=3036) linked to `SZDWRK.3` in its place. The unit is a work and page pair. A page may list several editions and the year filter uses only the stored year. For a history of printed translations, check each publication against the entry before counting it. Repeat the comparison without the year filter to test whether agreement extends beyond this interval. Assessing accuracy requires independent scholarly judgement on each candidate.

### Interview sketch for the Jornal do Brasil

The [manuscript catalogue](../data/Work/SZDMSK.xml) links `SZDMSK.327` to `SZDWRK.206` and qualifies publication in 1941 as probable. The [matcher](../scripts/reconcile_klawiter.py) compared the normalised work title with the title of `klawiter:wiki-6769`. For `fuzzy_title` it multiplied the `SequenceMatcher` ratio by 0.9 and rounded to three decimal places. The [stored result](../scripts/reconciliation_results.json) calls this ranking score `confidence`. Its value of `0.868` gives no probability that the newspaper printed the surviving text.

In [klawiter-assertions.ttl](../ontology/klawiter-assertions.ttl), `a:klawiter-SZDWRK.206-wiki-6769` proposes `nachlass:hasBibliographicRecord`. The agent supported the link after comparing descriptions. To determine which passages appeared in print, compare the manuscript with the newspaper itself.

## 9. Data sources

| TEI file | PID | SZDO class | GAMS class (v0.x) |
|----------|-----|------------|-------------------|
| `Work/SZDMSK.xml` | `o:szd.werke` | `szdo:Manuscript`, `szdo:Typescript`, `szdo:Notebook`, `szdo:Ensemble`, `szdo:GalleyProof` | `szd:Work` |
| `Correspondence/SZDKOR.xml` | `o:szd.korrespondenzen` | `szdo:BundleOfCorrespondence` | `szd:BundleOfCorrespondence` |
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
| theme files | `o:szd.thema.*` | `szdo:ThematicCollection` | `szd:Collection` |
| METS files | `o:szd.{N}` | `szdo:METSObject` | |

The organisation index SZDORG is its own GAMS object. The template `Organisationen` in `szd-TORDF.xsl` selects it by PID and types its entries as `szd:Organisation`, because the repository list SZDSTA is also a `listOrg`. Collection details are in [COLLECTIONS.md](COLLECTIONS.md). GAMS classes without an SZDO counterpart (`szd:Essay`, `szd:Correspondence`, `szd:PhysicalDescription`, `szd:Binding`) are not yet modelled.

## 10. Competency questions

The validation runs one SPARQL ASK query per question against the schema.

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
17. Are date evidence and certainty moved from the object to the assertion layer? (`szdo:dateEvidence` and `szdo:certainty` deprecated)

Further checks cover the complete WEMI stack, the RiC-O alignment and the import and alignment of `nachlass:` (CQ-WEMI, CQ-RiC, CQ-G1 to CQ-G3 in `validate.py`).

## 11. Versions and GAMS alignment

### 11.1 Versions

| Version | Location | Change |
|---------|----------|--------|
| v0.x | GAMS (stefanzweig.digital) | Implicit in `szd-TORDF.xsl`, English camelCase terms, in production |
| v1.0.0 | GitHub Pages | Formal OWL ontology with German identifiers, RiC-O, LRM and CRM alignments, GAMS compatibility layer |
| v1.1.0 | GitHub Pages | Date evidence (SKOS), agent role hierarchy, RiC-O alignments, SHACL shape for date evidence, Klawiter corrections |
| v1.2.0 | GitHub Pages | Two layers, generic `nachlass:` ontology extracted and imported, generalisation competency questions |
| v2.0.0 | GitHub Pages | English identifiers only, GAMS terms canonical where the meaning is the same, compatibility layer reduced to legacy GAMS terms, `nachlass:` 0.2.0 with English identifiers |
| v2.1.0 | GitHub Pages | Consistent with RiC-O 1.1, LRMer and CIDOC CRM 7.1.3: subproperties instead of equivalences, repositories as agents, record sets and instantiations, LRMer element IRIs, literal date ranges, object-level certainty deprecated in favour of the assertion module `nla:` 0.1.0, `nachlass:hasBibliographicRecord`, Klawiter IRIs of klawiter-rescue. `nachlass:` 0.3.0 |
| v2.1.1 | GitHub Pages | Generic layer titled *Nachlass Ontology: A RiC-O Extension for Literary and Personal Archives* (`nachlass:` 0.3.1), `ProvenanceFeatureInstance` moved from `crm:E13_Attribute_Assignment` to `crm:E25_Human-Made_Feature`, `scribalHand` scoped to `rico:Instantiation`, verified LRMer alignments (`R24`, `R27i`, `R7`, `R22`, `R12i`), SHACL Stage 3 switched to `inference="none"`, Stage 7d EWA non-assertion check, empirical SZD anchor assertions in `szd-anchor-assertions.ttl`, reproducible OWL RL closure check in `check_alignment_owlrl.py` |

```turtle
owl:versionInfo "2.1.1" ;
owl:versionIRI <https://gams.uni-graz.at/o:szd.ontology/2.1.1> ;
owl:priorVersion <https://gams.uni-graz.at/o:szd.ontology/2.1.0> ;
owl:incompatibleWith <https://gams.uni-graz.at/o:szd.ontology/1.2.0> ;
owl:backwardCompatibleWith <https://gams.uni-graz.at/o:szd.ontology/0.x> ,
                           <https://gams.uni-graz.at/o:szd.ontology/2.0.0> ,
                           <https://gams.uni-graz.at/o:szd.ontology/2.1.0> ;
owl:imports <https://w3id.org/nachlass> ;
```

### 11.2 Decisions of v2.0.0

- The German identifiers of v1.2.0 are dropped without `owl:deprecated` aliases. The operator decided on 2026-09-23 and 2026-09-24 that the formal ontology carries no German identifiers, and deprecated aliases would keep them in it. v1.x was published only as files and documentation of this repository, no live data, script or validation step uses its identifiers, and `migration-v2.csv` (section 11.4) translates old IRIs for anyone who holds them.
- The migration changes neither `szd-TORDF.xsl` in `ZIMLAB/szd` nor the live RDF of GAMS. Live data stays conformant because the canonical v2.0.0 names are the GAMS terms wherever the meaning is the same.
- The v1.x compatibility layer declared equivalences from the GAMS terms to the German terms. For every pair with the same meaning the GAMS term is now itself the canonical term, so live data needs no equivalence axiom.
- `szd:Work` (physical items of the works collection) was declared equivalent to the record class. v2.0.0 makes it a subclass of `szdo:Record`, because books, letters and autographs are records but not `szd:Work`.
- `szd:ProvenanceCharacteristic` aggregates all features of one book as literals, while `szdo:ProvenanceFeatureInstance` describes one feature. The former equivalence is replaced by `rdfs:seeAlso`, and the same holds for `szd:provenanceCharacteristic` and `szdo:hasProvenanceFeature`.
- `szd:secretarialHand` and `szd:pubPlace` are literal-valued, their SZDO successors `szdo:scribalHand` and `szdo:hasPublicationPlace` are object properties. An `owl:equivalentProperty` between a datatype and an object property is not valid OWL 2 DL, so both link with `rdfs:seeAlso`.
- `szd:relationToPerson` (any person keyword) is broader than `szdo:affectedPerson` (keywords of type `person_affected`). It keeps `rico:hasOrHadSubject` as superproperty instead of the former equivalence.
- Where GAMS has two terms for one concept, one becomes canonical and the other stays equivalent (`szdo:dateOfPublication` with `szd:pubDate`). For the general description neither `szd:content` (life calendar) nor `szd:desc` (content relations) covers the concept, so `szdo:description` is new and both stay equivalent.
- GAMS spellings that are not English words stay legacy terms (`szd:Enclosur` for `szdo:Enclosure`, `szd:objecttyp` for `szdo:objectType`).
- `szdo:Organisation` corresponds to the organisation index (`o:szd.organisation`) and `szdo:Location` to the repository list (`o:szd.standorte`), as GAMS produces them.

### 11.3 Legacy GAMS terms (PART 10 of `szd-ontology.ttl`)

These GAMS terms stay in live data and are `owl:deprecated` for new modelling.

| GAMS term | Relation to v2.0.0 |
|-----------|--------------------|
| `szd:Work` | `rdfs:subClassOf szdo:Record` |
| `szd:Enclosur` | `owl:equivalentClass szdo:Enclosure` |
| `szd:PublicationStmt` | `rdfs:seeAlso szdo:Manifestation` (a publication statement describes a manifestation and is not one) |
| `szd:ProvenanceCharacteristic` | `rdfs:seeAlso szdo:ProvenanceFeatureInstance` |
| `szd:OriginalShelfmark` | `rdfs:seeAlso szdo:signature` (a shelfmark is not a record) |
| `szd:objecttyp` | `owl:equivalentProperty szdo:objectType` |
| `szd:content`, `szd:desc` | `owl:equivalentProperty szdo:description` |
| `szd:pubDate` | `owl:equivalentProperty szdo:dateOfPublication` |
| `szd:gnd`, `szd:wikidata` | `owl:equivalentProperty szdo:gndIdentifier`, `szdo:wikidataIdentifier` |
| `szd:relationToPerson` | `rdfs:subPropertyOf rico:hasOrHadSubject`, `rdfs:seeAlso szdo:affectedPerson` |
| `szd:secretarialHand` | `rdfs:seeAlso szdo:scribalHand` |
| `szd:pubPlace` | `rdfs:seeAlso szdo:hasPublicationPlace` |
| `szd:publisher` | `rdfs:seeAlso szdo:hasPublisher` |
| `szd:provenanceCharacteristic` | `rdfs:seeAlso szdo:hasProvenanceFeature` |
| `szd:facsimile` | `rdfs:seeAlso szdo:hasDigitalObject` |
| `szd:hasContentRelation` | `rdfs:seeAlso szdo:seeAlso` |
| `szd:acquired`, `szd:provenance`, `szd:stamp` | `rdfs:seeAlso` to the provenance properties |
| `szd:relationTo`, `szd:glossar`, `szd:name`, `szd:settlement`, `szd:text`, `szd:head`, `szd:additionalMaterial`, `szd:edition`, `szd:series`, `szd:piecesOfEnclosures` | no direct counterpart, documented in the comment |

`szd:glossar` and the hybrid spelling `szd:objecttyp` are the only German-derived identifiers left in the ontology. Both are live GAMS terms, declared here only as deprecated legacy terms, and can only disappear together with a change of `szd-TORDF.xsl`. The concepts of the date evidence scheme (`szdg:DatumEvidenz` and its members) also keep German identifiers, because they belong to the SKOS glossary of GAMS (section 5.8), not to the ontology.

### 11.4 Mapping of the v1.2.0 identifiers

[../ontology/migration-v2.csv](../ontology/migration-v2.csv) maps every retired identifier of `szdo:` v1.2.0 and `nachlass:` 0.1.0 to its successor, with full IRIs, the kind of term and the source of the new name. The source is the GAMS term where one with the same meaning exists, the RiC-O or LRM term where the ontology aligns with that standard, and otherwise the English label. `validate.py` reads the file and fails if a retired identifier reappears in the ontology or in the generated RDF.

One retired name needs care. v1.2.0 `szdo:Werk` (the abstract work) becomes `szdo:WorkIndexEntry`, while `szdo:Work` is the deprecated GAMS class for the physical items of the works collection.

The generic layer uses the same names except where the SZD name follows a GAMS peculiarity. There `nachlass:` 0.2.0 uses plain English names, which are `Work` (SZD `WorkIndexEntry`), `Repository` (`Location`), `isManifestationOf` (`relationToWork`), `isHeldAt` (`location`), `hasEnclosure` (`enclosures`), `hasExtent` (`extent`), `shelfmark` (`signature`), `originalTitle` (`originaltitle`), `pageCount` (`page`), `pieceCount` (`piecesOfCorrespondence`), `date` (`when`), `dateOfBirth` (`birth`), `dateOfDeath` (`death`). Unchanged identifiers are `Autograph`, `IIIFManifest`, `Manifestation`, `Organisation`, `Person`, `format`, `incipit`, the external identifier properties and `gamsIdentifier`.

## 12. Known gaps

| Gap | Possible approach |
|-----|-------------------|
| Address structure is not modelled | `schema:PostalAddress` |
| Name variants and pseudonyms beyond `szdo:nameVariant` | `skos:altLabel` |
| Work relations of compilations are only schema-level (`szdo:hasPart`, `szdo:isPartOfWork`) | instance data from SZDWRK |
| Klawiter links are unconfirmed proposals of a title matcher | candidate review in the klawiter-rescue reconciliation, confirmation by a person in the assertion layer |
| `szdo:Book` retains `szdo:Record` alongside `szdo:Item` as a documented GAMS compatibility bridge (`nachlass:Book` and `nachlass:isAdaptationOf` are already corrected in `nachlass:` 0.3.1) | keep `szdo:Record` only for GAMS compatibility; model library copies in the generic layer as `rico:Instantiation` and `lrm:E5` ([RICO-EXTENSION-PROPOSAL.md](RICO-EXTENSION-PROPOSAL.md)) |
| GAMS classes `szd:Essay`, `szd:Correspondence`, `szd:PhysicalDescription`, `szd:Binding` have no SZDO counterpart | model them or map them to RiC-O SKOS types |
| `szd:gnd` and `szd:wikidata` are emitted with `rdf:resource`, while `szdo:gndIdentifier` and `szdo:wikidataIdentifier` are datatype properties | align datatype or emission |
| `nachlass:` 0.3.1 retains redundant RiC-O wrapper classes, `Manifestation`-scoped editorial roles, and the `nla:` assertion namespace coupled to `findbuch:` | operator decision on Variant 1b (`https://w3id.org/grounds#`) and clean RiC-O-first `nachlass:` 0.4.0 with `nachlass-vocab.ttl` ([RICO-EXTENSION-PROPOSAL.md](RICO-EXTENSION-PROPOSAL.md)) |

## 13. Serialisation

- Turtle (`.ttl`) is the primary format.
- JSON-LD (`docs/ontology/szd-ontology.jsonld`) is generated for web use.
- The glossary stays in `szd-Glossary.xml`.

## 14. Validation

`python ontology/validate.py` runs seven stages.

| Stage | Method | Checks |
|-------|--------|--------|
| 1. Syntax | rdflib Turtle parser | valid Turtle for both layers |
| 2. Metrics | class and property counts | structural overview |
| 3. SHACL | pySHACL (`inference="none"`) with `szd-shapes.ttl` on the ontology together with `sample-instances.ttl` | bilingual labels, comments, property domains, instance constraints without RDFS range masking, ASCII naming convention, date evidence targets |
| 4. OWL checks | rdflib | orphans, multiple domains, circular subclassing, inverse consistency, disjointness, no retired v1.2.0 identifier in the ontology, `sample-instances.ttl`, `klawiter-assertions.ttl` or `szd-anchor-assertions.ttl` |
| 5. OntoClean | rigidity analysis | taxonomic correctness |
| 6. Competency questions | SPARQL ASK | section 10 |
| 7. Assertion layer | pySHACL (`inference="none"`) with `nachlass-assertion-shapes.ttl`, SPARQL CONSTRUCT | `klawiter-assertions.ttl`, `szd-anchor-assertions.ttl` and `sample-instances.ttl` conform; each `fx:invalid-*` case of `assertion-fixtures.ttl` has one fault and raises the violation its `fx:expects` names, and no other resource raises one; `materialise-confirmed.rq` yields exactly the triples `fx:projects` lists; Stage 7d enforces the Extended World Assumption (EWA) non-assertion guarantee so no unconfirmed proposal, doubt, rejection or gap appears as a Layer-A triple |

Deprecated legacy terms are excluded from the label, domain and hierarchy checks, while staying subject to the naming convention. A missing shelfmark on a record is a SHACL warning, because books in private ownership carry inventory numbers without a shelfmark. Running `validate.py` alone checks local files without fetching external standards, while `check_alignment_owlrl.py` runs a reproducible OWL RL closure over the full RiC-O 1.1, LRMer and CIDOC CRM 7.1.3 vocabularies together with `nachlass:`, `szdo:`, the sample instances and probe triples. Because OWL RL is incomplete for OWL DL, a clean closure provides empirical consistency evidence rather than a complete DL proof.

## 15. Documentation site

`ontology/generate_docs.py` builds the three reference pages at https://chpollin.github.io/SZD/ontology/ with rdflib (`index.html` for `szdo:`, `nachlass-ontology.html` for `nachlass:` and `nachlass-assertion.html` for `nla:`), including a German and English toggle, anchors per class and property (`#Manuscript`, `#scribalHand`), Turtle, JSON-LD and `materialise-confirmed.rq` downloads, alongside the interactive graph `visualize.html` (fed by `generate_graph.py`). The workflow `.github/workflows/deploy-ontology-docs.yml` validates and regenerates the documentation pages and graph data when the ontology changes. The canonical namespace stays `https://gams.uni-graz.at/o:szd.ontology#`, and the site is linked through `rdfs:isDefinedBy`.

## References

- Nachlass Ontology RiC-O 1.1 extension blueprint, [RICO-EXTENSION-PROPOSAL.md](RICO-EXTENSION-PROPOSAL.md)
- Records in Contexts (RiC-O) 1.1, https://www.ica.org/standards/RiC/ontology
- IFLA LRM, https://www.ifla.org/publications/ifla-library-reference-model
- CIDOC-CRM, https://www.cidoc-crm.org/
- SKOS, https://www.w3.org/TR/skos-reference/
- TEI P5, https://tei-c.org/guidelines/
- GAMS ontology, https://gams.uni-graz.at/o:gams-ontology
- Regeln zur Erschließung von Nachlässen und Autographen (RNA), http://kalliope-verbund.info

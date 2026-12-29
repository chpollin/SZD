---
title: "Nachlass Ontology: A RiC-O Extension for Literary and Personal Archives"
project:
  name: Stefan Zweig Digital
  repository: https://github.com/chpollin/SZD
method:
  name: Promptotyping
  url: https://dhcraft.org/Promptotyping/
status: draft
language: en
created: 2026-12-11
updated: 2026-12-29
---

# Nachlass Ontology: A RiC-O Extension for Literary and Personal Archives

This draft describes the ontology as it stood until 2026-12-29, with a generic part `nachlass:` and an assertion module `grounds:` under addresses of their own. Version 3.0.0 joined both with `szdo:` under `https://gams.uni-graz.at/o:szd.ontology#`, and [migration-v3.csv](../ontology/migration-v3.csv) gives the present term for every earlier one. Whether the proposal is continued is an open question in the [plan](plan.md#ontology). Its statements about RiC-O, the application guidelines, LRMer and CIDOC CRM were compared with the published files on 2026-12-29 and corrected (LLM agents, [journal](journal.md)). The triple counts of the audit and the use of the prefix `nla:` were not confirmed.

The Nachlass Ontology specifies a modular domain extension of the International Council on Archives (ICA) Records in Contexts Ontology (RiC-O 1.1) for literary, scholarly and personal archives. Designed as a Work Package 3 and Research Question 2 (WP3 / RQ2) research output and community extension proposal for the International Council on Archives Expert Group on Archival Description (ICA EGAD), it follows the advice of the Records in Contexts Application Guidelines (RiC-AG, version 0.1, October 2025) on extending RiC (section 6g), on vocabularies (6f) and on other standards for cultural heritage objects (4.8). Empirical validation rests on Stefan Zweig Digital (SZD), a dispersed exile estate held across Literaturarchiv Salzburg, the Reed Library at State University of New York at Fredonia and the National Library of Israel in Jerusalem, joined with the Randolph J. Klawiter bibliography. Its modular separation is structured for cross-domain validation against performing-arts archives in M3GIM.

## 1. Architecture and RiC-O 1.1 baseline

An empirical audit conducted on 2026-12-11 checked the current estate schema (`nachlass:` 0.3.0) directly against RiC-O 1.1 (`Version 1.1 - 2025-05-22`, 16,500 triples), the IFLA Library Reference Model Element Set (LRMer, 1,316 triples), the CIDOC Conceptual Reference Model (CRM 7.1.3, 4,556 triples), the Born-Digital Archives Ontology (BoDi 1.0.1, 338 triples), M3GIM 0.2 and `findbuch-template` 0.9.1.

Checking RiC-O 1.1 directly establishes which modelling needs the core archival standard already covers and prevents redundant extension terms:

- Temporal expressions use a single `rico:Date` class qualified by `rico:hasDateType`, `rico:expressedDate`, `rico:normalizedDateValue` and `rico:dateQualifier`. RiC-O 1.1 defines no separate `SingleDate` or `DateRange` classes.
- Epistemic certainty has no `rico:certainty` property in RiC-O 1.1. The core ontology qualifies dates and relations with literals (`rico:dateQualifier`, `rico:relationCertainty`, `rico:relationSource`) and links a relation to a record resource as evidence (`rico:isEvidencedBy`). It models no review verdicts and no kinds of not-knowing.
- Carrier-level physical description lives on `rico:Instantiation` through `rico:physicalCharacteristicsNote`, while `rico:hasExtent` is open to record resources as well, keeping intellectual content (`rico:Record`) separate from physical or digital carriers.
- Controlled type vocabularies built into RiC-O 1.1 already supply Simple Knowledge Organization System (SKOS) concepts under `rico:RecordSetType` (`Fonds`, `Series`, `File`, `Collection`) and `rico:DocumentaryFormType` (`AuthorityRecord`, `FindingAid`, `IIIFManifest`).

The target architecture separates the archival object layer (Layer A) from an orthogonal provenance and assertion layer (Layer B) and splits project-specific terms and controlled SKOS profiles into dedicated modules:

```
+-----------------------------------------------------------------------+
|  PROJECT SPECIALISATIONS                                              |
|  szdo: (SZD / GAMS PIDs, Klawiter, legacy compat)   m3gim: (arts)     |
+-----------------------------------+-----------------------------------+
                                    | imports / specialises
+-----------------------------------v-----------------------------------+
|  LAYER A: ARCHIVAL & BIBLIOGRAPHIC OBJECT MODEL                       |
|                                                                       |
|  +-----------------------+    +-------------------------------------+ |
|  | RiC-O 1.1 (Core)      |<---| nachlass: Extension Core            | |
|  | RecordSet, Record,    |    | - LRM work-to-archive bridge        | |
|  | Instantiation, Agent, |    | - recordSetBasis                    | |
|  | Place, Date, Activity |    | - incipit & carrier properties      | |
|  +-----------------------+    +------------------+------------------+ |
|              ^                                   | populates          |
|              | co-import                         v                    |
|  +-----------+-----------+    +-------------------------------------+ |
|  | External Standards    |    | nachlass-vocab.ttl (SKOS Profiles)  | |
|  | - LRMer (E2-E5, R2-27)|    | RecordState, ProductionTechnique,   | |
|  | - CIDOC CRM 7.1.3     |    | CarrierType, DocumentaryFormType,   | |
|  | - BoDi 1.0.1 (digital)|    | RoleType, EventType                 | |
|  +-----------------------+    +-------------------------------------+ |
+-----------------------------------+-----------------------------------+
                                    ^
                                    | deterministic projection
                                    | (materialise-confirmed.rq)
+-----------------------------------v-----------------------------------+
|  LAYER B: ORTHOGONAL ASSERTION LAYER (grounds:)                       |
|  W3C PROV-O + SHACL (inference="none") + EWA non-assertion check      |
|  - Assertion, Gap (notChecked, noResult, absenceStated)               |
|  - Run, Review, Release; Person vs validated RuleProgram vs LLMAgent  |
+-----------------------------------------------------------------------+
```

## 2. Disposition of nachlass 0.3.0

`nachlass:` 0.3.0 declared 43 classes, 45 object properties, 33 datatype properties and 2 SKOS concept schemes. Auditing every term against RiC-O 1.1, LRMer, Friend of a Friend (FOAF) and CIDOC CRM 7.1.3 partitions the 0.3.0 vocabulary into three groups:

| Disposition category | Classes | Object properties | Datatype properties | Action in the RiC-O-first extension |
|---|---|---|---|---|
| Direct standard wrappers | 30 | 27 | 26 | Replace with native RiC-O 1.1, LRMer, FOAF or CIDOC CRM terms in the clean extension core |
| Terms with conceptual defects | 11 | 10 | 6 | Correct domain, range, polarity or ontological alignment before standardisation |
| Genuine RiC-O 1.1 extension primitives | 2 | 8 | 1 | Retain as the compact normative core across the five extension pillars (plus the 2 concept schemes) |

The eleven conceptual defect clusters identified in `nachlass:` 0.3.0 and their resolutions are summarised below.

| Term group in `nachlass:` 0.3.0 | Conceptual defect | Target resolution |
|---|---|---|
| `Book` | Conflates `rico:Record` (intellectual content) with `lrm:E5` (physical library copy) | Multi-type library exemplars as `rico:Instantiation` and `lrm:E5`, keeping `rico:Record` for intellectual content |
| Seven physical and editorial `Record` subclasses (`Manuscript`, `Typescript`, `CarbonCopyTypescript`, `Notebook`, `GalleyProof`, `Autograph`, `PersonalDocument`) | Conflates production technique, carrier type, editorial state and documentary form into rigid OWL subclasses | Decompose into orthogonal SKOS concepts in `nachlass-vocab.ttl` populating RiC-O `ProductionTechniqueType`, `CarrierType`, `RecordState` and `DocumentaryFormType` |
| `SecondaryLiterature` and `PlaceOfOrigin` | Models relational roles as standalone OWL classes | Replace with typed bibliographic relations (`lrm:R12i`) and event or agent place relations (`rico:hasOrHadLocation`) |
| `PublicationEvent` | Subclassed under `BiographicalEvent`, collapsing bibliographic publication history into personal life events | Model publication events as bibliographic production activities separate from personal biographical events |
| `ProvenanceFeatureInstance` | Typed under `crm:E13_Attribute_Assignment` (an assertion act) instead of a physical feature | Realign under `crm:E25_Human-Made_Feature`, linked via `crm:P56_bears_feature` and `crm:P2_has_type`, and keep attribution acts on Layer B |
| `scribalHand` | Accepted `rico:RecordResource` in its domain and sat under `rico:hasCreator`, inferring a copyist or secretary to be the intellectual creator | Scope exclusively to `rico:Instantiation`. The superproperty `rico:hasCreator` stays, because RiC-O 1.1 defines it on an instantiation as a contribution to its production |
| `sender` and `receiver` | Over-restricted in domain to `BundleOfCorrespondence`, blocking direct attachment to individual letters | Widen domain to `rico:RecordResource` (matching `rico:hasSender` and `rico:hasAddressee`) |
| `hasManifestation` | Links `lrm:E2` (Work) directly to `lrm:E4` (Manifestation), skipping `lrm:E3` (Expression) | Preserve full WEMI chaining (`lrm:R2`, `lrm:R3`, `lrm:R4`) in the generic core and treat direct work-to-manifestation shortcuts as project-level convenience properties |
| `isAdaptationOf` | Scoped to `lrm:E3` (Expression), whereas LRMer `lrm:R22` relates two works (`lrm:E2`) | Scope `isAdaptationOf` to `lrm:E2` as a subproperty of `lrm:R22` |
| `editor`, `illustrator`, `writerForeword`, `writerAfterword` | Scoped to `Manifestation` with intended alignment to `lrm:R7`, whereas `lrm:R7` covers the creation of a manifestation including its publication | Align `hasPublisher` with `lrm:R7` and model editorial, illustrative and prefatory intellectual contributions on `lrm:E3` via `lrm:R6` |
| Physical description properties (`writingMaterial`, `writingInstrument`, `format`, `binding`, `identifyingInscription`, `hasExtent`) | Attached to `RecordResource` instead of `Instantiation`, blurring intellectual record and carrier | Scope physical carrier properties solely to `rico:Instantiation` in the clean extension |

Defects that could be corrected while preserving backwards compatibility with GAMS production data (`ProvenanceFeatureInstance`, `scribalHand`, `isAdaptationOf`, verified LRMer alignments and SHACL inference) are corrected in `szdo:` 2.2.0 and `nachlass:` 0.4.0. `nachlass:Book` no longer falls under `nachlass:Record`, while `szdo:Book` keeps `szdo:Record` as a documented bridge to the GAMS data. Retiring redundant RiC-O wrappers and extracting `nachlass-vocab.ttl` belong to `nachlass:` 0.5.0.

## 3. Five RiC-O 1.1 extension pillars

Once redundant RiC-O wrappers and conceptual defects are removed, five genuine requirements of literary and personal archives remain outside RiC-O 1.1.

### 3.1 LRM work-to-archive bridge

RiC-O 1.1 models archival records and their instantiations (`rico:Record`, `rico:Instantiation`), while literary estates require an explicit link between archival witnesses and the abstract works, textual expressions and published editions catalogued in bibliographies and library systems (IFLA LRM). Pillar 1 introduces three bridge properties and the exemplar multi-typing pattern:

- `nachlass:witnessesWork` (inverse `nachlass:hasArchivalWitness`) connects a `rico:RecordResource` or `rico:Instantiation` to an abstract `lrm:E2` work that it drafts, transmits or witnesses.
- `nachlass:witnessesExpression` (inverse `nachlass:hasExpressionWitness`) connects a `rico:RecordResource` or `rico:Instantiation` to a specific `lrm:E3` textual version, translation or revision.
- `nachlass:hasBibliographicRecord` (subproperty of `dcterms:isReferencedBy`) links an `lrm:E2`, `lrm:E3` or `lrm:E4` resource to an external bibliographic entry (such as a Klawiter bibliography page) without asserting that the wiki or catalogue entry is itself the published edition.
- Personal library copies carry dual typing as `rico:Instantiation` and `lrm:E5` (Item). As an instantiation, the volume belongs to the archival holding (`rico:isOrWasIncludedIn`, `rico:hasOrHadHolder`) and bears physical provenance marks. As an `lrm:E5` item, it exemplifies a published `lrm:E4` manifestation.

All WEMI relations in `nachlass:` align to canonical LRMer element IRIs (`http://iflastandards.info/ns/lrm/lrmer/`) via `rdfs:subPropertyOf` rather than `owl:equivalentProperty`, avoiding unintended domain or range merges. Polarity is verified directly against the LRMer Turtle file:

| Extension property | Domain | Range | Verified LRMer alignment | Direction and modelling note |
|---|---|---|---|---|
| `hasExpression` | `lrm:E2` | `lrm:E3` | `lrm:R2` (`is realised through`) | Standard work-to-expression link |
| `hasItem` | `lrm:E4` | `lrm:E5` | `lrm:R4` (`is exemplified by`) | Manifestation to physical copy |
| `hasPart` | `lrm:E2` | `lrm:E2` | `lrm:R18` (`has part`) | Collected works and constituent works |
| `author` | `lrm:E2` | `rico:Agent` | `lrm:R5` (`was created by`) | Work-level creator |
| `translator`, `composer` | `lrm:E3` | `rico:Agent` | `lrm:R6` (`was created by`) | Expression-level creator |
| `editor`, `illustrator`, `writerForeword`, `writerAfterword` | `lrm:E3` | `rico:Agent` | `lrm:R6` | Intellectual contribution to an expression, distinct from the creation of a manifestation (`lrm:R7`). `lrm:R25` relates two expressions and takes no agent |
| `hasPublisher` | `lrm:E4` | `rico:Agent` | `lrm:R7` (`was created by` [manifestation]) | Responsibility for creating and publishing a manifestation. Manufacture, for example by a printer, is `lrm:R8` |
| `isSubjectOf` | `lrm:E2` | `lrm:E2` | `lrm:R12i` (`is subject of`) | Connects a work or entity to secondary literature written about it |
| `isAdaptationOf` | `lrm:E2` | `lrm:E2` | `lrm:R22` (`is transformation of`) | Work-to-work transformation (for example dramatisation or film adaptation) |
| `isTranslationOf` | `lrm:E3` | `lrm:E3` | `lrm:R24` (`is derivation of`) | Derived expression points to source expression |
| `isReprintOf` | `lrm:E4` | `lrm:E4` | `lrm:R27i` (`is reproduction of`) | Opposite polarity to `R24` in LRMer, where `R27` runs from original to reproduction and `R27i` runs from reprint to original |

### 3.2 Archival arrangement semantics (recordSetBasis)

RiC-O 1.1 permits a single `rico:Record` to belong simultaneously to multiple `rico:RecordSet` instances via `rico:isOrWasIncludedIn`, yet RiC-O provides no controlled distinction for why a given record set exists. In literary estates, curators routinely combine inherited folders, post-acquisition archive series and virtual thematic dossiers over the same items.

Pillar 2 introduces `nachlass:RecordSetBasis` (`rdfs:subClassOf rico:RecordSetType`), `nachlass:recordSetBasis` (`rdfs:subPropertyOf rico:hasRecordSetType`) and `nachlass:RecordSetBasisScheme` with three top concepts:

- `nachlass:transmittedOrder` designates a record set that preserves the grouping in which records were created, accumulated or handed down by the estate creator or heirs (provenance order).
- `nachlass:archivalArrangement` designates a record set formed by a holding institution during cataloguing, conservation or shelfmark assignment.
- `nachlass:thematicView` designates a virtual or pertinence-based grouping assembled for research, exhibition or digital presentation across one or more physical holdings.

Attaching `nachlass:recordSetBasis` to every multi-member `rico:RecordSet` allows queries to filter strictly for provenance groupings without losing virtual thematic views or institutional series.

### 3.3 Literary and editorial SKOS profiles

Rather than expanding the OWL class hierarchy with rigid subclasses of `rico:Record`, Pillar 3 places domain-specific literary, editorial and material typologies in a separate SKOS vocabulary module (`nachlass-vocab.ttl`). Each concept scheme populates an existing RiC-O 1.1 type class:

| RiC-O 1.1 type class | Property on `Record` or `Instantiation` | Example SKOS concepts in `nachlass-vocab.ttl` |
|---|---|---|
| `rico:RecordState` | `rico:hasRecordState` | draft, fair copy, corrected typescript, galley proof, final print witness |
| `rico:ProductionTechniqueType` | `rico:hasProductionTechniqueType` | handwritten, typewritten, carbon copy, hectograph, letterpress |
| `rico:CarrierType` | `rico:hasCarrierType` | notebook, loose leaf, flap binder, postcard, telegram, bound volume |
| `rico:DocumentaryFormType` | `rico:hasDocumentaryFormType` | literary manuscript, letter, enclosure, contract, diary, autograph album |
| `rico:RoleType` | `rico:creationWithRole` (on `rico:CreationRelation`, which may not fit a dedicatee) | scribe, secretary, editor, illustrator, annotator, dedicatee |
| `rico:EventType` | `rico:hasEventType` | exile move, acquisition, bequest, custody transfer, publication |

Complementing the SKOS profiles, `nachlass:incipit` captures the opening text of an untitled or fragmentary literary witness, while structured carrier-description properties (`writingMaterial`, `writingInstrument`, `binding`, `format`, `identifyingInscription`, `scribalHand`) attach exclusively to `rico:Instantiation`.

### 3.4 CIDOC CRM library and physical provenance

Literary estates frequently include a reconstructed personal library whose volumes travelled through gifts, forced sales, exile deposits, auctions and institutional acquisitions. RiC-O 1.1 records current and past holders (`rico:hasOrHadHolder`) without separating legal title transfer from physical custody transfer or modelling typed physical marks on a book.

Pillar 4 adopts two established CIDOC CRM 7.1.3 patterns directly on `rico:Instantiation` (multi-typed with `lrm:E5` for books):

- Ownership and custody history uses `crm:E8_Acquisition` (`crm:P23_transferred_title_from`, `crm:P22_transferred_title_to`) for legal title changes and `crm:E10_Transfer_of_Custody` (`crm:P28_custody_surrendered_by`, `crm:P29_custody_received_by`) for physical custody movements without transfer of ownership, such as wartime safe-keeping or institutional loans.
- Physical provenance features (stamps, bookplates, marginalia, presentation inscriptions, markers, notes, overpastings, removed pages) are instances of `crm:E25_Human-Made_Feature`, attached to the carrier via `crm:P56_bears_feature` and typed via `crm:P2_has_type` to a SKOS provenance feature scheme (such as `szdg:ProvenanceFeature`). Where the sign itself is described, it is a `crm:E37_Mark`, a visual item that the feature shows with `crm:P65_shows_visual_item`.

Separating the physical mark (`crm:E25_Human-Made_Feature`) on Layer A from the scholarly attribution of who made or owned the mark on Layer B resolves the `E13_Attribute_Assignment` conflation of `nachlass:` 0.3.0.

### 3.5 Orthogonal provenance and assertion layer (Layer B)

Archival description routinely records provisional datings, disputed hands, contradictory catalogue titles, automated reconciliation proposals and attested absences. RiC-O 1.1 provides literals and a link to evidence (`rico:dateQualifier`, `rico:relationCertainty`, `rico:isEvidencedBy`) that cannot track competing readings, review histories or producer authority.

Pillar 5 places all qualified statements on an orthogonal Layer B built on the World Wide Web Consortium Provenance Ontology (W3C PROV-O) and validated with Shapes Constraint Language (SHACL) under `inference="none"` (preventing RDFS range axioms from masking `sh:class` violations):

- An `Assertion` (`rdfs:subClassOf prov:Entity`) identifies the Layer-A target (`about`), the proposed Layer-A property (`property`), its proposed resource or literal value (`object` or `value`), an optional qualifier (`refersTo`, distinguishing writing date from postmark), the producing `Run`, supporting `evidence` and its lifecycle `status`.
- Three-valued not-knowing lives on `Gap` (`rdfs:subClassOf Assertion`), carrying no value and one `gapKind` chosen from `notChecked` (the source or linkage has not yet been inspected), `noResult` (a documented search yielded no match) or `absenceStated` (the source explicitly records that an item or enclosure is missing).
- Authority separation distinguishes `prov:Person` (permitted to confirm, reject or release assertions and to validate rule programs via `validatedBy`), `RuleProgram` (`prov:SoftwareAgent`, deterministic code identified by repository, path and commit, permitted to confirm by rule only when a person has validated it) and `LLMAgent` (`prov:SoftwareAgent`, a Large Language Model or agent driven by one, identified by model name and version, permitted to propose and review with a verdict and `suggestedRelationKind` while leaving assertion status unchanged).
- Deterministic projection via `materialise-confirmed.rq` (SPARQL CONSTRUCT) copies only human-confirmed assertions and assertions confirmed by a human-validated rule program into Layer A as plain triples, excluding confirmed date ranges (which have no single scalar value) and superseded assertions.
- In the sense of expressing without asserting (EWA) (Daquino et al., 2022), unconfirmed proposals, doubts, rejections and gaps never appear as asserted Layer-A triples. The conjectures proposed in that paper are another way to the same end and are not used here. Validation Stage 7d checks this invariant automatically on every run.

## 4. Namespace of the assertion module

The assertion module has the namespace `https://w3id.org/grounds#` with the prefix `grounds:` (operator decision of 2026-12-27). Its unpublished draft of 2026-12-11 stood under `https://w3id.org/nachlass/assertion#` with the prefix `nla:`. Three reasons led to the change.

1. An assertion attaches to any resource that has an IRI. A path below `nachlass` would tell a performing-arts archive, a bibliography or a prosopography that the module presupposes an estate.
2. The prefix `nla:` is in use for the National Library of Australia.
3. The draft reused the status and gap concepts of `https://chpollin.github.io/findbuch#` (`findbuch-template` 0.9.1) and thereby tied a proposed community standard to a personal GitHub Pages address and a template repository before its version 1.0.

The module therefore defines `grounds:StatusScheme` (`proposal`, `confirmedByRule`, `confirmed`, `doubted`, `rejected`) and `grounds:GapKindScheme` (`notChecked`, `noResult`, `absenceStated`) itself. `Release` is a `prov:Activity` and `supersedes` an object property, so neither is a status. Each concept is mapped to its Findbuch counterpart, with `skos:exactMatch` where the definitions agree and with `skos:closeMatch` for `confirmedByRule`, `doubted` and `absenceStated`, whose Findbuch definitions differ. `findbuch-template` stays unchanged and can adopt `grounds:` or keep the mapping with its version 1.0.

The property for the reasons of a reviewer is `grounds:rationale`, because `grounds:grounds` would repeat the prefix.

## 5. Positioning against existing RiC-O 1.1 extensions

Two contemporary RiC-O 1.1 domain extensions provide direct architectural benchmarks for the Nachlass Ontology.

| Dimension | BoDi 1.0.1 (`http://w3id.org/bodi#`) | M3GIM 0.2 (`https://dhcraft.org/m3gim/ontology#`) | Nachlass Ontology (`nachlass:` + `grounds:`) |
|---|---|---|---|
| Target archival domain | Born-digital archives and digital forensics (Giagnolini, 2025) | Performing-arts and concert archives | Literary, scholarly and personal estates (analog and hybrid) |
| Schema footprint | 11 classes, zero redundant RiC-O wrappers | RiC-O 1.1-native core, zero wrapper classes, separate SKOS vocabularies | Compact core over 5 pillars (after retiring 0.3.0 wrappers) + `nachlass-vocab.ttl` |
| External standard integration | PREMIS 3 for bitstreams, fixity and software environments | RiC-O 1.1 + SKOS domain profiles | LRMer (WEMI work bridge), CIDOC CRM 7.1.3 (library provenance), W3C PROV-O |
| Uncertainty and AI provenance | Lightweight extraction properties (`bodi:confidenceScore`, `bodi:hasHumanValidation`, `bodi:generatedBy`, `bodi:revisedBy`) | Properties for the scope and evidence of a dating and for the source of added values, no assertion model | Full Layer-B assertion model with `Run`, `Review`, `Release`, validated `RuleProgram` vs `LLMAgent`, three-valued `Gap`, EWA projection |
| Co-existence with Nachlass | Directly complementary, co-import over RiC-O 1.1 covers hybrid estates | Second validation corpus testing transferability of `recordSetBasis`, LRM bridge and `grounds:` | Supplies the literary/editorial, bibliographic and assertion layers |

Following BoDi 1.0.1 and M3GIM 0.2 directly confirms the architectural rule of avoiding wrapper classes that merely rename `rico:Record`, `rico:Agent` or `rico:Place`. In hybrid literary estates containing both paper notebooks and born-digital correspondence or word-processor files, BoDi 1.0.1 handles forensic acquisition and PREMIS preservation while the Nachlass Ontology handles literary genesis, LRM bibliographic links, physical library provenance and Layer-B assertion governance.

## 6. Empirical validation on Stefan Zweig Digital

The five extension pillars are tested against four empirical cases extracted directly from the live SZD TEI XML corpus and encoded as executable SHACL-validated assertions: Cases A to C (11 assertions, 2 gaps) in `ontology/szd-anchor-assertions.ttl` and Case D (Klawiter `SZDWRK.111` and `SZDWRK.140`) in `ontology/klawiter-assertions.ttl`.

### 6.1 Publishing-rights dispute of 26 October 1937 (Case A)

In October 1937, Stefan Zweig exchanged correspondence regarding publishing rights for *Fahrten, Landschaften und Städte* (`SZDWRK.196`), linked bibliographically to the 1919 E. P. Tal edition recorded in Klawiter (`SZDKLA.152.1`, `klawiter:wiki-152`). The live TEI exhibits four interlocking archival conditions:

- The main letter `SZ-SAM/B10.12` (`o:szd.1134`, `SZDKOR.meingast-anna.B.120`) is duplicated in a second *Konvolut* as `SZDKOR.zweig-lotte.8` without a GAMS Persistent Identifier (PID) and with an erroneous display title `[Date Unknown]` that contradicts its own `correspDesc`.
- `SZ-AAP/B1.111` (`o:szd.701`), Stefan Zweig's 26 October 1937 letter to Herbert Reichner carrying a copy of the 21 June 1919 letter from E. P. Tal as an enclosure, carries `<placeName ana="deduced">London</placeName>` and is mislabelled in direction as `toZweig`.
- `SZ-AAP/B1.115` (`o:szd.1754`), Herbert Reichner's 28 October 1937 reply letter to Stefan Zweig, carries a carbon copy addressed to E. P. Tal as an enclosure.
- The records span separate physical holdings (`SZ-SAM` and `SZ-AAP`) while forming a single thematic and textual dispute dossier.

This case exercises Pillar 1 (`witnessesWork` to `SZDWRK.196`, `hasBibliographicRecord` to `klawiter:wiki-152`), Pillar 2 (`recordSetBasis` distinguishing `archivalArrangement` of the physical holdings from a `thematicView` reuniting the letter and its enclosures), Pillar 3 (`rico:RecordPart` enclosures and carbon-copy `ProductionTechniqueType`) and Pillar 5 (recording the deduced London place, the duplicate-record conflict and the `toZweig` mislabelling as Layer-B assertions rather than overwriting the source TEI).

### 6.2 Dating uncertainty and writing date versus postmark (Case B)

Three correspondence records expose distinct temporal edge cases that flat `rico:dateQualifier` literals cannot separate:

- `SZ-AAL/B1.124` (`o:szd.3049`) carries the verbatim date `"6. May"` with an editorially inferred year `[1941]` and an explicit archival note `"Vollmacht, fehlt"` attesting a missing power-of-attorney enclosure. The inferred year sits on Layer B as a dated assertion with contextual evidence, and the missing enclosure becomes a `Gap` with `gapKind` set to `absenceStated`.
- `SZDKOR.reitter-eugenie.65` (`o:szd.440`) encodes an impossible leap-year date `1934-02-29` in the TEI element while the display title silently normalises it to `1934-02-28`. Layer B preserves both the anomalous source reading and the proposed editorial correction without silently discarding evidence.
- `SZDKOR.fontana-oskar-maurus.252` (`o:szd.631`) bears a handwritten writing date `18. 6. 18` alongside a postal cancellation `16. JUN 18` dated two days earlier. Two separate Layer-B date assertions qualified via `refersTo` keep writing date and postmark distinct and avoid collapsing them into a single contradicting scalar value on Layer A.

### 6.3 Montaigne work, instantiations and library provenance (Case C)

Stefan Zweig's late monograph *Montaigne* (`SZDWRK.4`) connects archival textual genesis with his reconstructed working library in Brazil:

- `SZDMSK.6` (`o:szd.271`, `SZ-AAP/W4.1`) is a Brazilian notebook carrying hands of Stefan Zweig, Richard Friedenthal and an unidentified scribe.
- `SZDMSK.7` (`o:szd.272`, `SZ-AAP/W4.2`) is a handwritten manuscript witness.
- `SZDMSK.8` (`o:szd.273`, `SZ-AAP/W4.3`) is a *Konvolut* comprising a 113-leaf corrected typescript, a 3-leaf carbon copy and a flap binder bearing the uncertain hand attribution `Lotte Zweig (?)` alongside Richard Friedenthal.
- `SZDBIB.212`, Zweig's personal copy of *Essais de Montaigne : 1* held in Petrópolis (`SZDSTA.20`), bears six physical provenance features, namely a presentation inscription by Max Martersteig, a posthumous Petrópolis bookplate, pencil marginalia by Stefan Zweig, a bookmark marker, an extensive note and an unidentified stamp reading `"Apfel"`.

This case tests Pillar 1 (multiple `rico:Instantiation` witnesses linked to `SZDWRK.4`, paired with `SZDBIB.212` multi-typed as `rico:Instantiation` and `lrm:E5`), Pillar 3 (editorial states and production techniques in SKOS plus `scribalHand` scoped strictly to `rico:Instantiation` so Friedenthal and Lotte Zweig are never inferred as intellectual creators of *Montaigne*), Pillar 4 (the six marks modelled as `crm:E25_Human-Made_Feature` via `crm:P56_bears_feature`), and Pillar 5 (the uncertain `Lotte Zweig (?)` hand and the unidentified `"Apfel"` stamp recorded on Layer B without premature Layer-A projection).

### 6.4 Klawiter automated linking errors (Case D)

Title-only matching between SZDWRK and the Klawiter bibliography (`scripts/reconcile_klawiter.py`, run `333484e3`) produced 119 link proposals subsequently reviewed by an LLM agent on 2026-12-11 (`ontology/klawiter-link-review-2026-12-11.csv`):

- `SZDWRK.111` (*Abschied von Rilke*) was matched erroneously to `klawiter:wiki-2670` (*Abschied von Wien*, *Neue Freie Presse* 1921) with score `0.771`. The LLM review records verdict `rejects`, leaving the assertion status at `proposal` because an `LLMAgent` cannot reject an assertion on its own.
- `SZDWRK.140` (*Joseph Fouché*) was matched to `klawiter:wiki-911`, one of eight Zweig biographies mistyped by the matcher as `relation-about` (secondary literature). The LLM review records verdict `supports` on the link together with `suggestedRelationKind: relation-manifestation`.

Both cases stay exclusively on Layer B until human validation confirms or rejects them, demonstrating Pillar 1 (`hasBibliographicRecord`), Pillar 5 authority separation and the Stage 7d EWA non-assertion guarantee.

## 7. ICA EGAD alignment and engagement roadmap

The extension design maps to the Records in Contexts Application Guidelines (RiC-AG, version 0.1). The first column names the section that gives the advice, or none where the requirement is the project's own.

| RiC-AG section | Guideline requirement | Compliance in Nachlass Ontology |
|---|---|---|
| §6g | Check that an extension is necessary before developing it | 30 classes, 27 object properties and 26 datatype properties identified as replaceable wrappers; extension reduced to five verified pillars |
| §6g | Specialise RiC-O via `rdfs:subClassOf` and `rdfs:subPropertyOf` without altering core axioms | All alignments use subclass and subproperty axioms, verified under OWL RL closure with `check_alignment_owlrl.py` |
| §6f | Express domain typologies as SKOS concept schemes populating RiC-O type classes | `nachlass-vocab.ttl` populates `RecordState`, `ProductionTechniqueType`, `CarrierType`, `DocumentaryFormType`, `RoleType` and `EventType`; `RecordSetBasisScheme` populates `RecordSetType` |
| §4.8, §6g | Combine RiC with other models where their scope complements it | LRMer for bibliographic WEMI entities, CIDOC CRM 7.1.3 for physical provenance and custody transfers, W3C PROV-O for assertion provenance, BoDi 1.0.1 for born-digital co-import |
| none | Persistent, dereferenceable namespaces with clear governance | Not met. `https://w3id.org/nachlass#` for the estate extension and `https://w3id.org/grounds#` for the assertion layer are not registered and answer with 404 ([plan](plan.md#ontology)) |
| none | Multi-level and multi-membership record sets | `recordSetBasis` explicitly distinguishes provenance order, archival arrangement and thematic views across overlapping `rico:RecordSet`s |
| §8.6 | Provenance, attribution and uncertainty of archival descriptions | Orthogonal Layer B (`grounds:`) separates object facts from evidenced assertions, reviews and three-valued gaps |

The implementation and community standardisation path proceeds in four phases:

1. `szdo:` 2.2.0 and `nachlass:` 0.4.0 realign `ProvenanceFeatureInstance` under `crm:E25_Human-Made_Feature`, scope `scribalHand` to `rico:Instantiation`, complete the verified LRMer alignments (`R12i`, `R22`, `R24`, `R27i`, `R7`), run SHACL without inference, check that no unconfirmed statement reaches the object layer, and encode the four cases in `ontology/szd-anchor-assertions.ttl` and `ontology/klawiter-assertions.ttl`. `check_alignment_owlrl.py` makes the closure check reproducible. This phase is complete.
2. Extract `nachlass-vocab.ttl` for editorial SKOS profiles and retire redundant RiC-O wrapper classes in `nachlass:` 0.5.0 while preserving compatibility with the live GAMS data in `szdo:`.
3. Validate the five pillars and `grounds:` jointly on SZD and M3GIM 0.2, and verify OWL RL consistency when co-importing BoDi 1.0.1 alongside `nachlass:` over RiC-O 1.1.
4. Give both modules an address that answers, without a registration at w3id.org, which the operator rejected on 2026-12-28 ([plan](plan.md#ontology)), publish the SHACL shapes, SPARQL projection query and four empirical test cases, and submit the specification to ICA EGAD as a community extension profile for literary and personal archives.

## References

- ICA EGAD, Records in Contexts Ontology (RiC-O) 1.1 (`2025-05-22`), https://www.ica.org/standards/RiC/ontology
- ICA EGAD, Records in Contexts Application Guidelines (RiC-AG), version 0.1, October 2025, https://ica-egad.github.io/RiC-AG/
- IFLA Library Reference Model Element Set (LRMer), http://iflastandards.info/ns/lrm/lrmer/
- CIDOC Conceptual Reference Model (CRM) 7.1.3, https://www.cidoc-crm.org/
- W3C Provenance Ontology (PROV-O), https://www.w3.org/TR/prov-o/
- W3C Shapes Constraint Language (SHACL), https://www.w3.org/TR/shacl/
- Daquino, M. et al. (2022), Expressing Without Asserting in the Arts, IRCDL 2022, CEUR-WS 3160, https://ceur-ws.org/Vol-3160/short14.pdf
- Giagnolini, L. (2025), Born-Digital Archives Ontology (BoDi) 1.0.1, http://w3id.org/bodi#
- M3GIM Ontology 0.2, namespace `https://dhcraft.org/m3gim/ontology#` (does not answer), file https://github.com/DigitalHumanitiesCraft/m3gim/blob/main/vocab/m3gim.ttl
- Findbuch Core Model (`findbuch-template` 0.9.1), https://chpollin.github.io/findbuch
- Stefan Zweig Digital Estate Ontology documentation, [ontology.md](ontology.md)

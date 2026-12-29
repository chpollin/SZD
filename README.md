# Stefan Zweig Digital (SZD)

Digital humanities project for the complete digitization and online availability of Stefan Zweig's works, correspondence, autographs, biographical materials, and personal library.

- Website: https://stefanzweig.digital
- Zenodo archive: https://zenodo.org/records/17421555

---

## Repository Structure

### Primary Data

The [data/](data/) directory contains the TEI-XML sources of the catalogue.

- Works (SZDMSK), manuscripts, typescripts, notebooks and proofs
- Correspondence (SZDKOR), the correspondence index with every per-person Konvolut of GAMS production in `data/Correspondence/konvolute/`
- Autographs (SZDAUT), Zweig's collection of autographs by other hands
- Library (SZDBIB), the reconstructed private library
- Essays (SZDESS), the essay filing (Aufsatzablage)
- Personal Documents (SZDLEB), life documents
- Biography (SZDBIO), the Lebenskalender timeline
- Themes, curated thematic pages in `data/Issue/`
- Klawiter bibliography (SZDKLA), delivered by [klawiter-rescue](https://github.com/chpollin/klawiter-rescue) in `data/Klawiter/`
- Indices for persons (SZDPER), corporate bodies (SZDORG), repositories (SZDSTA) and works (SZDWRK), and the glossary

Files, PIDs and encoding are described in [knowledge/collections.md](knowledge/collections.md). The presentation layer that GAMS applies to these sources, the page stylesheets, the RDF transformation `szd-TORDF.xsl`, JavaScript, CSS, fonts, icons, images and the generated timeline data, lives in the ZimLab repository gams-www (https://zimlab.uni-graz.at/gams/projects/szd/gams-www), which holds only the files GAMS serves. Its documentation, tests and the other ingest material live here.

### GAMS ingest material

The [gams/](gams/) directory holds what the operator copies into Cirilo. [gams/query/](gams/query/README.md) contains the SPARQL templates of the `QUERY` datastreams of the five search objects. `szd-TOMETS.xsl`, `szd-MODStoDC_MAPPING.xsl` and `szd-tei-hssf.xsl` are documented copies of ingest transformations that GAMS does not read from gams-www, see [gams/README.md](gams/README.md).

### Local test harness

The [local-test-build/](local-test-build/README.md) directory renders the page stylesheets and the RDF transformation of a gams-www checkout with SaxonJS against the data of this repository and checks the result. It finds gams-www at `../ZIMLAB/szd` beside this repository or at the path in `SZD_WWW`.

A GAMS PID identifies one object. Several catalogue records can refer to the same facsimile, so counting references can overstate the number of objects. For correspondence, distinguish the facsimile, the catalogue description and the act of sending.

### Web Content

The [webpage/](webpage/) directory contains static page content and assets, including about pages, imprint, landing page content, audio files and images. [webpage/README.md](webpage/README.md) explains image linking and reference types.

### Zenodo Backup

The [szd-zenodo-backup/](szd-zenodo-backup/) directory holds the archival pipeline for long-term preservation on Zenodo. It contains only scripts and documentation. The data is generated locally and uploaded to Zenodo with DOI versioning. Usage is described in [szd-zenodo-backup/README.md](szd-zenodo-backup/README.md).

### Scripts

The [scripts/](scripts/) directory contains the data processing, repair, import and reconciliation scripts and the generator of the production ingest package. The overview is in [knowledge/INDEX.md](knowledge/INDEX.md#scripts). `python -m pytest -q scripts` runs their tests.

### Estate ontology (SZDO)

The [ontology/](ontology/) directory contains the Estate Ontology of Stefan Zweig Digital (SZDO, Nachlass-Ontologie), a formal OWL 2 DL ontology based on Records in Contexts (RiC-O 1.1), IFLA LRM and CIDOC CRM 7.1.3.

- Live documentation: https://chpollin.github.io/SZD/ontology/
- Namespace: `https://gams.uni-graz.at/o:szd.ontology#`, shared with the search data of GAMS that `szd-TORDF.xsl` writes
- Version 3.0.0, with terms for statements that name their producer, evidence and status
- Validation with `python ontology/validate.py`, `python ontology/check_alignment_owlrl.py` (against the three standards) and `python ontology/check_search_data.py` (against the search data)
- Design document: [knowledge/ontology.md](knowledge/ontology.md)
- [Worked example of a Klawiter title match](knowledge/ontology.md#klawiter-integration) and its [machine-readable proposal and review](ontology/klawiter-assertions.ttl)
- Draft proposal for extending RiC-O for literary and personal archives: [knowledge/RICO-EXTENSION-PROPOSAL.md](knowledge/RICO-EXTENSION-PROPOSAL.md)

### GitHub Pages

The [docs/](docs/) directory serves the documentation site at https://chpollin.github.io/SZD/.

- https://chpollin.github.io/SZD/project/ with project description, collections, methodology and FAIR compliance
- https://chpollin.github.io/SZD/ontology/ with the bilingual class and property reference
- https://chpollin.github.io/SZD/downloads/ with TEI-XML, RDF, ontology, glossary, Klawiter bibliography and Zenodo
- https://chpollin.github.io/SZD/lebenskalender/ with the Lebenskalender prototype

### Knowledge Base

The [knowledge/](knowledge/) directory holds the project knowledge of both repositories, covering collections and encoding, data gaps and checkup results, architecture and ingest, the ontology design, the rendering, search and RDF of the presentation layer, testing and deployment, the plan of open work and the work journal. [knowledge/INDEX.md](knowledge/INDEX.md) is the entry point.

---

## Technology Stack

The project uses TEI-XML (Text Encoding Initiative P5) as the primary data format. Facsimile objects carry METS/MODS metadata after the DFG-METS profile, and Zenodo deposits use DataCite Schema 4.0. The website runs on GAMS (Geisteswissenschaftliches Asset Management System) hosted at University of Graz, providing XML/TEI repository infrastructure, METS/MODS metadata support, and Blazegraph for SPARQL queries. Long-term archival storage is provided by Zenodo with DOI versioning. Data processing, validation, and ontology tooling are written in Python.

---

## Licence

- Code, scripts and tooling are licensed under [MIT](LICENSE).
- The ontology, documentation, knowledge documents and other textual content are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- Archival research data, the TEI-XML encoded estate materials and digital facsimiles originate from the Stefan Zweig collection held by the Literaturarchiv Salzburg (Paris Lodron University of Salzburg). Those rights remain with the archive.

---

## Contributors

### Creators

- Lina Maria Zangerl (Literaturarchiv Salzburg) - https://orcid.org/0000-0001-9709-3669
- Julia Rebecca Glunk (Literaturarchiv Salzburg) - https://orcid.org/0000-0001-6647-9729
- Oliver Matuschek
- Christopher Pollin (Digital Humanities Craft OG) - https://orcid.org/0000-0002-4879-129X

### Institutions

- Literaturarchiv Salzburg (Paris Lodron University of Salzburg) - Original materials and digitization
- GAMS (University of Graz) - Digital infrastructure and hosting platform
- Zenodo - Long-term preservation platform

---

## Contact

Email: 

- info@stefanzweig.digital
- christopher.pollin@dhcraft.org


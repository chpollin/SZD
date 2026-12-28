# GAMS ingest material

Files that the operator copies into Cirilo and that GAMS therefore never reads from the served folder of gams-www. `szd-TORDF.xsl` is the exception and stays in gams-www, because the datastream `TORDF` of `cirilo:TEI.szd` redirects to its served copy.

| File | Cirilo datastream | State read on 2026-10-28 |
|---|---|---|
| [query/](query/README.md) | `QUERY` of the five objects `query:szd.*` | copied by the operator, compared by `local-test-build/check-instance.py` |
| `szd-TOMETS.xsl` | `TOMETS` of `cirilo:szd` | byte copy of the production datastream, which is inline |
| `szd-MODStoDC_MAPPING.xsl` | none | `DC_MAPPING` of `cirilo:szd` is a short generic metadata mapping, so this file is a kept copy of an earlier mapping |
| `szd-tei-hssf.xsl` | none | `HSSF_STYLESHEET` and `TEItoHSSF` of `cirilo:szd` were generic Gnumeric templates on staging, and `HSSF_STYLESHEET` is missing in production, so this file serves as an editorial export tool |

A changed file here takes effect only when the operator copies it into the datastream. The values are read without login from `https://<host>/archive/objects/<pid>/datastreams/<dsid>/content`, one request after the other.

## What the stylesheets produce

`szd-TOMETS.xsl` turns the GAMS viewer structure (`vi:book`) into a METS document compatible with the DFG Viewer.

- `mets:dmdSec` with embedded MODS (title, names with roles, language, `originInfo`, subject and genre, the shelfmark as `mods:note[@type='signature']`)
- `mets:amdSec` with the DFG Viewer rights (`dv:rights`, `dv:links`)
- `mets:fileSec` with one `mets:file` (image/jpeg) per `vi:page` and its `FLocat`
- `mets:structMap` of `TYPE="PHYSICAL"` (page sequence) and `TYPE="LOGICAL"` (structure)
- `mets:structLink`, which links logical units to physical pages

This list was written for the version formerly kept in gams-www. The production datastream differs from it by one added `xsl:value-of select="vi:category"`.

`szd-MODStoDC_MAPPING.xsl` is an XSLT 1.0 crosswalk that loads the METS stream of the object at runtime and maps MODS to OAI Dublin Core. Fixed values are `dc:publisher` Literaturarchiv Salzburg and University of Salzburg, `dc:rights` CC BY 4.0 and `dc:relation` "STEFAN ZWEIG DIGITAL". Object types and subject groups are derived heuristically from shelfmark and title (`/W` a work, `/L` a personal document, `/AK` a picture postcard, `/B` a letter, "tagebuch" the diaries), an error-prone layer independent of the search.

`szd-tei-hssf.xsl` writes a Gnumeric workbook (`gmr:Workbook`) from the TEI for editorial and quality checks and branches by PID. Works and personal documents give collection, SZD ID, author, SZDPER, title, object type, repository, language and date, library and autographs give SZD ID, author, title, description, extent and binding, acquisition and repository. Missing values are marked "nope" or "xxx".

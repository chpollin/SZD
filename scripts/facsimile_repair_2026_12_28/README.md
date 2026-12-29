# Complete facsimile objects, 28 December 2026

GAMS lists page images it cannot deliver for a number of `cm:dfgMETS` objects, because the ingest looked for file names that did not exist on disk. `build_packages.py` builds for every such object whose scans exist locally a METS package that adds the missing pages to the object GAMS already has.

```
python scripts/facsimile_repair_2026_12_28/build_packages.py --mets <GAMS download>/data --current <served METS> --scans <scan archive> --out <new folder>
```

`--mets` is a download of all objects with their METS and the images GAMS served in October 2025. `--current` is a folder with the METS each object serves today. `--scans` is the archive of the original scans under `Documents/PROJECTS/szd`. All three lie outside the repository. `report.json` names each object built, its folder and the pages added.

## Decision of 29 December 2026

The operator leaves the facsimiles as they are and does not ingest the packages (decision relayed by the coordinating session). The package folder `6b-faksimiles-mets` and the script stay, so the repair can be taken up again. Production therefore keeps this state, as the coordinating session read it on 29 December at 12:35:

- Ten objects lack pages, `o:szd.95`, `o:szd.227`, `o:szd.267`, `o:szd.268`, `o:szd.315`, `o:szd.351`, `o:szd.1440`, `o:szd.2213`, `o:szd.2574` and `o:szd.2743`. On the missing pages that were looked at, the manifest names only a file without an address, for example page 108 of `o:szd.267`.
- The manifest of seven objects is not valid JSON, `o:szd.67`, `o:szd.174`, `o:szd.314`, `o:szd.939`, `o:szd.2291`, `o:szd.2409` and `o:szd.2935`. `o:szd.939` lacks pages as well.

The operator deleted the duplicates `o:szd.3533` to `o:szd.3549` in Cirilo on the same day. At 12:40 the coordinating session found that all 17 answer with 404 for the manifest and the first image, while the 17 original objects answer with 200 and still stand in the facsimile gallery.

## Why METS

The first version of the package held viewer XML. Its ingest on 28 December 2026 created 17 new objects, `o:szd.3533` to `o:szd.3549`, instead of updating the old ones. Cirilo transforms viewer XML into METS first and reads the PID from the result, and `szd-TOMETS.xsl` does not write the shelfmark and PID it looks for. A METS whose `mods:identifier` of type `urn` names an existing PID updates that object. Pages whose reference begins with `http://` stay as they are, so the package holds only the missing images and their thumbnails. The build removes the entries `FContent` and `CONTENTIDS` of these pages, because Cirilo writes the first anew without removing an old one and the second only where none exists.

## Evidence

- All 17 packages ran offline through the classes of Cirilo with a repository that only records what would be written. Each was valid, named the right PID and was logged as refreshed. File list, page order, structure and links of the resulting METS equal those served today, apart from the added pages. No package has been ingested on GAMS yet.

- The METS that GAMS serves decides PID, metadata, page order and page structure. Five viewer files beside the scans name another PID than the catalogue, `o:szd.347` for `o:szd.267`, `o:szd.348` for `o:szd.268`, `o:szd.352` for `o:szd.315`, `o:szd.1449` for `o:szd.1440` and `o:szd.7145` for `o:szd.2213`. An ingest from them would have overwritten other objects.
- Every page GAMS delivers equals the local scan with the same page number byte for byte. This proves the numbering by which the missing pages are added.
- The scans of `SZ-SAM/W2` (`o:szd.939`) change from `_099.jpg` to `-100.jpg`. This is why its later pages were never found. The package names all images alike.
- All images decode except the one named below.

## Objects with corrected labels

`o:szd.67`, `o:szd.174`, `o:szd.314`, `o:szd.2291`, `o:szd.2409` and `o:szd.2935` have all their images. Straight quotation marks in their labels make the manifest unreadable, see [collections](../../knowledge/collections.md#iiif-structure-labels-in-book-sources). They are built with typographic quotation marks. The images are those GAMS serves, including page 58 of `o:szd.67`, where the local scan is another file.

The same defect is in five labels of `o:szd.939`, whose package adds missing pages as well. For `o:szd.67`, `o:szd.174` and `o:szd.314` the correction was tried on copies of the manifests GAMS serves, and all three became valid JSON with 237, 122 and 55 pages.

## Check after the ingest

This applies if the packages are ingested after all. Fetch `https://gams.uni-graz.at/<PID>/sdef:IIIF/getManifest` once for each object. It has to be valid JSON with the expected number of pages. Then open the object in the viewer and look at labels and images.

## Not built, the scan is missing locally as well

| Object | Shelfmark | Missing pages |
|---|---|---|
| `o:szd.231` | `SZ-AAP/W43` | 188 to 192, note sheets of 1940 (page 96 exists locally) |
| `o:szd.2430` | `SZ-AAP/W-AA143.1` | 2 to 6, text, and 7, colour reference |
| `o:szd.1618` | `SZ-AAP/B1.263` | 3 and 4, text |
| `o:szd.524` | `SZ-SAM/AK.232` | 2, address side |
| `o:szd.2340`, `o:szd.2454`, `o:szd.2934` | `SZ-AAP/W-AA211.2`, `SZ-AAP/W-AA131.0`, `SZ-AP2/W-H172.3` | only the colour reference |

Page 6 of `o:szd.2291` (`SZ-AAP/W-AA183.2`) is a damaged file, on GAMS and in the scan archive. It begins with zero bytes and no program opens it. The archive has to supply these scans.

`o:szd.179`, `o:szd.196` and `o:szd.197` lack pages too. No catalogue entry links them, the catalogue uses `o:szd.198` for the same shelfmark.

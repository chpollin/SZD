#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
"""Build METS packages that repair existing facsimile objects whose page images are missing on GAMS.

GAMS lists pages for these objects that it cannot deliver, because an earlier ingest looked for
image names that did not exist on disk. The package of an object is the METS that GAMS serves
today, in which only the missing pages point to a file beside it.

    current METS + scan archive -> per object: mets.xml, the missing pages and their thumbnails
                                -> <out>/<group>/<object folder>/

Cirilo refreshes an object only from a METS. A viewer XML (`book`) is first transformed with
TOMETS, which drops `idno`, and Cirilo looks for the PID afterwards, so it creates a new object
each time. That happened on 2026-12-28 with the first version of this package, which is why the
package holds METS. Cirilo leaves every page whose reference begins with http:// untouched.

A page that GAMS delivers must equal a local original byte for byte, which proves that names and
page numbers belong together before the missing pages are added by the same numbering. An object
with one page without a scan is left out as a whole, reported, and makes the exit code 1.
o:szd.179, o:szd.196 and o:szd.197 lack pages too, but the catalogue links o:szd.198 for the same
shelfmark and none of the three, so they are not repaired.

Straight quotation marks in structure labels become typographic ones, because GAMS writes labels
unescaped into the IIIF manifest (see scripts/iiif_structure_labels).

    uv run build_packages.py --mets <download>/data --current <folder> --scans <PROJECTS>/szd --out <new folder>
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageOps

METS = "{http://www.loc.gov/METS/}"
MODS = "{http://www.loc.gov/mods/v3}"
DV = "{http://dfg-viewer.de/}"
HREF = "{http://www.w3.org/1999/xlink}href"
LINK = "{http://www.w3.org/1999/xlink}"
NAMESPACES = {
    "mets": METS[1:-1],
    "mods": MODS[1:-1],
    "dv": DV[1:-1],
    "xlink": LINK[1:-1],
    "vi": "http://gams.uni-graz.at/viewer",
    "x": "adobe:ns:meta/",
    "exif": "http://ns.adobe.com/exif/1.0/",
}
THUMBNAIL = (150, 150)  # the size Cirilo gives a thumbnail

# Objects linked from the catalogue whose missing pages all exist locally (checked 2026-12-28).
OBJECTS = {
    "267": "Werke",
    "268": "Werke",
    "939": "Werke",
    "227": "Werke",
    "315": "Werke",
    "351": "Werke",
    "2213": "Aufsatzablage",
    "2574": "Aufsatzablage",
    "2743": "Aufsatzablage",
    "95": "Lebensdokumente",
    "1440": "Korrespondenz",
}
# Complete on GAMS, but straight quotation marks in their labels make the IIIF manifest unreadable
# (scripts/iiif_structure_labels). Their package is the METS alone.
LABEL_REPAIRS = dict.fromkeys(("67", "174", "314", "2291", "2409", "2935"), "Beschriftung")
# Generated packages lie in the scan archive too and must not serve as originals.
IGNORED = ("ingest_",)


class PackageError(Exception):
    """An object cannot be built completely."""


@dataclass(frozen=True)
class Page:
    label: str
    source: Path
    was_missing: bool


def _number(name: str) -> int:
    match = re.search(r"[-_](\d+)\.jpe?g$", name, re.IGNORECASE)
    if not match:
        raise PackageError(f"no page number in {name}")
    return int(match[1])


def _stem(name: str) -> str:
    return re.sub(r"[-_]\d+\.jpe?g$", "", name, flags=re.IGNORECASE).lower()


def _digest(path: Path) -> str:
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def _scan_index(scans: Path) -> tuple[dict[int, list[Path]], dict[tuple[str, int], list[Path]]]:
    by_size: dict[int, list[Path]] = defaultdict(list)
    by_page: dict[tuple[str, int], list[Path]] = defaultdict(list)
    for path in scans.rglob("*.jpg"):
        if path.relative_to(scans).parts[0].startswith(IGNORED):
            continue
        by_size[path.stat().st_size].append(path)
        if re.search(r"[-_]\d+\.jpg$", path.name, re.IGNORECASE):
            by_page[_stem(path.name), _number(path.name)].append(path)
    return by_size, by_page


def _labels(mets: ET.Element) -> list[str]:
    """The structure label of every page, in page order."""
    logical = mets.find(f"{METS}structMap[@TYPE='LOGICAL']/{METS}div")
    units = {div.get("ID"): div.get("TYPE", "") for div in logical.iter(f"{METS}div")}
    pages = {link.get(f"{LINK}to"): units[link.get(f"{LINK}from")] for link in mets.iter(f"{METS}smLink")}
    physical = mets.find(f"{METS}structMap[@TYPE='PHYSICAL']/{METS}div")
    return [_typographic(pages[div.get("ID")]) for div in physical]


def _pages(mets: ET.Element, images: Path, by_size: dict, by_page: dict, complete: bool) -> list[Page]:
    links = {}
    for file in mets.iter(f"{METS}file"):
        if file.get("ID", "").startswith("IMG."):
            links.setdefault(int(file.get("ID")[4:]), file.find(f"{METS}FLocat").get(HREF))
    labels = _labels(mets)
    if sorted(links) != list(range(1, len(labels) + 1)):
        raise PackageError("page numbers of METS are not continuous")
    pages, stems = [], set()
    for number, label in enumerate(labels, start=1):
        href = links[number]
        if href.startswith("http"):
            served = images / f"IMG_{number}.jpg"
            digest = _digest(served)
            same = [p for p in by_size[served.stat().st_size] if _digest(p) == digest]
            match = [p for p in same if _number(p.name) == number]
            if not match and complete:
                # No page is added to such an object, so nothing hangs on the numbering of the scans
                # and the image GAMS serves today goes back unchanged.
                pages.append(Page(label, served, was_missing=False))
                continue
            if not match:
                raise PackageError(f"page {number}: no local original with this content and number")
        else:
            name = re.split(r"[\\/]", href)[-1]
            match = by_page[_stem(name), number] if _number(name) == number else []
            if not match:
                raise PackageError(f"page {number}: scan {name} not found")
            if len({_digest(p) for p in match}) > 1:
                raise PackageError(f"page {number}: different scans named {name}")
        stems.add(_stem(match[0].name))
        pages.append(Page(label, match[0], not href.startswith("http")))
    if len(stems) != 1:
        raise PackageError(f"pages come from several shelfmarks: {sorted(stems)}")
    return pages


def _text(root: ET.Element, path: str) -> str:
    return (root.findtext(path) or "").strip()


def _repair(mets: ET.Element, pid: str, pages: list[Page], names: list[str]) -> None:
    """Point the missing pages to local files and correct the labels, everything else stays."""
    mods = next(mets.iter(f"{MODS}mods"))
    if _text(mods, f"{MODS}identifier[@type='urn']").removeprefix("info:fedora/") != pid:
        raise PackageError("METS names another PID")
    for div in mets.find(f"{METS}structMap[@TYPE='LOGICAL']").iter(f"{METS}div"):
        for key in ("TYPE", "LABEL"):
            if key in div.attrib:
                div.set(key, _typographic(div.get(key)))
    files = {file.get("ID"): file for file in mets.iter(f"{METS}file")}
    thumbs = mets.find(f"{METS}fileSec/{METS}fileGrp[@USE='THUMBS']")
    physical = mets.find(f"{METS}structMap[@TYPE='PHYSICAL']/{METS}div")
    for number, (page, name) in enumerate(zip(pages, names, strict=True), start=1):
        if not page.was_missing:
            continue
        image = files[f"IMG.{number}"]
        image.find(f"{METS}FLocat").set(HREF, name)
        # Cirilo adds the pixel size of every image it stores and would leave an older entry beside it.
        for size in image.findall(f"{METS}FContent"):
            image.remove(size)
        # It writes the address of the page only where none stands, a file name left here would stay.
        physical[number - 1].attrib.pop("CONTENTIDS", None)
        key = f"TBN.{number}"
        if key not in files:
            position = sum(int(file.get("ID")[4:]) < number for file in thumbs)
            files[key] = ET.Element(f"{METS}file", {"ID": key, "MIMETYPE": "image/jpeg"})
            ET.SubElement(files[key], f"{METS}FLocat", {"LOCTYPE": "URL"})
            thumbs.insert(position, files[key])
            ET.SubElement(physical[number - 1], f"{METS}fptr", {"FILEID": key})
        files[key].find(f"{METS}FLocat").set(HREF, _thumbnail_name(name))


def _typographic(label: str) -> str:
    return re.sub(r'"([^"]*)"', r"„\1“", label)


def _thumbnail_name(name: str) -> str:
    return name.replace(".jpg", "_tbn.jpg")


def _thumbnail(source: Path, target: Path) -> None:
    with Image.open(source) as image:
        image.draft("RGB", (600, 600))  # decode the JPEG at reduced size, far faster for full scans
        ImageOps.pad(image.convert("RGB"), THUMBNAIL, color="lightgray").save(target, quality=85)


def _build(number: str, group: str, args: argparse.Namespace, index: tuple[dict, dict]) -> dict:
    pid = f"o:szd.{number}"
    folders = [p for p in args.mets.glob(f"*/o_szd.{number}") if p.is_dir()]
    if not folders:
        raise PackageError("no METS download")
    mets = ET.parse(args.current / f"o_szd.{number}.mets.xml").getroot()
    pages = _pages(mets, folders[0] / "images", *index, complete=number in LABEL_REPAIRS)
    name = re.sub(r"[-_]\d+\.jpg$", "", pages[0].source.name, flags=re.IGNORECASE)
    names = [f"{name}_{position:03}.jpg" for position in range(1, len(pages) + 1)]
    _repair(mets, pid, pages, names)
    target = args.out / group / name
    target.mkdir(parents=True)
    for page, image in zip(pages, names, strict=True):
        if page.was_missing:
            shutil.copy2(page.source, target / image)
            _thumbnail(page.source, target / _thumbnail_name(image))
    ET.ElementTree(mets).write(target / "mets.xml", encoding="utf-8", xml_declaration=True)
    return {
        "pid": pid,
        "title": _text(next(mets.iter(f"{MODS}mods")), f"{MODS}titleInfo/{MODS}title"),
        "folder": f"{group}/{name}",
        "pages": len(pages),
        "added": [position for position, page in enumerate(pages, start=1) if page.was_missing],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--mets", type=Path, required=True, help="data folder of the GAMS download")
    parser.add_argument("--current", type=Path, required=True, help="METS_SOURCE as GAMS serves it today")
    parser.add_argument("--scans", type=Path, required=True, help="archive of the original scans")
    parser.add_argument("--out", type=Path, required=True, help="folder that does not exist yet")
    args = parser.parse_args()
    if args.out.exists():
        # The operator may be ingesting from an existing package, so it is never rebuilt in place.
        sys.exit(f"{args.out} exists, choose a new folder")
    for prefix, uri in NAMESPACES.items():
        ET.register_namespace(prefix, uri)
    index = _scan_index(args.scans)
    built, errors = [], []
    for number, group in (OBJECTS | LABEL_REPAIRS).items():
        try:
            built.append(_build(number, group, args, index))
            print(f"o:szd.{number}: {built[-1]['pages']} pages, {len(built[-1]['added'])} of them new on GAMS")
        except (PackageError, OSError) as error:
            errors.append({"pid": f"o:szd.{number}", "error": str(error)})
            print(f"o:szd.{number}: LEFT OUT, {error}", file=sys.stderr)
    report = {"built": built, "errors": errors}
    (Path(__file__).parent / "report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )
    print(f"{len(built)} built, {len(errors)} left out, {sum(len(b['added']) for b in built)} pages added")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())

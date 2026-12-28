#!/usr/bin/env python3
"""Build complete ingest folders for facsimile objects whose page images are missing on GAMS.

GAMS lists pages for these objects that it cannot deliver, because an earlier ingest looked for
image names that did not exist on disk. The METS that GAMS serves is taken as the truth about an
object: its PID, metadata, page order and page structure. The viewer XML beside the local scans is
not used, because several of these files name another PID (SZ-AAP/W11 says o:szd.347 and is
o:szd.267), and an ingest from them would overwrite the wrong object.

    METS download + scan archive -> per object: every page with its original scan
                                 -> <out>/<group>/<object folder>/Result_<name>.xml and <name>_001.jpg ...

A page that GAMS delivers must equal a local original byte for byte, which proves that names and
page numbers belong together before the missing pages are added by the same numbering. An object
with one page without a scan is left out as a whole, reported, and makes the exit code 1.
o:szd.179, o:szd.196 and o:szd.197 lack pages too, but the catalogue links o:szd.198 for the same
shelfmark and none of the three, so they are not repaired.

Straight quotation marks in structure labels become typographic ones, because GAMS writes labels
unescaped into the IIIF manifest (see scripts/iiif_structure_labels).

Regime: single-file script, standard library only.

    python build_packages.py --mets <download>/data --scans <PROJECTS>/szd --out <new folder>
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

METS = "{http://www.loc.gov/METS/}"
MODS = "{http://www.loc.gov/mods/v3}"
DV = "{http://dfg-viewer.de/}"
HREF = "{http://www.w3.org/1999/xlink}href"
LINK = "{http://www.w3.org/1999/xlink}"
VIEWER = "http://gams.uni-graz.at/viewer"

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
# (scripts/iiif_structure_labels). An ingest with the corrected labels needs the images as well.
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
    return [re.sub(r'"([^"]*)"', r"„\1“", pages[div.get("ID")]) for div in physical]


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


def _book(mets: ET.Element, pid: str, pages: list[Page], names: list[str]) -> ET.Element:
    mods = next(mets.iter(f"{MODS}mods"))
    if _text(mods, f"{MODS}identifier[@type='urn']") != f"info:fedora/{pid}":
        raise PackageError("METS names another PID")
    book = ET.Element(f"{{{VIEWER}}}book")

    def add(tag: str, value: str, parent: ET.Element = book) -> None:
        if value:
            ET.SubElement(parent, f"{{{VIEWER}}}{tag}").text = value

    add("title", _text(mods, f"{MODS}titleInfo/{MODS}title"))
    add("author", _text(mods, f"{MODS}name/{MODS}displayForm"))
    add("idno", pid)
    add("date", _text(mods, f"{MODS}originInfo/{MODS}dateIssued"))
    add("language", _text(mods, f"{MODS}language/{MODS}languageTerm[@type='text']"))
    add("languageCode", _text(mods, f"{MODS}language/{MODS}languageTerm[@type='code']"))
    add("category", _text(mods, f"{MODS}subject/{MODS}genre"))
    add("source", _text(mods, f"{MODS}titleInfo/{MODS}note[@type='signature']"))
    owner = ET.SubElement(book, f"{{{VIEWER}}}owner")
    add("name", next(mets.iter(f"{DV}owner")).text.strip(), owner)
    structure = ET.SubElement(book, f"{{{VIEWER}}}structure")
    # Two neighbouring units may carry the same label, so the unit and not the label opens a div.
    units = [link.get(f"{LINK}from") for link in _links_in_page_order(mets)]
    div, current = None, None
    for unit, page, name in zip(units, pages, names, strict=True):
        if unit != current:
            div, current = ET.SubElement(structure, f"{{{VIEWER}}}div", {"type": page.label}), unit
        ET.SubElement(div, f"{{{VIEWER}}}page", {HREF: name})
    return book


def _links_in_page_order(mets: ET.Element) -> list[ET.Element]:
    return sorted(mets.iter(f"{METS}smLink"), key=lambda link: int(link.get(f"{LINK}to").split(".")[1]))


def _build(number: str, group: str, args: argparse.Namespace, index: tuple[dict, dict]) -> dict:
    pid = f"o:szd.{number}"
    folders = [p for p in args.mets.glob(f"*/o_szd.{number}") if p.is_dir()]
    if not folders:
        raise PackageError("no METS download")
    mets = ET.parse(folders[0] / "mets.xml").getroot()
    pages = _pages(mets, folders[0] / "images", *index, complete=number in LABEL_REPAIRS)
    name = re.sub(r"[-_]\d+\.jpg$", "", pages[0].source.name, flags=re.IGNORECASE)
    names = [f"{name}_{position:03}.jpg" for position in range(1, len(pages) + 1)]
    book = _book(mets, pid, pages, names)
    target = args.out / group / name
    target.mkdir(parents=True)
    for page, image in zip(pages, names, strict=True):
        shutil.copy2(page.source, target / image)
    ET.indent(book)
    ET.ElementTree(book).write(target / f"Result_{name}.xml", encoding="utf-8", xml_declaration=True)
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
    parser.add_argument("--scans", type=Path, required=True, help="archive of the original scans")
    parser.add_argument("--out", type=Path, required=True, help="folder that does not exist yet")
    args = parser.parse_args()
    if args.out.exists():
        # The operator may be ingesting from an existing package, so it is never rebuilt in place.
        sys.exit(f"{args.out} exists, choose a new folder")
    ET.register_namespace("", VIEWER)
    ET.register_namespace("xlink", LINK[1:-1])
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

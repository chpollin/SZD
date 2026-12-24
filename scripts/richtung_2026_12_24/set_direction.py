# /// script
# requires-python = ">=3.11"
# dependencies = ["lxml"]
# ///
"""Set correspDesc/@type in the Konvolut files from the names in correspAction.

Reads data/Correspondence/konvolute/*.xml. A letter that names Stefan Zweig as sender
gets fromZweig, one that names him as recipient gets toZweig. Every other record stays
as it is and goes to open_cases.csv, which the operator decides.

Only the start tag of correspDesc is replaced in the bytes of the file, so that no
serialiser touches the rest.

Usage:
    python scripts/richtung_2026_12_24/set_direction.py            # dry run
    python scripts/richtung_2026_12_24/set_direction.py --apply    # writes data, log and list
    python scripts/richtung_2026_12_24/set_direction.py --verify   # exit 1 on a contradiction

--third-party, with any of the three, also sets thirdParty on letters whose sender and
recipient are both named and neither is Zweig. The stylesheets in production print
"unbekannt" as sender for that value, so it is applied together with their release.
"""

import argparse
import csv
import re
import sys
from pathlib import Path

from lxml import etree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from _szd_io import gnd_ids, write_atomic

KONVOLUTE = HERE.parents[1] / "data" / "Correspondence" / "konvolute"
TEI = "{http://www.tei-c.org/ns/1.0}"
XML_ID = "{http://www.w3.org/XML/1998/namespace}id"
ZWEIG_GND = "118637479"
ZWEIG_INDEX = "SZDPER.1560"
ZWEIG_NAME = re.compile(r"\bStefan\b.*\bZweig\b|\bZweig\b.*\bStefan\b")
UNKNOWN = re.compile(r"Unbekannt|Unidentified|Unknown", re.IGNORECASE)
START_TAG = re.compile(rb"<correspDesc\b[^>]*>")

# Clear by the names, but left to the operator.
#
# SZDKOR.meyer-richard.1 has empty name elements for its sender. With a direction the page
# prints date and address in place of the sender, without one it prints "unbekannt".
#
# The facsimile of SZDKOR.reichner-herbert.B.41 (o:szd.1532) also stands as
# SZDKOR.unidentified.105, where writer and addressee are unknown. The file belongs to the
# key because the same xml:id names another letter in other Konvolut files.
DOUBTFUL = {
    ("szd.korrespondenzen.meyer-richard.xml", "SZDKOR.meyer-richard.1"),
    ("szd.korrespondenzen.friedenthal-richard.xml", "SZDKOR.reichner-herbert.B.41"),
}


def _text(element: etree._Element) -> str:
    return " ".join("".join(element.itertext()).split())


def _names(corresp: etree._Element, role: str) -> list[etree._Element]:
    return [
        child
        for action in corresp.iter(f"{TEI}correspAction")
        if action.get("type") == role
        for child in action
        if child.tag in (f"{TEI}persName", f"{TEI}orgName")
    ]


def is_zweig(name: etree._Element) -> bool:
    """Whether the reference names Stefan Zweig, in any of the forms the files use."""
    ref = name.get("ref", "")
    return ZWEIG_GND in gnd_ids(ref) or ZWEIG_INDEX in re.split(r"[\s;,#]+", ref)


def direction(corresp: etree._Element) -> str | None:
    """Return the direction the names state, None where Zweig stands on no side or on both."""
    sent = any(map(is_zweig, _names(corresp, "sent")))
    received = any(map(is_zweig, _names(corresp, "received")))
    if sent == received:
        return None
    return "fromZweig" if sent else "toZweig"


def between_others(corresp: etree._Element) -> bool:
    """Whether both sides name someone identified. An unknown writer could be Zweig.

    A firm counts as identified also where the person who signed for it is not.
    """
    names = _names(corresp, "sent") + _names(corresp, "received")
    if any(is_zweig(name) or ZWEIG_NAME.search(_text(name)) for name in names):
        return False
    return all(
        any(
            text and not UNKNOWN.search(text)
            for text in map(_text, _names(corresp, role))
        )
        for role in ("sent", "received")
    )


def process(path: Path, third_party: bool) -> tuple[bytes, list[dict], list[dict]]:
    raw = path.read_bytes()
    records = list(etree.fromstring(raw).iter(f"{TEI}correspDesc"))
    tags = list(START_TAG.finditer(raw))
    if len(records) != len(tags):
        raise SystemExit(
            f"{path.name}: start tags and parsed elements differ, nothing written"
        )
    changes, open_cases, parts, position = [], [], [], 0
    for corresp, tag in zip(records, tags, strict=True):
        bibl = next(corresp.iterancestors(f"{TEI}biblFull"))
        current = corresp.get("type")
        if set(corresp.attrib) - {"type"}:
            raise SystemExit(f"{path.name}: unexpected attribute, nothing written")
        row = {
            "file": path.name,
            "id": bibl.get(XML_ID),
            "old": current or "",
            "sender": " + ".join(filter(None, map(_text, _names(corresp, "sent")))),
            "recipient": " + ".join(
                filter(None, map(_text, _names(corresp, "received")))
            ),
            "title": _text(next(bibl.iter(f"{TEI}title"))),
        }
        wanted = direction(corresp)
        if third_party and between_others(corresp):
            wanted = "thirdParty"
        if wanted is None or (path.name, row["id"].strip()) in DOUBTFUL:
            open_cases.append(row)
        elif wanted != current:
            changes.append(row | {"new": wanted})
            parts += [
                raw[position : tag.start()],
                f'<correspDesc type="{wanted}">'.encode(),
            ]
            position = tag.end()
    return b"".join([*parts, raw[position:]]), changes, open_cases


def _write_csv(path: Path, fields: list[str], rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--apply", action="store_true")
    mode.add_argument("--verify", action="store_true")
    parser.add_argument("--third-party", action="store_true")
    args = parser.parse_args()

    paths = sorted(KONVOLUTE.glob("*.xml"))
    if not paths:
        raise SystemExit(f"no Konvolut files in {KONVOLUTE}")
    # All files are read before the first is written, so an abort leaves no partial state.
    results = [(path, *process(path, args.third_party)) for path in paths]
    changes = [row for _, _, rows, _ in results for row in rows]
    open_cases = [row for _, _, _, rows in results for row in rows]
    print(f"{len(changes)} to change, {len(open_cases)} open")

    if args.verify:
        for row in changes:
            print(row["file"], row["id"], row["old"], "should be", row["new"])
        return 1 if changes else 0
    if args.apply and changes:
        for path, content, rows, _ in results:
            if rows:
                write_atomic(path, content.decode("utf-8"))
        fields = ["file", "id", "old", "new", "sender", "recipient", "title"]
        log = HERE / "direction_log.csv"
        # A later run adds to the log, so that the first correction stays on record.
        earlier = []
        if log.exists():
            with log.open(encoding="utf-8", newline="") as handle:
                earlier = list(csv.DictReader(handle))
        _write_csv(log, fields, earlier + changes)
        fields.remove("new")
        _write_csv(HERE / "open_cases.csv", fields, open_cases)
    return 0


if __name__ == "__main__":
    sys.exit(main())

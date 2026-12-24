#!/usr/bin/env python3
"""Correct GND numbers and person references after a comparison of every number with the GND.

The changes stand in corrections.csv, one row per place with the text it replaces. The table
was drawn up on 2026-12-24 from the records at lobid.org, this script takes nothing from the
network. The rules are described in the README.

Usage:

    python scripts/gnd_2026_12_24/apply_gnd.py            # dry run
    python scripts/gnd_2026_12_24/apply_gnd.py --apply
    python scripts/gnd_2026_12_24/apply_gnd.py --verify

Regime: script pipeline, standard library only, run with plain python.
"""

from __future__ import annotations

import argparse
import csv
import importlib.util
import re
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[1]
OUT_CSV = HERE / "gnd_log.csv"
PER = "data/Index/Person/SZDPER.xml"
ORG = "data/Index/Organisation/SZDORG.xml"
LOG_FIELDS = ["regel", "datei", "eintrag", "alt", "neu", "anzahl"]

_spec = importlib.util.spec_from_file_location("_szd_io", REPO_ROOT / "scripts" / "_szd_io.py")
szd_io = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(szd_io)

# id, surname, forename, GND, birth, death as in the GND record
NEW_PERSONS = [
    ("SZDPER.2337", "Haycraft", "Howard", "1055229264", "1905-07-24", "1991-11-12"),
    ("SZDPER.2338", "Pritt", "Denis Nowell", "115708715", "1887-09-22", "1972-05-23"),
    ("SZDPER.2339", "Oliveira", "Raul Régis de", "1422582817", "1874-10-10", "1942-07-09"),
    ("SZDPER.2340", "Lakin", "Cyril", "1046878913", "1893-12-19", "1948-06-23"),
    ("SZDPER.2341", "Frank", "Josef Maria", "116703024", "1895-06-03", "1975-04-09"),
    ("SZDPER.2342", "Fülöp-Miller", "Erika", "116845732", "1911-11-24", "1990-05-10"),
    ("SZDPER.2343", "Efros", "Abram", "115846638", "1888-04-21", "1954-11-19"),
    ("SZDPER.2344", "Gallati", "Rudolf", "137109849", "1880-07-17", "1943-05-30"),
    # no certain GND record
    ("SZDPER.2345", "Fromme", "Klaus", "", "", ""),
    ("SZDPER.2346", "Schierning", "[Maria?]", "", "", ""),
    ("SZDPER.2347", "Kaemmerer", "Erich Ami", "", "", ""),
    ("SZDPER.2348", "Miller", "Mrs", "", "", ""),
]
# id, name, GND, country, place, further element
NEW_ORGS = [
    ("SZDORG.68", "Musarion-Verlag", "55951-9", "Deutschland", "München", ""),
    # stood as a name variant in the entry of the dealer David H. Lowenherz
    ("SZDORG.69", "The British Museum", "38379-X", "Großbritannien", "London", '<idno type="SZDSTA">SZDSTA.37</idno>'),
    ("SZDORG.70", "International Copyright Bureau Ltd.", "1197651861", "Großbritannien", "London", ""),
    ("SZDORG.71", "Theatre Guild", "510308-3", "USA", "New York", ""),
    ("SZDORG.72", "Rascher und Cie.", "2001535-5", "Schweiz", "Zürich", ""),
    ("SZDORG.73", "Allert de Lange", "2077551-9", "Niederlande", "Amsterdam", ""),
    ("SZDORG.74", "Jüdischer Jugendverein (Düsseldorf)", "6021166-0", "Deutschland", "Düsseldorf", ""),
    ("SZDORG.75", "Kurverwaltung Bad Homburg", "1240176-6", "Deutschland", "Bad Homburg vor der Höhe", ""),
    ("SZDORG.76", "Kurverwaltung Bad Schallerbach", "2136648-2", "Österreich", "Bad Schallerbach", ""),
    ("SZDORG.77", "Stone and Blyth", "4420302-0", "Österreich", "Wien", ""),
]


def spans(text: str, entry: str) -> list[tuple[int, int]]:
    """Every record or index entry with the id, the whole text where the id is empty."""
    if not entry:
        return [(0, len(text))]
    pattern = rf'<(biblFull|person|org)\b[^>]*xml:id="{re.escape(entry)}".*?</\1>'
    return [match.span() for match in re.finditer(pattern, text, re.DOTALL)]


def replace(text: str, entry: str, old: str, new: str) -> tuple[str, int]:
    """Text with every occurrence replaced, and their number; a longer number is no occurrence."""
    pattern = re.escape(old) + (r"(?![\dX-])" if not entry else "")
    total = 0
    for start, end in reversed(spans(text, entry)):
        part, count = re.subn(pattern, lambda _: new, text[start:end])
        text, total = text[:start] + part + text[end:], total + count
    return text, total


def person_xml(person: tuple[str, ...]) -> str:
    entry, surname, forename, number, birth, death = person
    ref = f' ref="http://d-nb.info/gnd/{number}"' if number else ""
    dates = "".join(f'          <{tag} when="{when}"/>\n' for tag, when in (("birth", birth), ("death", death)) if when)
    return (
        f'        <person xml:id="{entry}">\n          <persName{ref}>\n'
        f"            <surname>{surname}</surname>\n            <forename>{forename}</forename>\n"
        f"          </persName>\n{dates}        </person>\n"
    )


def org_xml(org: tuple[str, ...]) -> str:
    entry, name, number, country, place, further = org
    last = f"          {further}\n" if further else ""
    return (
        f'        <org xml:id="{entry}">\n          <orgName ref="http://d-nb.info/gnd/{number}">{name}</orgName>\n'
        f"          <country>{country}</country>\n          <settlement>{place}</settlement>\n{last}        </org>\n"
    )


def add_entry(text: str, entry: str, number: str, block: str, end: str) -> str:
    """Text with the block before the end tag of its list, unchanged where it already stands."""
    if block in text:
        return text
    if f'xml:id="{entry}"' in text or (number and f'gnd/{number}"' in text):
        raise ValueError(f"{entry}: id or GND {number} is already in the index")
    at = text.rindex(end)
    return text[:at] + block + text[at:]


def build(rows: list[dict]) -> dict[str, tuple[str, str]]:
    """{file: (text on disk, text with every change)}, checked well formed."""
    with (HERE / "corrections.csv").open(encoding="utf-8", newline="") as handle:
        # Git may check the table out with CRLF, the texts are compared on LF
        table = [{key: cell.replace("\r\n", "\n") for key, cell in row.items()} for row in csv.DictReader(handle)]
    result = {}
    for file in dict.fromkeys([PER, ORG, *(row["datei"] for row in table)]):
        original = szd_io.read_text(REPO_ROOT / file)
        newline = "\r\n" if "\r\n" in original else "\n"
        text = original.replace("\r\n", "\n")
        file_rows = [row for row in table if row["datei"] == file]
        for at, row in enumerate(file_rows):
            text, count = replace(text, row["eintrag"], row["alt"], row["neu"])
            if count:
                rows.append({**row, "anzahl": count})
            elif row["eintrag"] and not any(
                row["neu"] in place
                for place in [text[a:b] for a, b in spans(text, row["eintrag"])]
                # a later row for the same record may have replaced the correction in turn
                + [later["alt"] for later in file_rows[at + 1 :] if later["eintrag"] == row["eintrag"]]
            ):
                raise ValueError(f"{file} {row['eintrag']}: neither {row['alt']!r} nor its correction found")
        added = {PER: [(p[0], p[3], person_xml(p), "      </listPerson>") for p in NEW_PERSONS],
                 ORG: [(o[0], o[2], org_xml(o), "      </listOrg>") for o in NEW_ORGS]}
        for entry, number, block, end in added.get(file, []):
            before, text = text, add_entry(text, entry, number, block, end)
            if text != before:
                rows.append({"regel": "new-entry", "datei": file, "eintrag": entry, "alt": "",
                             "neu": " ".join(block.split()), "anzahl": 1})
        ET.fromstring(text)  # trust boundary: never write what is not well formed
        result[file] = (original, text.replace("\n", newline))
    return result


def main() -> int:
    szd_io.console_utf8()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--apply", action="store_true", help="write the changes")
    parser.add_argument("--verify", action="store_true", help="check the written state only")
    args = parser.parse_args()
    rows: list[dict] = []
    texts = build(rows)
    if args.verify:
        for row in rows:
            print(f"FAIL  {row['datei']} {row['eintrag']}: {row['regel']} not written")
        if not rows:
            print("OK  every correction is in the data and every file is well formed")
        return 1 if rows else 0
    for row in rows:
        print(f"OK  {row['regel']}  {row['datei']}  {row['eintrag']}  {row['anzahl']}")
    if not args.apply:
        print(f"SKIP  dry run, {len(rows)} changes planned")
        return 0
    for file, (original, text) in texts.items():
        if text != original:
            szd_io.write_atomic(REPO_ROOT / file, text)
    if rows:
        szd_io.append_log(OUT_CSV, LOG_FIELDS, rows)
    print(f"OK  {len(rows)} changes written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

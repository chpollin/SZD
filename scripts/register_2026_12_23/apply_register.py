#!/usr/bin/env python3
"""Write the person index entries, GND numbers and corrections approved on 2026-12-23 and 24.

The operator approved every value in this file after a reading at the German National
Library (DNB). Some identifications stay uncertain, the README names them. The script holds them as a fixed table and takes nothing from the network.

    add-gnd     an index entry without number receives the GND its records already carry
    new-person  a person the records name by GND receives the next free SZDPER number. Life
                dates come from the DNB record and stay out where the record has none.
    index-fix   an index entry carries the GND (and once the forename) of a namesake or a
                number the DNB redirects
    record-fix  a record carries a number the DNB does not hold, redirects or assigns to
                another person, and takes the number of the index entry
    title       one typing error in the header title of the autographs
    date        a year of death that contradicts the DNB, and an event without a date element

Every change names the value it replaces. A place that holds neither the old nor the new
value stops the run before anything is written.

Usage:

    python scripts/register_2026_12_23/apply_register.py            # dry run
    python scripts/register_2026_12_23/apply_register.py --apply
    python scripts/register_2026_12_23/apply_register.py --verify

Regime: script pipeline, standard library only, run with plain python.
"""

from __future__ import annotations

import argparse
import importlib.util
import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_CSV = Path(__file__).resolve().parent / "register_log.csv"

_spec = importlib.util.spec_from_file_location("_szd_io", REPO_ROOT / "scripts" / "_szd_io.py")
szd_io = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(szd_io)

PER = "data/Index/Person/SZDPER.xml"
KOR = "data/Correspondence/SZDKOR.xml"
BIB = "data/Library/SZDBIB.xml"
AUT = "data/Autograph/SZDAUT.xml"
BIO = "data/Biography/SZDBIO.xml"
LIL = "data/Correspondence/konvolute/szd.korrespondenzen.lilien-ephraim-mose.xml"
LOG_FIELDS = ["regel", "datei", "eintrag", "zeile", "alt", "neu"]


def gnd(number: str) -> str:
    return f'<persName ref="http://d-nb.info/gnd/{number}">'


@dataclass(frozen=True)
class Edit:
    """One replacement inside one entry, or in the whole file where entry is empty."""

    rule: str
    file: str
    entry: str
    old: str
    new: str
    count: int = 1


@dataclass(frozen=True)
class Person:
    id: str
    surname: str
    forename: str
    gnd: str
    birth: str = ""
    death: str = ""


ADD_GND = {
    "SZDPER.1683": "1077752091",
    "SZDPER.1709": "1012761371",
    "SZDPER.1768": "116516356",
    "SZDPER.1780": "127007718X",
    "SZDPER.1817": "129160784",
    "SZDPER.1877": "1270077287",
    "SZDPER.1884": "128492600",
    "SZDPER.2195": "116807334",
    "SZDPER.2240": "118668250",
}

RECORD_FIX = [
    ("SZDKOR.172", "118708899", "118546619"),
    ("SZDKOR.188", "1193619733", "119361973"),
    ("SZDKOR.224", "1187230811", "118723081"),
    ("SZDKOR.239", "115746582X", "120739755"),
    ("SZDKOR.244", "1187271766", "118727176"),
    ("SZDKOR.266", "1185771311", "118577131"),
    ("SZDKOR.348", "116710810", "128463848"),
]

EDITS = [
    *(Edit("add-gnd", PER, entry, "<persName>", gnd(number)) for entry, number in ADD_GND.items()),
    Edit("index-fix", PER, "SZDPER.1849", gnd("118870068"), gnd("131632302")),
    Edit("index-fix", PER, "SZDPER.1849", "<forename>Joan</forename>", "<forename>Jaume</forename>"),
    Edit("index-fix", PER, "SZDPER.680", gnd("119308169"), gnd("119512602")),
    Edit("index-fix", PER, "SZDPER.203", gnd("127134786"), gnd("116401230")),
    *(Edit("record-fix", KOR, entry, gnd(old), gnd(new)) for entry, old, new in RECORD_FIX),
    Edit("record-fix", KOR, "", gnd("127134786"), gnd("116401230")),
    Edit("record-fix", BIB, "", gnd("127134786"), gnd("116401230"), count=6),
    Edit("record-fix", BIB, "", gnd("1089561393"), gnd("119512602"), count=3),
    Edit("title", AUT, "", ">Autographensammmlung<", ">Autographensammlung<"),
    # Approved on 2026-12-24. The jurist Hugo Wolf, and Lilien instead of Otto Zarek.
    Edit("record-fix", KOR, "SZDKOR.917", gnd("118634712"), gnd("117759996")),
    Edit("record-fix", LIL, "SZDKOR.lilien-ephraim-mose.209", gnd("116966378"), gnd("118572938")),
    Edit("date", PER, "SZDPER.828", '<death when="1935-07-18"/>', '<death when="1925-07-18"/>'),
    Edit("date", BIO, "SZDBIO.5", '<span xml:lang="de">Wien, Juli 1900 </span>',
         '<span xml:lang="de">Wien, <date when="1900-07">Juli 1900</date> </span>'),
]

NEW_PERSONS = [
    Person("SZDPER.2330", "Parijanine", "Maurice", "124857760", "1885-12-28", "1937-10-30"),
    Person("SZDPER.2331", "Ascoli", "Gracia", "127371354"),
    Person("SZDPER.2332", "Fabricius", "Theodor", "133682668", "1501-02-02", "1570-09-15"),
    Person("SZDPER.2333", "Fuchs", "Guido", "135246024", "1880-07-31", "1946-12"),
    Person("SZDPER.2334", "Marcuse", "Ludwig", "118577646", "1894-02-08", "1971-08-02"),
    Person("SZDPER.2335", "Zuckerkandl", "Berta", "118758160", "1864-04-12", "1945"),
    # The jurist. SZDPER.1531 is the composer of the same name.
    Person("SZDPER.2336", "Wolf", "Hugo", "117759996", "1888-04-19"),
]


def line_of(text: str, pos: int) -> int:
    return text.count("\n", 0, pos) + 1


def entry_span(text: str, entry: str) -> tuple[int, int]:
    """Start and end of the person, event or biblFull that carries the id."""
    at = text.index(f'xml:id="{entry}"')
    tag = {"SZDPER": "person", "SZDBIO": "event"}.get(entry.split(".")[0], "biblFull")
    return at, text.index(f"</{tag}>", at)


def apply_edit(text: str, edit: Edit, rows: list[dict]) -> str:
    start, end = entry_span(text, edit.entry) if edit.entry else (0, len(text))
    part = text[start:end]
    if edit.old not in part and part.count(edit.new) >= edit.count:
        return text
    if part.count(edit.old) != edit.count:
        raise ValueError(
            f"{edit.file} {edit.entry}: {edit.old} found {part.count(edit.old)} times, expected {edit.count}"
        )
    for match in re.finditer(re.escape(edit.old), part):
        pos = start + match.start()
        entry = edit.entry or next(iter(re.findall(r'<biblFull xml:id="([^"]+)"', text[:pos])[-1:]), "")
        rows.append({"regel": edit.rule, "datei": edit.file, "eintrag": entry,
                     "zeile": line_of(text, pos), "alt": edit.old, "neu": edit.new})
    return text[:start] + part.replace(edit.old, edit.new) + text[end:]


def person_xml(person: Person, newline: str) -> str:
    lines = [
        f'        <person xml:id="{person.id}">',
        f"          {gnd(person.gnd)}",
        f"            <surname>{person.surname}</surname>",
        f"            <forename>{person.forename}</forename>",
        "          </persName>",
    ]
    if person.birth:
        lines.append(f'          <birth when="{person.birth}"/>')
    if person.death:
        lines.append(f'          <death when="{person.death}"/>')
    lines.append("        </person>")
    return newline.join(lines) + newline


def add_persons(text: str, rows: list[dict]) -> str:
    """Append the missing persons to listPerson; an id in use for someone else stops the run."""
    newline = "\r\n" if "\r\n" in text else "\n"
    for person in NEW_PERSONS:
        block = person_xml(person, newline)
        if block in text:
            continue
        numbers = [int(n) for n in re.findall(r'xml:id="SZDPER\.(\d+)', text)]
        if int(person.id.split(".")[1]) != max(numbers) + 1:
            raise ValueError(f"{person.id} is not the next free number, highest is {max(numbers)}")
        if f"gnd/{person.gnd}\"" in text:
            raise ValueError(f"{person.id}: the index already holds GND {person.gnd}")
        at = text.rindex("      </listPerson>")
        rows.append({"regel": "new-person", "datei": PER, "eintrag": person.id,
                     "zeile": line_of(text, at), "alt": "", "neu": " ".join(block.split())})
        text = text[:at] + block + text[at:]
    return text


def build(rows: list[dict]) -> dict[str, tuple[str, str]]:
    """{file: (text on disk, text with every change)}, checked well formed."""
    result = {}
    for file in (PER, KOR, BIB, AUT, BIO, LIL):
        original = szd_io.read_text(REPO_ROOT / file)
        text = original
        for edit in EDITS:
            if edit.file == file:
                text = apply_edit(text, edit, rows)
        if file == PER:
            text = add_persons(text, rows)
        ET.fromstring(text)  # trust boundary: never write what is not well formed
        result[file] = (original, text)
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
            print("OK  every approved change is in the data and every file is well formed")
        return 1 if rows else 0

    for row in rows:
        print(f"OK  {row['regel']}  {row['datei']}:{row['zeile']}  {row['eintrag']}  {row['alt']} -> {row['neu']}")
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

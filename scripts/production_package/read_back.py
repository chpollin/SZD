#!/usr/bin/env python3
"""Compare what GAMS production serves after an ingest with the ingested files.

The run has two steps, and only `compare --fetch` asks a server, once for each file.

    prepare   before the ingest, asks no server. Records the hashes of the package, builds the RDF
              that szd-TORDF.xsl derives from the Klawiter file, and the same for the file that was
              in production before (--before, a commit of this repository).
    compare   after the ingest. Compares the files saved under <work>/served. With --fetch it
              first saves those that are not there. A saved file is not asked for again. For a new
              reading, name another folder with --served.

Parts of compare are klawiter (TEI and RDF, two requests), ontology (one) and website (the served
script and stylesheet of the permalink against main of the frontend repository, two).

The TEI is compared element by element. An RDF graph is compared by its statements, a blank node
by what is said about it. If the RDF equals that of the file before, GAMS has not rebuilt it yet or
the ingest of the RDF failed, and the report says so.

Usage:
    python scripts/production_package/read_back.py prepare --package <folder> --work <folder> --before <commit>
    python scripts/production_package/read_back.py compare --package <folder> --work <folder> --fetch [--part klawiter]

Needs lxml and rdflib, and Node with the packages of local-test-build for prepare.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from itertools import zip_longest
from pathlib import Path

from lxml import etree
from rdflib import BNode, Graph
from rdflib.namespace import OWL

ROOT = Path(__file__).resolve().parents[2]
FRONTEND = ROOT.parent / "ZIMLAB/szd"
HOLDING = "data/Klawiter/SZDKLA.xml"
TEI_FILE = "1-klawiter/SZDKLA.xml"
ONTOLOGY_FILE = "2-ontologie/szd-ontology.xml"
OBJECTS = "https://gams.uni-graz.at/archive/objects"
SERVED = {
    "klawiter": {
        "klawiter.tei.xml": f"{OBJECTS}/o:szd.klawiter/datastreams/TEI_SOURCE/content",
        "klawiter.rdf.xml": f"{OBJECTS}/o:szd.klawiter/datastreams/RDF/content",
    },
    "ontology": {"ontology.rdf.xml": f"{OBJECTS}/o:szd.ontology/datastreams/ONTOLOGY/content"},
    "website": {
        "js/klawiter.js": "https://gams.uni-graz.at/szd/js/klawiter.js",
        "szd-static.xsl": "https://gams.uni-graz.at/szd/szd-static.xsl",
    },
}
PAUSE_SECONDS = 3
SHOWN = 10


def sha256(content: bytes) -> str:
    """The hash over LF line ends, as the knowledge base names it."""
    return hashlib.sha256(content.replace(b"\r\n", b"\n")).hexdigest()


def build_rdf(tei: Path, label: str, work: Path) -> Path:
    """The RDF of a Klawiter file as the ingest stylesheet writes it, built offline."""
    env = {**os.environ, "SZD_RDF_BUILD_DIR": str(work / "expected")}
    if (work / "expected" / label).exists():
        sys.exit(f"{work / 'expected' / label} exists, choose another work folder")
    subprocess.run(
        ["node", str(ROOT / "local-test-build/build-rdf.mjs"), "--rev", "main", "--label", label, str(tei)],
        check=True,
        env=env,
        cwd=ROOT / "local-test-build",
    )
    built = list((work / "expected" / label).glob("*.rdf.xml"))
    if len(built) != 1:
        sys.exit(f"expected one RDF file for {label}, found {built}")
    return built[0]


def statements(path: Path) -> Counter:
    """The statements of an RDF/XML file, each blank node replaced by all that is said about it."""
    graph = Graph().parse(path, format="xml", publicID="urn:szd:base")
    known: dict[BNode, str] = {}

    def name(term, open_nodes=()) -> str:
        if not isinstance(term, BNode):
            return term.n3()
        if term in open_nodes:
            raise ValueError("blank nodes that refer to each other in a circle")
        if term not in known:
            said = sorted(f"{p.n3()} {name(o, (*open_nodes, term))}" for p, o in graph.predicate_objects(term))
            known[term] = f"[{'; '.join(said)}]"
        return known[term]

    return Counter(f"{name(s)} {p.n3()} {name(o)}" for s, p, o in graph)


def compare_graphs(served: Counter, expected: Counter) -> dict:
    missing, extra = expected - served, served - expected
    return {
        "served": served.total(),
        "expected": expected.total(),
        "missing": missing.total(),
        "extra": extra.total(),
        "examples": {"missing": sorted(missing)[:SHOWN], "extra": sorted(extra)[:SHOWN]},
    }


def compare_tei(served: Path, expected: Path) -> list[str]:
    """Places where two TEI files differ in element, attribute or text, white space joined."""

    def items(path: Path):
        parser = etree.XMLParser(no_network=True, resolve_entities=False, huge_tree=True)
        for element in etree.parse(str(path), parser).getroot().iter(etree.Element):
            text, tail = (" ".join((part or "").split()) for part in (element.text, element.tail))
            yield element, (element.tag, dict(element.attrib), text, tail)

    found = []
    for one, other in zip_longest(items(served), items(expected)):
        if one is None or other is None:
            found.append("one file ends before the other")
            break
        if one[1] != other[1]:
            place = other[0].getroottree().getpath(other[0])
            found.append(f"{place}: {str(one[1])[:200]} instead of {str(other[1])[:200]}")
            if len(found) >= SHOWN:
                break
    return found


def saved(part: str, folder: Path, may_fetch: bool) -> list[str]:
    """What is missing of the files of one part. Each is asked for once, and only when allowed."""
    failed = []
    for name, url in SERVED[part].items():
        target = folder / name
        if target.exists():
            continue
        if not may_fetch:
            failed.append(f"{name} is not in {folder}, and without --fetch no server is asked")
            continue
        time.sleep(PAUSE_SECONDS)
        try:
            with urllib.request.urlopen(url, timeout=120) as answer:
                content = answer.read()
        except (urllib.error.URLError, TimeoutError) as error:
            failed.append(f"{name}: {error}")
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
        print(f"saved {name}, {len(content)} bytes")
    return failed


def report(label: str, faults: list[str]) -> bool:
    print(f"{'FAULT' if faults else 'OK'} {label}")
    for fault in faults:
        print(f"    {fault}")
    return not faults


def graph_faults(result: dict) -> list[str]:
    if not result["missing"] and not result["extra"]:
        return []
    examples = [f"{kind}: {line[:300]}" for kind, lines in result["examples"].items() for line in lines]
    return [f"{result['missing']} statements missing, {result['extra']} not expected", *examples]


def compare_klawiter(served: Path, package: Path, work: Path) -> bool:
    plan = json.loads((work / "expected/expected.json").read_text(encoding="utf-8"))
    if sha256((package / TEI_FILE).read_bytes()) != plan["tei"]:
        sys.exit("the file in the package is not the one prepare has seen")
    faults = compare_tei(served / "klawiter.tei.xml", package / TEI_FILE)
    if faults and not compare_tei(served / "klawiter.tei.xml", work / "expected/SZDKLA-before.xml"):
        faults = ["GAMS still serves the file before."]
    good = report("TEI as delivered", faults)
    found = statements(served / "klawiter.rdf.xml")
    result = compare_graphs(found, statements(work / plan["rdf"]))
    faults = graph_faults(result)
    if faults and found == statements(work / plan["rdfBefore"]):
        faults = ["GAMS still serves the RDF of the file before. Wait for it, then ingest again if it stays."]
    print(f"     RDF served {result['served']} statements, expected {result['expected']}")
    return report("RDF as built locally", faults) and good


def compare_ontology(served: Path, package: Path) -> bool:
    path = served / "ontology.rdf.xml"
    versions = sorted(str(v) for v in Graph().parse(path, format="xml").objects(None, OWL.versionInfo))
    print(f"     version served: {', '.join(versions) or 'none'}")
    return report(
        "ontology as delivered", graph_faults(compare_graphs(statements(path), statements(package / ONTOLOGY_FILE)))
    )


def compare_website(served: Path) -> bool:
    faults = []
    for name in SERVED["website"]:
        wanted = subprocess.run(["git", "-C", str(FRONTEND), "show", f"main:{name}"], capture_output=True, check=True)
        if sha256(wanted.stdout) != sha256((served / name).read_bytes()):
            faults.append(f"{name} differs from main of the frontend repository")
    return report("website files as in main", faults)


def prepare(package: Path, work: Path, before: str) -> int:
    (work / "expected").mkdir(parents=True, exist_ok=True)
    old = work / "expected/SZDKLA-before.xml"
    shown = subprocess.run(["git", "-C", str(ROOT), "show", f"{before}:{HOLDING}"], capture_output=True, check=True)
    old.write_bytes(shown.stdout)
    with ThreadPoolExecutor() as pool:
        rdf, rdf_before = pool.map(build_rdf, [package / TEI_FILE, old], ["delivered", "before"], [work, work])
    revision = subprocess.run(
        ["git", "-C", str(FRONTEND), "log", "-1", "--format=%h", "main", "--", "szd-TORDF.xsl"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    expected = {
        "tei": sha256((package / TEI_FILE).read_bytes()),
        "teiBefore": sha256(old.read_bytes()),
        "before": before,
        "ontology": sha256((package / ONTOLOGY_FILE).read_bytes()),
        "rdf": rdf.relative_to(work).as_posix(),
        "rdfBefore": rdf_before.relative_to(work).as_posix(),
        "stylesheet": revision,
        "statements": statements(rdf).total(),
        "publications": len(re.findall(rb"<szd:Manifestation[ >]", rdf.read_bytes())),
        "entriesWithoutPublication": len(re.findall(rb'rdf:about="[^"]*#src-wiki-', rdf.read_bytes())),
    }
    (work / "expected/expected.json").write_text(json.dumps(expected, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(expected, indent=2))
    return 0


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("step", choices=["prepare", "compare"])
    parser.add_argument("--package", type=Path, required=True, help="the folder that was ingested")
    parser.add_argument("--work", type=Path, required=True, help="a folder outside the repository")
    parser.add_argument("--before", help="commit whose Klawiter file was in production before the ingest")
    parser.add_argument("--part", choices=list(SERVED), action="append", help="default: all parts")
    parser.add_argument("--fetch", action="store_true", help="ask GAMS for the files not yet saved")
    parser.add_argument("--served", type=Path, help="folder of the saved files, default <work>/served")
    args = parser.parse_args()
    if args.work.resolve().is_relative_to(ROOT):
        sys.exit(f"{args.work} lies inside the repository")
    if args.step == "prepare":
        if not args.before:
            sys.exit("prepare needs --before")
        return prepare(args.package.resolve(), args.work.resolve(), args.before)

    served = (args.served or args.work / "served").resolve()
    good = True
    for part in args.part or SERVED:
        if failed := saved(part, served, args.fetch):
            good = report(f"{part} not compared", failed) and good
            continue
        if part == "klawiter":
            good = compare_klawiter(served, args.package.resolve(), args.work.resolve()) and good
        elif part == "ontology":
            good = compare_ontology(served, args.package.resolve()) and good
        else:
            good = compare_website(served) and good
    return 0 if good else 1


if __name__ == "__main__":
    raise SystemExit(main())

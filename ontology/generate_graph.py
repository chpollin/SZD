"""Writes docs/ontology/szd-graph.json, the data of the ontology graph (visualize.html).

Nodes are the classes of szd-ontology.ttl that are not deprecated, edges their
subclass axioms and the links between them. The colour of a class follows the
section it stands in. Sections are the headings of the Turtle file, and
graph-config.json holds their names, colours and introductions, which
generate_docs.py reads as well.

Regime: flat script pipeline (rdflib only).

Usage:
    python ontology/generate_graph.py
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from rdflib import OWL, RDF, RDFS, BNode, Graph, Literal, Namespace, URIRef
from rdflib.collection import Collection
from rdflib.namespace import DCTERMS

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HERE = Path(__file__).parent
ONTOLOGY_FILE = HERE / "szd-ontology.ttl"
CONFIG_FILE = HERE / "graph-config.json"
OUTPUT_FILE = HERE.parent / "docs" / "ontology" / "szd-graph.json"
ONTOLOGY_IRI = URIRef("https://gams.uni-graz.at/o:szd.ontology")
SZDO = Namespace("https://gams.uni-graz.at/o:szd.ontology#")


def local_name(uri: object) -> str:
    return re.split(r"[#/]", str(uri))[-1]


def is_own(uri: object) -> bool:
    return isinstance(uri, URIRef) and uri.startswith(SZDO)


def is_deprecated(g: Graph, uri: object) -> bool:
    return (uri, OWL.deprecated, Literal(True)) in g


def by_language(g: Graph, uri: object, predicate: URIRef) -> dict[str, str]:
    return {o.language: str(o) for o in g.objects(uri, predicate) if getattr(o, "language", None)}


def union_members(g: Graph, node: object) -> list[object]:
    """Members of an owl:unionOf blank node, or the node itself."""
    if isinstance(node, BNode):
        union = g.value(node, OWL.unionOf)
        return list(Collection(g, union)) if union else []
    return [node]


def read_sections() -> list[dict]:
    """The sections of graph-config.json, each with the terms below its heading, in the order of the Turtle file."""
    sections = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))["sections"]
    by_heading = {s["heading"]: {**s, "terms": []} for s in sections}
    current = None
    for line in ONTOLOGY_FILE.read_text(encoding="utf-8").splitlines():
        if line.startswith("# "):
            current = by_heading.get(line[2:].strip())
        elif match := re.match(r"szdo:([\w-]+)\s*$", line):
            if current is None:
                raise SystemExit(f"szdo:{match[1]} stands under no heading of {CONFIG_FILE.name}")
            current["terms"].append(match[1])
    empty = [h for h, s in by_heading.items() if not s["terms"]]
    if empty:
        raise SystemExit(f"No terms below {empty} in {ONTOLOGY_FILE.name}")
    return list(by_heading.values())


def collect_nodes(g: Graph, section_of: dict[str, dict]) -> list[dict]:
    domains = [
        c
        for kind in (OWL.ObjectProperty, OWL.DatatypeProperty)
        for p in g.subjects(RDF.type, kind)
        if not is_deprecated(g, p)
        for d in g.objects(p, RDFS.domain)
        for c in union_members(g, d)
    ]
    nodes = []
    for cls in sorted(c for c in g.subjects(RDF.type, OWL.Class) if is_own(c) and not is_deprecated(g, c)):
        name = local_name(cls)
        labels, comments = by_language(g, cls, RDFS.label), by_language(g, cls, RDFS.comment)
        nodes.append(
            {
                "id": name,
                "uri": str(cls),
                "label_de": labels["de"],
                "label_en": labels["en"],
                "comment_de": comments["de"],
                "comment_en": comments["en"],
                "layer": section_of[name]["id"],
                "color": section_of[name]["color"],
                "properties": domains.count(cls),
            }
        )
    return nodes


def collect_edges(g: Graph, nodes: list[dict]) -> list[dict]:
    known = {URIRef(n["uri"]): n for n in nodes}
    edges = [
        {
            "source": known[c]["id"],
            "target": known[p]["id"],
            "type": "subClassOf",
            "label": "subClassOf",
            "color": "#999",
        }
        for c in known
        for p in sorted(g.objects(c, RDFS.subClassOf))
        if p in known
    ]
    for prop in sorted(p for p in g.subjects(RDF.type, OWL.ObjectProperty) if is_own(p) and not is_deprecated(g, p)):
        ends = [
            [c for node in g.objects(prop, side) for c in union_members(g, node) if c in known]
            for side in (RDFS.domain, RDFS.range)
        ]
        for d in ends[0]:
            for r in ends[1]:
                edges.append(
                    {
                        "source": known[d]["id"],
                        "target": known[r]["id"],
                        "type": "property",
                        "label": local_name(prop),
                        "label_de": by_language(g, prop, RDFS.label)["de"],
                        "color": known[d]["color"],
                    }
                )
    return edges


def main() -> None:
    g = Graph().parse(ONTOLOGY_FILE, format="turtle")
    sections = read_sections()
    nodes = collect_nodes(g, {t: s for s in sections for t in s["terms"]})
    edges = collect_edges(g, nodes)
    shown = [s for s in sections if any(n["layer"] == s["id"] for n in nodes)]
    titles = by_language(g, ONTOLOGY_IRI, DCTERMS.title)
    data = {
        "nodes": nodes,
        "edges": edges,
        "layers": {s["id"]: s["label"] for s in shown},
        "layersEn": {s["id"]: s["heading"] for s in shown},
        "layerColors": {s["id"]: s["color"] for s in shown},
        "meta": {
            "title": titles["en"],
            "titles": titles,
            "version": str(g.value(ONTOLOGY_IRI, OWL.versionInfo)),
            "nodeCount": len(nodes),
            "edgeCount": len(edges),
        },
    }
    OUTPUT_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{len(nodes)} nodes, {len(edges)} edges -> {OUTPUT_FILE}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Write szd-ontology.ttl as the RDF/XML file that is ingested as o:szd.ontology.

GAMS serves the datastream ONTOLOGY of that object as RDF/XML and its page as a list of the
elements with rdf:about. The file holds the same triples as the Turtle file, plus the three Dublin
Core statements of the version served before, among them the PID. The run fails when a triple is lost.

Usage:
    python ontology/build_gams_xml.py <output file>
"""

from __future__ import annotations

import io
import sys
import warnings
from pathlib import Path

from lxml import etree
from rdflib import Graph, Literal, URIRef
from rdflib.compare import isomorphic
from rdflib.namespace import DC

SOURCE = Path(__file__).resolve().parent / "szd-ontology.ttl"
ONTOLOGY = "https://gams.uni-graz.at/o:szd.ontology"
RDF = "{http://www.w3.org/1999/02/22-rdf-syntax-ns#}"


def build() -> bytes:
    graph = Graph()
    graph.parse(SOURCE, format="turtle")
    graph.bind("dc", DC)
    subject = URIRef(ONTOLOGY)
    graph.add((subject, DC.identifier, Literal("gams/o:szd.ontology")))
    graph.add((subject, DC.title, Literal("Nachlass-Ontologie von Stefan Zweig Digital")))
    graph.add((subject, DC.rights, Literal("https://creativecommons.org/licenses/by/4.0/")))
    with warnings.catch_warnings():
        # rdflib warns that it leaves out the type rdf:List, which the collection form implies.
        warnings.simplefilter("ignore", UserWarning)
        raw = graph.serialize(format="pretty-xml", encoding="utf-8", max_depth=1)
    parsed = etree.fromstring(raw, etree.XMLParser(remove_blank_text=True))
    # rdflib declares the namespaces in changing order.
    root = etree.Element(parsed.tag, nsmap=dict(sorted(parsed.nsmap.items())))
    root.extend(parsed)
    # Blank nodes stand where they are used, so their random names can go.
    used = root.xpath("//@rdf:nodeID", namespaces={"rdf": RDF[1:-1]})
    for element in root.iter():
        if used.count(element.get(f"{RDF}nodeID")) == 1:
            del element.attrib[f"{RDF}nodeID"]
    for element in root:
        element[:] = sorted(element, key=lambda child: (child.tag, etree.tostring(child)))
    root[:] = sorted(
        root,
        key=lambda e: (e.get(f"{RDF}about") != ONTOLOGY, e.get(f"{RDF}about") or "", etree.tostring(e)),
    )
    data = etree.tostring(root, encoding="UTF-8", xml_declaration=True, pretty_print=True)
    if not isomorphic(graph, Graph().parse(io.BytesIO(data), format="xml")):
        sys.exit("The RDF/XML does not hold the triples of the Turtle file.")
    return data


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    Path(sys.argv[1]).write_bytes(build())
    print(f"wrote {sys.argv[1]}")

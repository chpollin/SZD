"""Writes the documentation site of the ontology from its Turtle source.

- docs/ontology/index.html        all terms of szd-ontology.ttl by section
- docs/ontology/szd-graph.json    data of visualize.html, by generate_graph.py
- docs/ontology/                  copies for download (Turtle, JSON-LD, query)

Title, version, licence and definitions come from the Turtle file, section
names and introductions from graph-config.json. search-terms.txt names the
terms the search data in GAMS use, so the page can say which terms have data;
check_search_data.py writes it. The rules for assertions quote the messages of
assertion-shapes.ttl, and a rule whose message is gone there stops the build.

Regime: flat script pipeline. The page shares ../css/szd-ontology.css and the
static ontology-pages.css, loads nothing from other servers and works without
JavaScript except for the DE/EN toggle (without it the German text is shown).

Usage:
    python ontology/generate_docs.py
"""

from __future__ import annotations

import json
import re
import shutil
import sys
from html import escape

import generate_graph
from generate_graph import (
    HERE,
    ONTOLOGY_FILE,
    ONTOLOGY_IRI,
    SZDO,
    by_language,
    is_deprecated,
    is_own,
    local_name,
    read_sections,
    union_members,
)
from rdflib import OWL, RDF, RDFS, BNode, Graph, URIRef
from rdflib.compare import to_canonical_graph
from rdflib.namespace import DCTERMS, SKOS

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

OUT_DIR = HERE.parent / "docs" / "ontology"
PROJECTION_QUERY = HERE / "materialise-confirmed.rq"
ASSERTION_SHAPES = HERE / "assertion-shapes.ttl"
SEARCH_TERMS = HERE / "search-terms.txt"
BASE_URL = "https://chpollin.github.io/SZD/ontology/"
REPO_URL = "https://github.com/chpollin/SZD"
MIGRATION_URL = f"{REPO_URL}/blob/master/ontology/migration-v3.csv"

# Namespace: (prefix, badge text, badge class); terms without badge are shown as code only.
VOCABULARIES = {
    "https://www.ica.org/standards/RiC/ontology#": ("rico", "RiC-O", "badge-rico"),
    "http://iflastandards.info/ns/lrm/lrmer/": ("lrm", "LRM", "badge-lrm"),
    "http://www.cidoc-crm.org/cidoc-crm/": ("crm", "CRM", "badge-crm"),
    str(SKOS): ("skos", "SKOS", "badge-skos"),
    "http://xmlns.com/foaf/0.1/": ("foaf", "FOAF", "badge-foaf"),
    "https://schema.org/": ("schema", "Schema", "badge-schema"),
    str(DCTERMS): ("dcterms", "DC", "badge-dc"),
    "http://www.w3.org/ns/prov#": ("prov", "PROV-O", "badge-prov"),
    "https://chpollin.github.io/findbuch#": ("findbuch", "Findbuch", "badge-findbuch"),
}
PLAIN = {
    "http://www.w3.org/2000/01/rdf-schema#": "rdfs",
    "http://www.w3.org/2002/07/owl#": "owl",
    "http://www.w3.org/2001/XMLSchema#": "xsd",
}
LRM_NAMES = {
    "E2": "Work", "E3": "Expression", "E4": "Manifestation", "E5": "Item",
    "R2": "is realised through", "R3": "is embodied in", "R4": "is exemplified by",
    "R7": "was created by", "R18": "has part", "R22": "is transformation of",
    "R24": "is derivation of", "R27i": "is reproduction of",
}  # fmt: skip
KINDS = {
    OWL.Class: ("Klasse", "Class"),
    OWL.ObjectProperty: ("Verknüpfung", "Link (object property)"),
    OWL.DatatypeProperty: ("Textangabe", "Text (datatype property)"),
    OWL.AnnotationProperty: ("Vermerk", "Note (annotation property)"),
    SKOS.ConceptScheme: ("Werteliste", "List of values"),
}
# Rows of a card: German and English name, predicate, whether it is read backwards.
ROWS = (
    ("Unterklasse von", "Subclass of", RDFS.subClassOf, False),
    ("Genauer als", "Narrower than", RDFS.subPropertyOf, False),
    ("Steht bei", "Stands at", RDFS.domain, False),
    ("Zeigt auf", "Points to", RDFS.range, False),
    ("Umkehrung von", "Inverse of", OWL.inverseOf, False),
    ("Gleichbedeutend mit", "Equivalent to", OWL.equivalentClass, False),
    ("Gleichbedeutend mit", "Equivalent to", OWL.equivalentProperty, False),
    ("Heute", "Now", DCTERMS.isReplacedBy, False),
    ("Siehe auch", "See also", RDFS.seeAlso, False),
    ("Umfasst", "Includes", RDFS.subClassOf, True),
    ("Umfasst", "Includes", RDFS.subPropertyOf, True),
)
# German rule, English rule, message of assertion-shapes.ttl that enforces it.
RULES = (
    ("Eine Person bestätigt eine Aussage, indem sie sie prüft und den vorgeschlagenen Wert stützt.",
     "A person confirms an assertion by reviewing it and supporting the proposed value.",
     "Status confirmed requires a review by a person with verdict supports."),
    ("Verwerfen kann nur eine Person.",
     "Only a person can reject.",
     "Status rejected requires a review by a person with verdict rejects."),
    ("Urteilt eine andere Person gegenteilig, ist die Aussage weder bestätigt noch verworfen. Das gilt auch für eine Bestätigung durch ein Regelprogramm.",
     "Where another person judges the opposite, the assertion is neither confirmed nor rejected. This also holds for a confirmation by a rule program.",
     "Status confirmed, confirmedByRule or rejected contradicts a review by a person with the opposite verdict."),
    ("Ein Regelprogramm darf ohne Prüfung des Einzelfalls bestätigen, wenn eine Person es an den echten Daten validiert hat. Ein LLM-Agent schlägt vor und prüft, bestätigt aber nichts.",
     "A rule program may confirm without a review of the single case where a person has validated it on the real data. An LLM agent proposes and reviews but confirms nothing.",
     "Status confirmedByRule requires generation by a run of a rule program that a person validated, and of no other agent."),
    ("Eine Lücke nennt genau eine Art des Nichtwissens.",
     "A gap names exactly one kind of not-knowing.",
     "A gap has exactly one kind of not-knowing from szdo:GapKindScheme."),
    ("Freigegeben wird nur, was bestätigt ist, und nur durch eine Person.",
     "Only what is confirmed is released, and only by a person.",
     "Only a confirmed assertion is released."),
)  # fmt: skip


def bi(de: str, en: str) -> str:
    """German and English text as a toggled pair; both arguments are trusted HTML."""
    return f'<span class="de-only" lang="de">{de}</span><span class="en-only" lang="en">{en}</span>'


def both(g: Graph, uri: object, *predicates: URIRef) -> tuple[str, str]:
    """Escaped German and English value of the first predicate that has them."""
    for predicate in predicates:
        values = by_language(g, uri, predicate)
        if values:
            return escape(values["de"]), escape(values["en"])
    raise SystemExit(f"{uri} lacks a German and English text")


def name_of(g: Graph, uri: object) -> tuple[str, str]:
    return both(g, uri, RDFS.label, SKOS.prefLabel)


def link_terms(text: str, own: frozenset[str]) -> str:
    """Turn a szdo: name inside a definition into a link."""
    return re.sub(
        r"szdo:([\w-]+)",
        lambda m: f'<a href="#{m[1]}"><code>{m[0]}</code></a>' if m[1] in own else f"<code>{m[0]}</code>",
        text,
    )


def term_link(g: Graph, uri: URIRef) -> str:
    name = escape(local_name(uri))
    if is_own(uri):
        de, en = name_of(g, uri)
        return f'<a href="#{name}">{bi(de, en)}</a> <code>{name}</code>'
    for ns, (prefix, badge, css) in VOCABULARIES.items():
        if uri.startswith(ns):
            gloss = f' <span class="gloss">({LRM_NAMES[name]})</span>' if prefix == "lrm" and name in LRM_NAMES else ""
            return (
                f'<a href="{escape(uri)}" target="_blank" rel="noopener"><code>{prefix}:{name}</code></a>{gloss} '
                f'<span class="badge {css}">{badge}</span>'
            )
    for ns, prefix in PLAIN.items():
        if uri.startswith(ns):
            return f"<code>{prefix}:{name}</code>"
    return f'<a href="{escape(uri)}" target="_blank" rel="noopener"><code>{name}</code></a>'


def card_rows(g: Graph, uri: URIRef) -> str:
    html = ""
    for de, en, predicate, backwards in ROWS:
        found = g.subjects(predicate, uri) if backwards else g.objects(uri, predicate)
        links = []
        for node in found:
            members = [
                m for m in union_members(g, node) if not (isinstance(m, BNode) or m in (OWL.Thing, RDFS.Literal))
            ]
            if backwards and is_deprecated(g, node):
                continue
            links.append(f" {bi('oder', 'or')} ".join(term_link(g, m) for m in members))
        links = sorted(x for x in links if x)
        if links:
            html += f"    <tr><th>{bi(de, en)}</th><td>{', '.join(links)}</td></tr>\n"
    return html


def value_rows(g: Graph, scheme: URIRef) -> str:
    """The concepts of a list of values as rows that carry anchors."""
    html = ""
    for concept in g.subjects(SKOS.inScheme, scheme):
        name = escape(local_name(concept))
        html += (
            f'    <tr id="{name}"><td><code>{name}</code></td><td>{bi(*name_of(g, concept))}</td>'
            f"<td>{bi(*both(g, concept, SKOS.definition))}</td></tr>\n"
        )
    return html


def card(g: Graph, uri: URIRef, own: frozenset[str], searched: set[str]) -> str:
    name = local_name(uri)
    kind = next(k for k in KINDS if (uri, RDF.type, k) in g)
    old = is_deprecated(g, uri)
    used = (
        f' <span class="badge badge-used">{bi("in den Suchdaten", "in the search data")}</span>'
        if name in searched
        else ""
    )
    de, en = (link_terms(t, own) for t in both(g, uri, RDFS.comment, SKOS.definition))
    html = (
        f'<div class="entity-card{" is-deprecated" if old else ""}" id="{escape(name)}">\n'
        f'  <h3 class="entity-title">{bi(*name_of(g, uri))}</h3>\n'
        f'  <div class="entity-uri"><code>szdo:{escape(name)}</code> {bi(*KINDS[kind])}{used}</div>\n'
        f'  <div class="entity-comment">{bi(de, en)}</div>\n'
    )
    rows = value_rows(g, uri) if kind == SKOS.ConceptScheme else card_rows(g, uri)
    if rows:
        css = "prop-table grid concept-table" if kind == SKOS.ConceptScheme else "prop-table"
        html += f'  <table class="{css}">\n{rows}  </table>\n'
    return html + "</div>\n"


def overview() -> str:
    paragraphs = [
        bi(
            "Hier sind die Begriffe definiert, mit denen die Daten von Stefan Zweig Digital den Nachlass beschreiben. Unter jeder Bezeichnung steht der Name, den der Begriff in den Daten hat. Das Kennzeichen „in den Suchdaten“ steht bei Begriffen, die die Suche auf der Website heute verwendet. Die übrigen sind für genauere Beschreibungen vorgesehen oder stammen aus Version 1.0.",
            "This page defines the terms with which the data of Stefan Zweig Digital describe the estate. Below each term stands the name it has in the data. The mark “in the search data” stands at terms the search on the website uses today. The others are meant for more precise descriptions or come from version 1.0.",
        ),
        bi(
            f"Die Begriffe sind mit Standards verknüpft, für Archivgut mit Records in Contexts (RiC-O), für Werke und Ausgaben mit dem IFLA Library Reference Model (LRM), für Ereignisse mit CIDOC CRM und für Aussagen mit PROV-O. Eine <a href='{MIGRATION_URL}'>Tabelle</a> zeigt, was aus den Begriffen früherer Versionen geworden ist.",
            f"The terms are linked to standards, to Records in Contexts (RiC-O) for archival material, the IFLA Library Reference Model (LRM) for works and editions, CIDOC CRM for events and PROV-O for assertions. A <a href='{MIGRATION_URL}'>table</a> shows what became of the terms of earlier versions.",
        ),
    ]
    return '<div id="overview">\n' + "".join(f"  <p>{p}</p>\n" for p in paragraphs) + "</div>\n"


def rules(shapes: Graph) -> str:
    messages = {str(o) for o in shapes.objects(None, URIRef("http://www.w3.org/ns/shacl#message"))}
    gone = [m for _, _, m in RULES if m not in messages]
    if gone:
        raise SystemExit(f"{ASSERTION_SHAPES.name} no longer has the messages {gone}")
    items = "".join(f"    <li>{bi(de, en)}</li>\n" for de, en, _ in RULES)
    return f"""<section class="onto-section" id="rules">
  <h3>{bi("Wer eine Aussage bestätigen darf", "Who may confirm an assertion")}</h3>
  <ul>
{items}  </ul>
  <p class="note">{
        bi(
            "Diese Regeln werden automatisch geprüft. Nur bestätigte Aussagen gelangen als gewöhnliche Angaben in die Daten, mit der Abfrage <a href='materialise-confirmed.rq'>materialise-confirmed.rq</a>.",
            "These rules are checked automatically. Only confirmed assertions enter the data as plain statements, by means of the query <a href='materialise-confirmed.rq'>materialise-confirmed.rq</a>.",
        )
    }</p>
</section>
"""


def sidebar(g: Graph, sections: list[dict]) -> str:
    html = (
        f'<nav class="onto-sidebar" aria-label="Navigation">\n  <a href="#overview">{bi("Überblick", "Overview")}</a>\n'
    )
    for s in sections:
        terms = [URIRef(SZDO + t) for t in s["terms"]]
        links = "".join(
            f'    <a href="#{escape(local_name(t))}">{bi(*name_of(g, t))}</a>\n'
            for t in terms
            if (t, RDF.type, SKOS.Concept) not in g
        )
        html += (
            f"  <details><summary>{bi(escape(s['label']), escape(s['heading']))}</summary>\n"
            f'    <a href="#section-{s["id"]}">{bi("Zum Abschnitt", "Go to section")}</a>\n{links}  </details>\n'
        )
    downloads = (
        ("szd-ontology.ttl", "Turtle"),
        ("szd-ontology.jsonld", "JSON-LD"),
        ("materialise-confirmed.rq", "SPARQL"),
    )
    html += '  <div class="download-links">\n    <h3>Downloads</h3>\n'
    html += "".join(f'    <a href="{f}">{f} ({kind})</a>\n' for f, kind in downloads)
    return html + "  </div>\n</nav>\n"


def in_fixed_order(node: object) -> object:
    """JSON-LD with its unordered value lists sorted, so that an unchanged ontology gives an unchanged file."""
    if isinstance(node, dict):
        # The order inside @list carries meaning and stays.
        return {key: value if key == "@list" else in_fixed_order(value) for key, value in node.items()}
    if isinstance(node, list):
        return sorted((in_fixed_order(item) for item in node), key=lambda item: json.dumps(item, sort_keys=True))
    return node


def json_ld(g: Graph, version: str) -> str:
    def values(p: URIRef) -> list[dict[str, str]]:
        return [{"@language": lang, "@value": text} for lang, text in sorted(by_language(g, ONTOLOGY_IRI, p).items())]

    data = {
        "@context": "https://schema.org",
        "@type": "DefinedTermSet",
        "name": values(DCTERMS.title),
        "description": values(DCTERMS.description),
        "url": BASE_URL,
        "identifier": str(ONTOLOGY_IRI),
        "version": version,
        "license": str(g.value(ONTOLOGY_IRI, DCTERMS.license)),
        "creator": str(g.value(ONTOLOGY_IRI, DCTERMS.creator)),
        "dateModified": str(g.value(ONTOLOGY_IRI, DCTERMS.modified)),
    }
    return json.dumps(data, ensure_ascii=False, indent=2).replace("</", "<\\/")


TOGGLE_JS = """(function () {
  var KEY = 'szd-onto-lang';
  var body = document.body;
  var buttons = document.querySelectorAll('.lang-toggle [data-lang]');
  function apply(lang) {
    body.classList.remove('lang-de', 'lang-en');
    body.classList.add('lang-' + lang);
    document.documentElement.lang = lang;
    document.title = body.getAttribute('data-title-' + lang) || document.title;
    buttons.forEach(function (b) {
      var on = b.getAttribute('data-lang') === lang;
      b.classList.toggle('active', on);
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
    });
  }
  var wanted = new URLSearchParams(location.search).get('lang');
  try { wanted = wanted || localStorage.getItem(KEY); } catch (e) { /* storage may be blocked */ }
  if (wanted === 'de' || wanted === 'en') { apply(wanted); }
  buttons.forEach(function (btn) {
    btn.addEventListener('click', function () {
      var lang = this.getAttribute('data-lang');
      apply(lang);
      try { localStorage.setItem(KEY, lang); } catch (e) { /* storage may be blocked */ }
    });
  });
})();"""


def build_page(g: Graph, sections: list[dict], searched: set[str], shapes: Graph) -> str:
    version = str(g.value(ONTOLOGY_IRI, OWL.versionInfo))
    title_de, title_en = both(g, ONTOLOGY_IRI, DCTERMS.title)
    description, _ = both(g, ONTOLOGY_IRI, DCTERMS.description)
    own = frozenset(t for s in sections for t in s["terms"])
    unknown = searched - own
    if unknown:
        raise SystemExit(f"{SEARCH_TERMS.name} names terms the ontology lacks: {sorted(unknown)}")
    body = ""
    for s in sections:
        body += f'  <h2 id="section-{s["id"]}">{bi(escape(s["label"]), escape(s["heading"]))}</h2>\n'
        body += f"  <p>{bi(escape(s['intro_de']), escape(s['intro_en']))}</p>\n"
        body += rules(shapes) if s["id"] == "assertions" else ""
        terms = [URIRef(SZDO + t) for t in s["terms"]]
        body += "".join(card(g, t, own, searched) for t in terms if (t, RDF.type, SKOS.Concept) not in g)
    return f'''<!DOCTYPE html>
<html lang="de">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title_de} ({version})</title>
  <meta name="description" content="{description}">
  <link rel="alternate" type="text/turtle" href="{ONTOLOGY_FILE.name}">
  <link rel="stylesheet" href="../css/szd-ontology.css">
  <link rel="stylesheet" href="ontology-pages.css">
  <script type="application/ld+json">
{json_ld(g, version)}
  </script>
</head>
<body class="lang-de" data-title-de="{title_de} ({version})" data-title-en="{title_en} ({version})">
  <a class="skip-link" href="#main">{bi("Zum Inhalt", "Skip to content")}</a>
  <header class="site-header">
    <div class="header-inner">
      <a href="../" class="header-brand">
        <img src="../img/SZlogo.png" alt="SZD Logo" class="header-logo">
        <span class="header-title">Stefan Zweig Digital</span>
      </a>
      <nav class="header-nav" aria-label="Site">
        <a href="../project/">{bi("Projekt", "Project")}</a>
        <a href="./" aria-current="page">{bi("Ontologie", "Ontology")}</a>
        <a href="../downloads/">Downloads</a>
        <a href="https://stefanzweig.digital" target="_blank" rel="noopener">Website</a>
        <a href="{REPO_URL}" target="_blank" rel="noopener">GitHub</a>
        <div class="lang-toggle" role="group" aria-label="Language selection">
          <button type="button" data-lang="de" class="active" aria-pressed="true" aria-label="Deutsch">DE</button>
          <button type="button" data-lang="en" aria-pressed="false" aria-label="English">EN</button>
        </div>
      </nav>
    </div>
  </header>

  <div class="onto-layout">
{sidebar(g, sections)}
<main class="onto-content" id="main">
  <h1>{bi(title_de, title_en)}</h1>
  <div class="onto-version"><span>Version {version}</span><span>{bi("Adresse", "Address")} <code>{SZDO}</code></span><span>{bi("Geändert", "Modified")} {g.value(ONTOLOGY_IRI, DCTERMS.modified)}</span><span>{bi("Lizenz", "Licence")} <a href="{g.value(ONTOLOGY_IRI, DCTERMS.license)}" target="_blank" rel="noopener">CC BY 4.0</a></span><span><a href="visualize.html">{bi("Als Graph ansehen", "View as a graph")}</a></span></div>
{overview()}{body}</main>
  </div>

  <footer class="site-footer">
    <div class="footer-inner">
      <p>&copy; 2026 Stefan Zweig Digital | <a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener">CC BY 4.0</a> | {bi("Erzeugt aus", "Generated from")} <a href="{ONTOLOGY_FILE.name}">{ONTOLOGY_FILE.name}</a></p>
    </div>
  </footer>
  <script>
{TOGGLE_JS}
  </script>
</body>
</html>
'''


def main() -> None:
    g = Graph().parse(ONTOLOGY_FILE, format="turtle")
    shapes = Graph().parse(ASSERTION_SHAPES, format="turtle")
    searched = {
        line for line in SEARCH_TERMS.read_text(encoding="utf-8").split("\n") if line and not line.startswith("#")
    }
    (OUT_DIR / "index.html").write_text(build_page(g, read_sections(), searched, shapes), encoding="utf-8")
    for source in (ONTOLOGY_FILE, PROJECTION_QUERY):
        shutil.copy2(source, OUT_DIR / source.name)
    (OUT_DIR / "szd-ontology.jsonld").write_text(
        json.dumps(
            in_fixed_order(json.loads(to_canonical_graph(g).serialize(format="json-ld"))),
            ensure_ascii=False,
            indent=2,
            sort_keys=True,
        ),
        encoding="utf-8",
    )
    generate_graph.main()
    print(f"Documentation -> {OUT_DIR}")


if __name__ == "__main__":
    main()

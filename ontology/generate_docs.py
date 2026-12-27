"""
SZDO Ontology Documentation Generator
======================================

Generates the static documentation site of the three ontology files from their
Turtle sources, with rdflib only:

- index.html               Stefan Zweig Digital Estate Ontology (szd-ontology.ttl)
- nachlass-ontology.html   Nachlass Ontology, the RiC-O extension (nachlass-ontology.ttl)
- grounds.html             assertion layer, layer B (grounds.ttl and
                           materialise-confirmed.rq)

Titles, versions, licence and descriptions are read from each ontology header,
class sections of the SZDO page from graph-config.json. Prose, the extension
profile and the acceptance rules follow knowledge/ontology.md and
knowledge/RICO-EXTENSION-PROPOSAL.md. Every statement about the assertion
layer that the Turtle files can show is checked against them while building
(see _check_rules), so a changed file fails the build instead of leaving stale
prose.

Regime: flat script pipeline. The pages share ../css/szd-ontology.css and the
static ontology-pages.css, carry no runtime CDN and work without JavaScript
except for the DE/EN toggle (without it the German text is shown).

Usage:
    python ontology/generate_docs.py
"""

import json
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass
from html import escape
from pathlib import Path

from generate_graph import load_config, local_name
from rdflib import OWL, RDF, RDFS, BNode, Graph, Namespace, URIRef
from rdflib.collection import Collection
from rdflib.namespace import DCTERMS, SKOS

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

# ---------------------------------------------------------------------------
# Paths and namespaces
# ---------------------------------------------------------------------------
ONTOLOGY_DIR = Path(__file__).parent
PROJECT_ROOT = ONTOLOGY_DIR.parent
DOCS_DIR = PROJECT_ROOT / "docs"
ONTO_DOCS_DIR = DOCS_DIR / "ontology"
PROJECTION_QUERY = ONTOLOGY_DIR / "materialise-confirmed.rq"
ASSERTION_SHAPES = ONTOLOGY_DIR / "grounds-shapes.ttl"
PAGES_CSS = ONTO_DOCS_DIR / "ontology-pages.css"
BASE_URL = "https://chpollin.github.io/SZD/ontology/"
REPO_URL = "https://github.com/chpollin/SZD"

RICO = Namespace("https://www.ica.org/standards/RiC/ontology#")
LRM = Namespace("http://iflastandards.info/ns/lrm/lrmer/")
CRM = Namespace("http://www.cidoc-crm.org/cidoc-crm/")
SCHEMA = Namespace("https://schema.org/")
FOAF = Namespace("http://xmlns.com/foaf/0.1/")
PROV = Namespace("http://www.w3.org/ns/prov#")
FINDBUCH = Namespace("https://chpollin.github.io/findbuch#")

BADGE_MAP = {
    str(RICO): ("rico", "RiC-O", "badge-rico"),
    str(LRM): ("lrm", "LRM", "badge-lrm"),
    str(CRM): ("crm", "CRM", "badge-crm"),
    str(SKOS): ("skos", "SKOS", "badge-skos"),
    str(FOAF): ("foaf", "FOAF", "badge-foaf"),
    str(SCHEMA): ("schema", "Schema", "badge-schema"),
    str(DCTERMS): ("dcterms", "DC", "badge-dc"),
    "http://purl.org/dc/elements/1.1/": ("dc", "DC", "badge-dc"),
    str(PROV): ("prov", "PROV-O", "badge-prov"),
    str(FINDBUCH): ("findbuch", "Findbuch", "badge-findbuch"),
}

WELLKNOWN_NS = {
    "http://www.w3.org/2000/01/rdf-schema#": "rdfs",
    "http://www.w3.org/2002/07/owl#": "owl",
    "http://www.w3.org/2001/XMLSchema#": "xsd",
    "http://www.w3.org/1999/02/22-rdf-syntax-ns#": "rdf",
}

# Short names of LRMer elements as the extension proposal gives them.
LRM_GLOSS = {
    "E2": "Work", "E3": "Expression", "E4": "Manifestation", "E5": "Item",
    "R2": "is realised through", "R4": "is exemplified by",
    "R5": "was created by", "R6": "was created by", "R7": "was created by",
    "R12i": "is subject of", "R18": "has part", "R22": "is transformation of",
    "R24": "is derivation of", "R27i": "is reproduction of",
}

DECLARED_TYPES = (
    OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty, OWL.AnnotationProperty,
    SKOS.ConceptScheme, SKOS.Concept,
)


@dataclass(frozen=True)
class PageSpec:
    key: str
    file: str
    ttl: Path
    ontology_iri: str
    namespace: str
    prefix: str
    short_de: str
    short_en: str
    blurb_de: str
    blurb_en: str


PAGES = (
    PageSpec(
        "szdo", "index.html", ONTOLOGY_DIR / "szd-ontology.ttl",
        "https://gams.uni-graz.at/o:szd.ontology", "https://gams.uni-graz.at/o:szd.ontology#", "szdo",
        "SZDO", "SZDO",
        "Stefan Zweig Digital, GAMS-Bezeichner und Klawiter",
        "Stefan Zweig Digital, GAMS identifiers and Klawiter",
    ),
    PageSpec(
        "nachlass", "nachlass-ontology.html", ONTOLOGY_DIR / "nachlass-ontology.ttl",
        "https://w3id.org/nachlass", "https://w3id.org/nachlass#", "nachlass",
        "Nachlass-Ontologie", "Nachlass Ontology",
        "RiC-O-Erweiterung für literarische Nachlässe",
        "RiC-O extension for literary estates",
    ),
    PageSpec(
        "assertion", "grounds.html", ONTOLOGY_DIR / "grounds.ttl",
        "https://w3id.org/grounds", "https://w3id.org/grounds#", "grounds",
        "Aussageschicht", "Assertion layer",
        "Aussagen mit Beleg, Status und Nichtwissen (Schicht B)",
        "Assertions with grounds, status and not-knowing (layer B)",
    ),
)
PAGE_BY_KEY = {p.key: p for p in PAGES}

# Vocabularies each page actually draws on, shown as the badge row under the title.
_ALL_BADGES = (("RiC-O", "badge-rico"), ("LRM", "badge-lrm"), ("CRM", "badge-crm"), ("SKOS", "badge-skos"),
               ("FOAF", "badge-foaf"), ("Schema.org", "badge-schema"), ("Dublin Core", "badge-dc"))
PAGE_BADGES = {
    "szdo": _ALL_BADGES,
    "nachlass": _ALL_BADGES,
    "assertion": (("PROV-O", "badge-prov"), ("SKOS", "badge-skos"), ("Findbuch", "badge-findbuch")),
}

DOWNLOADS = (
    ("szd-ontology.ttl", "SZDO, Turtle", "SZDO, Turtle"),
    ("szd-ontology.jsonld", "SZDO, JSON-LD", "SZDO, JSON-LD"),
    ("nachlass-ontology.ttl", "Nachlass-Ontologie, Turtle", "Nachlass Ontology, Turtle"),
    ("grounds.ttl", "Aussageschicht, Turtle", "Assertion layer, Turtle"),
    ("materialise-confirmed.rq", "Projektionsabfrage, SPARQL", "Projection query, SPARQL"),
)


@dataclass(frozen=True)
class Site:
    graphs: dict[str, Graph]
    declared: dict[str, frozenset[str]]


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------

def bi(de: str, en: str) -> str:
    """Return a German/English pair of spans; arguments are trusted HTML."""
    return f'<span class="de-only" lang="de">{de}</span><span class="en-only" lang="en">{en}</span>'


def localized(values: dict[str, str], cls_en: str = "") -> str:
    """Render {lang: text} as a toggled pair, falling back to the other language."""
    de, en, plain = values.get("de"), values.get("en"), values.get("")
    if not (de or en or plain):
        return ""
    de_text, de_lang = (de, "de") if de else ((en, "en") if en else (plain, ""))
    en_text, en_lang = (en, "en") if en else ((de, "de") if de else (plain, ""))
    de_attr = f' lang="{de_lang}"' if de_lang else ""
    en_attr = f' lang="{en_lang}"' if en_lang else ""
    return (f'<span class="de-only"{de_attr}>{escape(de_text)}</span>'
            f'<span class="en-only{cls_en}"{en_attr}>{escape(en_text)}</span>')


def lang_values(g: Graph, uri: object, *predicates: URIRef) -> dict[str, str]:
    """Collect {lang: text} over several predicates; values of one language are joined."""
    values: dict[str, list[str]] = {}
    for predicate in predicates:
        for obj in g.objects(uri, predicate):
            lang = getattr(obj, "language", None) or ""
            values.setdefault(lang, []).append(str(obj))
    return {lang: " ".join(parts) for lang, parts in values.items()}


def labels_of(g: Graph, uri: object) -> dict[str, str]:
    return lang_values(g, uri, RDFS.label, SKOS.prefLabel)


def comments_of(g: Graph, uri: object) -> dict[str, str]:
    return lang_values(g, uri, RDFS.comment, SKOS.definition)


def is_deprecated(g: Graph, uri: object) -> bool:
    return any(str(o).lower() == "true" for o in g.objects(uri, OWL.deprecated))


def union_members(g: Graph, node: object) -> list[object]:
    """Members of an owl:unionOf blank node, or the node itself."""
    if isinstance(node, BNode):
        for lst in g.objects(node, OWL.unionOf):
            return list(Collection(g, lst))
        return []
    return [node]


def term_link(site: Site, page: PageSpec, uri: object) -> str:
    """Link a term: internal anchor for the three ontologies, external link otherwise."""
    if isinstance(uri, BNode):
        return "<em>(blank node)</em>"
    s = str(uri)
    name = local_name(uri)
    for spec in PAGES:
        if s.startswith(spec.namespace) and name in site.declared[spec.key]:
            href = f"#{name}" if spec.key == page.key else f"{spec.file}#{name}"
            return f'<a href="{escape(href)}"><code>{spec.prefix}:{escape(name)}</code></a>'
    for ns_str, (prefix, badge, badge_cls) in BADGE_MAP.items():
        if s.startswith(ns_str):
            gloss = LRM_GLOSS.get(name) if ns_str == str(LRM) else None
            gloss_html = f' <span class="gloss">({escape(gloss)})</span>' if gloss else ""
            return (f'<a href="{escape(s)}" target="_blank" rel="noopener"><code>{prefix}:{escape(name)}</code></a>'
                    f'{gloss_html} <span class="badge {badge_cls}">{badge}</span>')
    for ns_str, prefix in WELLKNOWN_NS.items():
        if s.startswith(ns_str):
            return f"<code>{prefix}:{escape(name)}</code>"
    return f'<a href="{escape(s)}" target="_blank" rel="noopener"><code>{escape(name)}</code></a>'


def expr_link(site: Site, page: PageSpec, g: Graph, node: object) -> str:
    """Link a domain or range value; a union is rendered as 'A or B'."""
    members = union_members(g, node)
    parts = [term_link(site, page, m) for m in members]
    joiner = f" {bi('oder', 'or')} "
    return joiner.join(parts) if parts else "<em>(blank node)</em>"


def declared_in(g: Graph, spec: PageSpec) -> frozenset[str]:
    names = set()
    for rdf_type in DECLARED_TYPES:
        for s in g.subjects(RDF.type, rdf_type):
            if isinstance(s, URIRef) and str(s).startswith(spec.namespace):
                names.add(local_name(s))
    return frozenset(names)


def onto_terms(g: Graph, spec: PageSpec, rdf_type: URIRef) -> list[URIRef]:
    return sorted(
        (s for s in g.subjects(RDF.type, rdf_type) if isinstance(s, URIRef) and str(s).startswith(spec.namespace)),
        key=local_name,
    )


def meta_row(label_de: str, label_en: str, value: str) -> str:
    return f"    <tr><th>{bi(label_de, label_en)}</th><td>{value}</td></tr>\n"


def comma(parts: list[str]) -> str:
    return ", ".join(parts)


def read_header(g: Graph, spec: PageSpec) -> dict:
    """Read title, description, version and further header data of an ontology."""
    iri = URIRef(spec.ontology_iri)
    versions = list(g.objects(iri, OWL.versionInfo))
    if not versions:
        raise SystemExit(f"{spec.ttl.name}: no owl:versionInfo on <{spec.ontology_iri}>")
    return {
        "version": str(versions[0]),
        "title": lang_values(g, iri, DCTERMS.title),
        "description": lang_values(g, iri, DCTERMS.description),
        "license": str(next(iter(g.objects(iri, DCTERMS.license)), "")),
        "creator": str(next(iter(g.objects(iri, DCTERMS.creator)), "")),
        "modified": str(next(iter(g.objects(iri, DCTERMS.modified)), "")),
        "created": str(next(iter(g.objects(iri, DCTERMS.created)), "")),
        "comments": g.objects(iri, RDFS.comment),
    }


# ---------------------------------------------------------------------------
# Term cards
# ---------------------------------------------------------------------------

def _children(site: Site, page: PageSpec, uri: URIRef, predicate: URIRef) -> list[str]:
    links = []
    for g in site.graphs.values():
        for s in g.subjects(predicate, uri):
            if isinstance(s, URIRef):
                links.append((local_name(s), term_link(site, page, s)))
    return [html for _, html in sorted(links)]


def _badges(page: PageSpec, name: str, deprecated: bool) -> str:
    badges = ""
    if deprecated:
        badges += f' <span class="badge badge-deprecated">{bi("veraltet", "deprecated")}</span>'
    if page.key == "nachlass":
        pillar = PILLAR_OF_TERM.get(name)
        if pillar:
            badges += (f' <a class="badge badge-pillar" href="#pillars">{bi("Säule", "Pillar")} {pillar}</a>')
        if name in AUDIT_TERMS:
            badges += f' <a class="badge badge-audit" href="#audit-findings">{bi("Auditbefund", "audit finding")}</a>'
    return badges


def _card_head(page: PageSpec, g: Graph, uri: URIRef) -> str:
    name = local_name(uri)
    deprecated = is_deprecated(g, uri)
    css = "entity-card" + (" is-deprecated" if deprecated else "")
    html = f'<div class="{css}" id="{escape(name)}">\n'
    html += f'  <div class="entity-name">{page.prefix}:{escape(name)}{_badges(page, name, deprecated)}</div>\n'
    html += f'  <div class="entity-uri">{escape(str(uri))}</div>\n'
    labels = labels_of(g, uri)
    pills = []
    if "de" in labels:
        pills.append(f'<span class="label-de">DE: {escape(labels["de"])}</span>')
    if "en" in labels:
        pills.append(f'<span class="label-en">EN: {escape(labels["en"])}</span>')
    html += f'  <div class="entity-labels">{" ".join(pills)}</div>\n'
    comment = localized(comments_of(g, uri), " comment-en")
    if comment:
        html += f'  <div class="entity-comment">{comment}</div>\n'
    return html


def _meta_table(rows: list[tuple[str, str, str]]) -> str:
    if not rows:
        return ""
    html = '  <table class="prop-table">\n'
    for de, en, value in rows:
        html += meta_row(de, en, value)
    return html + "  </table>\n"


def _props_with_domain(site: Site, page: PageSpec, g: Graph, cls: URIRef) -> list[tuple[str, str, list[str]]]:
    result = []
    props = set(g.subjects(RDF.type, OWL.ObjectProperty)) | set(g.subjects(RDF.type, OWL.DatatypeProperty))
    props |= set(g.subjects(RDF.type, OWL.AnnotationProperty))
    for prop in props:
        if not isinstance(prop, URIRef) or is_deprecated(g, prop):
            continue
        if not any(cls in union_members(g, d) for d in g.objects(prop, RDFS.domain)):
            continue
        label = labels_of(g, prop)
        ranges = [expr_link(site, page, g, r) for r in g.objects(prop, RDFS.range)]
        result.append((local_name(prop), label.get("de") or label.get("en") or local_name(prop), ranges))
    return sorted(result)


def class_card(site: Site, page: PageSpec, g: Graph, cls: URIRef) -> str:
    html = _card_head(page, g, cls)
    rows = []
    parents = [term_link(site, page, p) for p in g.objects(cls, RDFS.subClassOf) if not isinstance(p, BNode)]
    if parents:
        rows.append(("Unterklasse von", "Subclass of", comma(parents)))
    for pred, de, en in ((OWL.equivalentClass, "Äquivalent zu", "Equivalent to"),
                         (OWL.disjointWith, "Disjunkt zu", "Disjoint with")):
        values = [term_link(site, page, o) for o in g.objects(cls, pred) if not isinstance(o, BNode)]
        if values:
            rows.append((de, en, comma(values)))
    children = _children(site, page, cls, RDFS.subClassOf)
    if children:
        rows.append(("Spezialisiert durch", "Specialised by", comma(children)))
    html += _meta_table(rows)

    props = _props_with_domain(site, page, g, cls)
    if props:
        html += f'  <h4 class="properties-heading">{bi("Properties", "Properties")}</h4>\n'
        html += '  <table class="prop-table grid">\n'
        html += (f'    <tr><th>Property</th><th>{bi("Bezeichnung", "Label")}</th>'
                 f'<th>{bi("Wertebereich", "Range")}</th></tr>\n')
        for pname, plabel, pranges in props:
            ranges = comma(pranges) if pranges else "-"
            html += (f'    <tr><td><a href="#{escape(pname)}"><code>{escape(pname)}</code></a></td>'
                     f'<td>{escape(plabel)}</td><td>{ranges}</td></tr>\n')
        html += "  </table>\n"
    return html + "</div>\n"


def property_card(site: Site, page: PageSpec, g: Graph, prop: URIRef, kind: str) -> str:
    html = _card_head(page, g, prop)
    flags = ""
    if (prop, RDF.type, OWL.SymmetricProperty) in g:
        flags += ", Symmetric"
    if (prop, RDF.type, OWL.TransitiveProperty) in g:
        flags += ", Transitive"
    rows = [("Typ", "Type", f"{kind} Property{flags}")]
    for pred, de, en in ((RDFS.domain, "Definitionsbereich", "Domain"), (RDFS.range, "Wertebereich", "Range")):
        values = [expr_link(site, page, g, o) for o in g.objects(prop, pred)]
        if values:
            rows.append((de, en, comma(values)))
    specs = (
        (RDFS.subPropertyOf, "Unterproperty von", "Subproperty of"),
        (OWL.inverseOf, "Invers zu", "Inverse of"),
        (OWL.equivalentProperty, "Äquivalent zu", "Equivalent to"),
        (RDFS.seeAlso, "Siehe auch", "See also"),
    )
    for pred, de, en in specs:
        values = [term_link(site, page, o) for o in g.objects(prop, pred) if not isinstance(o, BNode)]
        if values:
            rows.append((de, en, comma(values)))
    children = _children(site, page, prop, RDFS.subPropertyOf)
    if children:
        rows.append(("Spezialisiert durch", "Specialised by", comma(children)))
    return html + _meta_table(rows) + "</div>\n"


def scheme_card(site: Site, page: PageSpec, g: Graph, scheme: URIRef) -> str:
    """A concept scheme with its concepts as table rows that carry anchors."""
    html = _card_head(page, g, scheme)
    concepts = sorted(g.subjects(SKOS.inScheme, scheme), key=local_name)
    if concepts:
        html += '  <table class="prop-table grid concept-table">\n'
        html += (f'    <tr><th>Concept</th><th>{bi("Bezeichnung", "Label")}</th>'
                 f'<th>{bi("Definition", "Definition")}</th></tr>\n')
        for concept in concepts:
            name = local_name(concept)
            labels = labels_of(g, concept)
            label = localized({k: v for k, v in labels.items() if k in ("de", "en")})
            definition = localized(lang_values(g, concept, SKOS.definition))
            html += (f'    <tr id="{escape(name)}"><td><code>{page.prefix}:{escape(name)}</code></td>'
                     f'<td>{label}</td><td>{definition}</td></tr>\n')
        html += "  </table>\n"
    return html + "</div>\n"


# ---------------------------------------------------------------------------
# Sections of a page
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Section:
    sec_id: str
    de: str
    en: str
    classes: tuple[URIRef, ...]


def _external_ancestors(g: Graph, spec: PageSpec, cls: URIRef) -> set[str]:
    """Namespaces and names of the first non-local superclasses, walking through local ones."""
    seen: set[object] = set()
    found: set[str] = set()
    stack = [cls]
    while stack:
        node = stack.pop()
        if node in seen:
            continue
        seen.add(node)
        for parent in g.objects(node, RDFS.subClassOf):
            if isinstance(parent, BNode):
                continue
            if str(parent).startswith(spec.namespace):
                stack.append(parent)
            else:
                found.add(str(parent))
    return found


def class_sections(g: Graph, spec: PageSpec) -> list[Section]:
    classes = onto_terms(g, spec, OWL.Class)
    active = [c for c in classes if not is_deprecated(g, c)]
    if spec.key == "szdo":
        config = load_config()
        by_name = {local_name(c): c for c in active}
        sections = []
        placed: set[str] = set()
        for layer, info in config["layers"].items():
            names = [n for n, lay in config["classToLayer"].items() if lay == layer and n in by_name]
            placed.update(names)
            sections.append(Section(layer, info["label"], info.get("label_en", info["label"]),
                                    tuple(by_name[n] for n in names)))
        rest = tuple(c for c in active if local_name(c) not in placed)
        if rest:
            sections.append(Section("other", "Weitere Klassen", "Further classes", rest))
        return [s for s in sections if s.classes]
    if spec.key == "nachlass":
        order = (
            ("rico", "An RiC-O ausgerichtet", "Aligned to RiC-O", str(RICO)),
            ("lrm", "An LRMer ausgerichtet (Werke)", "Aligned to LRMer (works)", str(LRM)),
            ("crm", "An CIDOC CRM ausgerichtet (Ereignisse, Provenienz)", "Aligned to CIDOC CRM (events, provenance)", str(CRM)),
        )
        buckets: dict[str, list[URIRef]] = {key: [] for key, *_ in order}
        buckets["other"] = []
        for cls in active:
            ancestors = _external_ancestors(g, spec, cls)
            for key, _de, _en, ns in order:
                if any(a.startswith(ns) for a in ancestors):
                    buckets[key].append(cls)
                    break
            else:
                buckets["other"].append(cls)
        sections = [Section(key, de, en, tuple(buckets[key])) for key, de, en, _ in order]
        sections.append(Section("other", "An weitere Vokabulare ausgerichtet", "Aligned to other vocabularies",
                                tuple(buckets["other"])))
        return [s for s in sections if s.classes]
    groups = (
        ("entities", "Aussagen", "Assertions", str(PROV.Entity)),
        ("activities", "Vorgänge", "Activities", str(PROV.Activity)),
        ("agents", "Erzeuger und Prüfer", "Producers and reviewers", str(PROV.SoftwareAgent)),
    )
    sections = []
    for sec_id, de, en, anchor in groups:
        members = tuple(c for c in active if anchor in _external_ancestors(g, spec, c))
        sections.append(Section(sec_id, de, en, members))
    return [s for s in sections if s.classes]


def property_sections(g: Graph, spec: PageSpec) -> list[tuple[str, str, str, str, list[URIRef]]]:
    """(anchor id, German heading, English heading, kind, active properties)."""
    kinds = (
        ("object-properties", "Object Properties", OWL.ObjectProperty, "Object"),
        ("datatype-properties", "Datatype Properties", OWL.DatatypeProperty, "Datatype"),
        ("annotation-properties", "Annotation Properties", OWL.AnnotationProperty, "Annotation"),
    )
    result = []
    for sec_id, heading, rdf_type, kind in kinds:
        props = [p for p in onto_terms(g, spec, rdf_type) if not is_deprecated(g, p)]
        if props:
            result.append((sec_id, heading, heading, kind, props))
    return result


def deprecated_terms(g: Graph, spec: PageSpec) -> list[tuple[URIRef, str]]:
    result = []
    for rdf_type, kind in ((OWL.Class, "class"), (OWL.ObjectProperty, "Object"),
                           (OWL.DatatypeProperty, "Datatype"), (OWL.AnnotationProperty, "Annotation")):
        result += [(t, kind) for t in onto_terms(g, spec, rdf_type) if is_deprecated(g, t)]
    return result


def render_terms(site: Site, page: PageSpec, g: Graph) -> tuple[str, list[tuple[str, str, str, list[URIRef]]]]:
    """Render class, property, vocabulary and legacy sections; also return the sidebar entries."""
    html = ""
    side: list[tuple[str, str, str, list[URIRef]]] = []
    for sec in class_sections(g, page):
        html += f'  <h2 id="section-{escape(sec.sec_id)}">{bi(escape(sec.de), escape(sec.en))}</h2>\n'
        html += "".join(class_card(site, page, g, c) for c in sec.classes)
        side.append((f"section-{sec.sec_id}", sec.de, sec.en, list(sec.classes)))
    for sec_id, de, en, kind, props in property_sections(g, page):
        html += f'  <h2 id="{sec_id}">{escape(de)} ({len(props)})</h2>\n'
        html += "".join(property_card(site, page, g, p, kind) for p in props)
        side.append((sec_id, de, en, list(props)))
    schemes = onto_terms(g, page, SKOS.ConceptScheme)
    if schemes:
        html += f'  <h2 id="vocabularies">{bi("Kontrollierte Vokabulare", "Controlled vocabularies")}</h2>\n'
        html += "".join(scheme_card(site, page, g, s) for s in schemes)
        side.append(("vocabularies", "Kontrollierte Vokabulare", "Controlled vocabularies", list(schemes)))
    legacy = deprecated_terms(g, page)
    if legacy:
        html += f'  <h2 id="legacy">{bi("Veraltete und Legacy-Terme", "Deprecated and legacy terms")} ({len(legacy)})</h2>\n'
        for term, kind in legacy:
            html += class_card(site, page, g, term) if kind == "class" else property_card(site, page, g, term, kind)
        side.append(("legacy", "Veraltete und Legacy-Terme", "Deprecated and legacy terms", [t for t, _ in legacy]))
    return html, side


# ---------------------------------------------------------------------------
# Version notes from the ontology header
# ---------------------------------------------------------------------------

_VERSION_RE = re.compile(r"^Version (\d+)\.(\d+)\.(\d+)")


def _note_key(text: str) -> tuple[int, ...]:
    m = _VERSION_RE.match(text)
    return tuple(int(x) for x in m.groups()) if m else (-1,)


def _note_html(text: str) -> str:
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    if not lines:
        return ""
    html = f"<p><strong>{escape(lines[0])}</strong></p>"
    if len(lines) > 1:
        html += "<ul>" + "".join(f"<li>{escape(ln)}</li>" for ln in lines[1:]) + "</ul>"
    return html


def version_notes_section(header: dict) -> str:
    """Render the header rdfs:comment values as version notes, newest first."""
    entries: dict[tuple[int, ...], dict[str, str]] = {}
    for obj in header["comments"]:
        lang = getattr(obj, "language", None) or "en"
        text = str(obj)
        key = _note_key(text) if _VERSION_RE.match(text) else (-1,)
        entries.setdefault(key, {})[lang] = text
    if not entries:
        return ""
    body = ""
    for key in sorted(entries, reverse=True):
        langs = entries[key]
        de = langs.get("de") or langs.get("en", "")
        en = langs.get("en") or langs.get("de", "")
        de_lang = "de" if "de" in langs else "en"
        en_lang = "en" if "en" in langs else "de"
        body += (f'<div class="de-only" lang="{de_lang}">{_note_html(de)}</div>'
                 f'<div class="en-only" lang="{en_lang}">{_note_html(en)}</div>')
    return (f'<section class="onto-section" id="version-notes">\n  <h2>{bi("Versionshinweise", "Version notes")}</h2>\n'
            f'  {body}\n  <p class="note">{bi("Quelle: rdfs:comment im Kopf der Ontologie.", "Source: rdfs:comment in the ontology header.")}</p>\n'
            "</section>\n")


# ---------------------------------------------------------------------------
# Prose per page (DE/EN; content follows knowledge/ontology.md and
# knowledge/RICO-EXTENSION-PROPOSAL.md)
# ---------------------------------------------------------------------------

def _page_link(page_key: str, label_de: str, label_en: str, anchor: str = "") -> str:
    href = PAGE_BY_KEY[page_key].file + anchor
    return f'<a href="{href}">{bi(label_de, label_en)}</a>'


def szdo_prose(version: str) -> str:
    """Overview of the SZDO page."""
    nachlass = _page_link("nachlass", "Nachlass-Ontologie", "Nachlass Ontology")
    assertion = _page_link("assertion", "Aussageschicht", "assertion layer")
    return f'''<section class="onto-prose" id="overview">

  <h2>{bi("Überblick", "Overview")}</h2>

  <p class="en-only">
    The Stefan Zweig Digital Estate Ontology (SZDO) provides a formal OWL 2 data model
    for describing the digital estate (<em>Nachlass</em>) of Stefan Zweig, held
    primarily at the Literaturarchiv Salzburg. It joins archival science,
    library cataloguing and cultural-heritage modelling in one interoperable
    vocabulary that can be queried, linked and extended.
  </p>
  <p class="de-only">
    Die Stefan Zweig Digital Nachlass-Ontologie (SZDO) stellt ein formales OWL-2-Datenmodell
    zur Beschreibung des digitalen Nachlasses von Stefan Zweig bereit, der
    vorwiegend im Literaturarchiv Salzburg verwahrt wird. Sie verbindet
    Archivwissenschaft, bibliothekarische Erschließung und
    Kulturerbe-Modellierung in einem interoperablen Vokabular.
  </p>

  <h3>{bi("Drei Dateien, zwei Schichten", "Three files, two layers")}</h3>

  <p class="en-only">
    SZDO {escape(version)} builds on the generic {nachlass} (<code>nachlass:</code>), a RiC-O 1.1
    extension for literary and personal archives that other estate projects can reuse. SZDO imports it
    and specialises its core classes. It adds GAMS identifiers, the Klawiter integration, work types
    and the legacy GAMS terms. The {assertion} (<code>grounds:</code>) holds what is said about estate
    resources whenever the saying needs grounds of its own: a dating, an identification, an attribution
    or a link to an external bibliography. Each file has its own page; the Turtle sources can be downloaded
    from the sidebar.
  </p>
  <p class="de-only">
    SZDO {escape(version)} baut auf der generischen {nachlass} (<code>nachlass:</code>) auf, einer
    RiC-O-1.1-Erweiterung für literarische und persönliche Archive, die andere Nachlassprojekte nachnutzen
    können. SZDO importiert sie und spezialisiert ihre Kernklassen. Hinzu kommen GAMS-Bezeichner, die
    Klawiter-Anbindung, Werktypen und die Legacy-Terme aus GAMS. Die {assertion} (<code>grounds:</code>)
    hält fest, was über Nachlassressourcen ausgesagt wird, sobald die Aussage einen eigenen Beleg braucht:
    eine Datierung, eine Identifikation, eine Zuschreibung oder die Verknüpfung mit einer externen
    Bibliographie. Jede Datei hat eine eigene Seite, die Turtle-Quellen stehen in der Seitenleiste zum Download.
  </p>

  <h3>{bi("Entwurfsprinzipien", "Design principles")}</h3>

  <p class="en-only">
    SZDO follows an archive-first approach: its backbone is aligned with
    Records in Contexts (RiC-O), so that the hierarchical structure of a
    literary estate, from <em>Nachlass</em> down to individual items, is
    captured faithfully. For intellectual works the model adopts the IFLA-LRM
    Work, Expression, Manifestation and Item hierarchy, while events and
    temporal phenomena follow CIDOC-CRM. All classes and properties carry
    bilingual labels (German and English), and the design is extensible so that
    new sub-collections or scholarly projects can add domain-specific
    refinements without breaking the core schema.
  </p>
  <p class="de-only">
    SZDO verfolgt einen archivzentrierten Ansatz: Das Rückgrat orientiert sich
    an Records in Contexts (RiC-O), sodass die hierarchische Struktur eines
    literarischen Nachlasses, vom Gesamtbestand bis zum Einzelstück,
    originalgetreu abgebildet wird. Für intellektuelle Werke übernimmt das
    Modell die IFLA-LRM-Hierarchie aus Werk, Expression, Manifestation und Exemplar,
    während Ereignisse und zeitliche Phänomene dem CIDOC-CRM folgen.
    Alle Klassen und Properties haben zweisprachige Labels (Deutsch und Englisch),
    und das Design ist bewusst erweiterbar.
  </p>

  <h3>{bi("Schichtenarchitektur", "Layer architecture")}</h3>

  <p class="en-only">
    The classes are organised into seven layers.
    The <strong>archival layer</strong> models the <em>Nachlass</em> structure
    (collections, sub-collections and archival objects such as
    manuscripts, typescripts and notebooks).
    The <strong>digital objects layer</strong> represents their digital
    surrogates (METS objects, IIIF manifests, facsimiles).
    The <strong>work layer</strong> maps intellectual creations through the
    WEMI hierarchy (Work, Expression, Manifestation, Item).
    The <strong>agents layer</strong> covers persons, organisations and holding repositories.
    The <strong>biography and events layer</strong> captures life-timeline
    events such as births, deaths, journeys and encounters.
    The <strong>places layer</strong> models geographic places.
    The <strong>provenance layer</strong> traces the ownership chain
    of archival objects. The layers are connected through shared properties:
    a manuscript (archival) can be linked to the work it witnesses (work),
    the person who wrote it (agents), the place where it was written (places)
    and the event through which it changed hands (provenance).
  </p>
  <p class="de-only">
    Die Klassen sind in sieben Schichten gegliedert.
    Die <strong>Archivschicht</strong> bildet die Nachlassstruktur ab
    (Sammlungen, Teilsammlungen und Archivalien wie Manuskripte, Typoskripte
    und Notizbücher).
    Die <strong>Schicht der digitalen Objekte</strong> repräsentiert deren
    digitale Surrogate (METS-Objekte, IIIF-Manifeste, Faksimiles).
    Die <strong>Werkschicht</strong> beschreibt intellektuelle Schöpfungen über
    die WEMI-Hierarchie (Werk, Expression, Manifestation, Exemplar).
    Die <strong>Akteursschicht</strong> umfasst Personen, Organisationen und Aufbewahrungsorte als Verwahrer.
    Die <strong>Biographie- und Ereignisschicht</strong> erfasst Lebensereignisse
    wie Geburt, Tod, Reisen und Begegnungen.
    Die <strong>Ortsschicht</strong> modelliert geographische Orte.
    Die <strong>Provenienzschicht</strong> zeichnet die Besitzkette von
    Archivalien nach. Die Schichten sind über gemeinsame Properties verbunden.
  </p>

  <h3>{bi("Integration", "Integration")}</h3>

  <p class="en-only">
    SZDO connects to the
    <a href="https://chpollin.github.io/klawiter-rescue/" target="_blank" rel="noopener">Klawiter Bibliography</a>
    via the work and manifestation layer, so that scholars can
    navigate from a physical manuscript in the Nachlass to its published
    editions and translations. The links between SZD works and Klawiter entries are proposals of a
    title matcher and live in the {assertion} until a person confirms them. The ontology also links to
    external authority files (GND, Wikidata and VIAF for persons and organisations, GeoNames for places),
    so that every entity can be reconciled with the wider Linked Data ecosystem.
  </p>
  <p class="de-only">
    SZDO ist über die Werk-/Manifestationsschicht mit der
    <a href="https://chpollin.github.io/klawiter-rescue/" target="_blank" rel="noopener">Klawiter-Bibliographie</a>
    verbunden, sodass von einem physischen Manuskript im
    Nachlass zu seinen publizierten Ausgaben und Übersetzungen navigiert werden
    kann. Die Verknüpfungen zwischen SZD-Werken und Klawiter-Einträgen sind Vorschläge eines
    Titelabgleichs und liegen in der {assertion}, bis eine Person sie bestätigt. Darüber hinaus
    verknüpft die Ontologie mit externen Normdateien (GND, Wikidata und VIAF für Personen und
    Organisationen, GeoNames für Orte), sodass jede Entität mit dem Linked-Data-Ökosystem
    abgeglichen werden kann.
  </p>

</section>
'''


# Terms the proposal names per pillar, and the defect clusters of the audit of 2026-12-11.
PILLARS = (
    (1,
     "LRM-Brücke zwischen Archiv und Werk",
     "LRM work-to-archive bridge",
     "RiC-O modelliert Records und Instantiations, kennt aber keine explizite Verbindung zwischen archivischen Zeugen und den abstrakten Werken, Expressions und Ausgaben der Bibliographien.",
     "RiC-O models records and instantiations but has no explicit link between archival witnesses and the abstract works, expressions and editions of bibliographies and library systems.",
     ("witnessesWork", "hasArchivalWitness", "witnessesExpression", "hasExpressionWitness", "hasBibliographicRecord")),
    (2,
     "Ordnungsgrundlage von Verzeichnungseinheiten",
     "Archival arrangement semantics (recordSetBasis)",
     "Ein Record kann mehreren Record Sets angehören, doch RiC-O unterscheidet nicht kontrolliert, warum ein Record Set besteht.",
     "A record can belong to several record sets, but RiC-O has no controlled distinction for why a record set exists.",
     ("RecordSetBasis", "recordSetBasis", "RecordSetBasisScheme", "transmittedOrder", "archivalArrangement", "thematicView")),
    (3,
     "Literarische und editorische SKOS-Profile",
     "Literary and editorial SKOS profiles",
     "Typologien zu Textzustand, Herstellungstechnik, Trägerart, Dokumentform, Rolle und Ereignis gehören in SKOS-Profile, die RiC-O-Typklassen füllen, statt in starre Unterklassen von rico:Record. Das Modul nachlass-vocab.ttl ist geplant.",
     "Typologies of record state, production technique, carrier type, documentary form, role and event belong in SKOS profiles that populate RiC-O type classes instead of rigid subclasses of rico:Record. The module nachlass-vocab.ttl is planned.",
     ("incipit", "writingMaterial", "writingInstrument", "binding", "format", "identifyingInscription", "scribalHand")),
    (4,
     "Bibliothek und physische Provenienz nach CIDOC CRM",
     "CIDOC CRM library and physical provenance",
     "RiC-O verzeichnet Verwahrer, trennt aber Eigentumsübergang und Gewahrsamswechsel nicht und modelliert keine typisierten physischen Spuren an einem Buch.",
     "RiC-O records holders but does not separate legal title transfer from custody transfer and does not model typed physical marks on a book.",
     ("E8_Acquisition", "E10_Transfer_of_Custody", "E25_Human-Made_Feature", "E37_Mark", "P56_bears_feature",
      "P2_has_type", "P22_transferred_title_to", "P23_transferred_title_from", "P28_custody_surrendered_by",
      "P29_custody_received_by")),
    (5,
     "Orthogonale Schicht für Provenienz und Aussagen",
     "Orthogonal provenance and assertion layer (layer B)",
     "RiC-O kennt nur flache Literalfelder (rico:dateQualifier, rico:relationCertainty), die konkurrierende Lesarten, Prüfverläufe und die Autorität des Erzeugers nicht abbilden.",
     "RiC-O has only flat literal fields (rico:dateQualifier, rico:relationCertainty) that cannot track competing readings, review histories or producer authority.",
     ("Assertion", "Gap", "Run", "Review", "Release", "RuleProgram", "LLMAgent")),
)

AUDIT_FINDINGS = (
    ("Book", "Conflates rico:Record (intellectual content) with lrm:E5 (physical library copy).",
     "Library exemplars as rico:Instantiation and lrm:E5; rico:Record stays the intellectual content. Corrected in nachlass: 0.4.0; szdo:Book retains szdo:Record as a documented GAMS compatibility bridge."),
    ("Manuscript, Typescript, CarbonCopyTypescript, Notebook, GalleyProof, Autograph, PersonalDocument",
     "Production technique, carrier type, editorial state and documentary form are fused into rigid subclasses of Record.",
     "Orthogonal SKOS concepts in nachlass-vocab.ttl populating the RiC-O type classes."),
    ("SecondaryLiterature, PlaceOfOrigin", "Relational roles modelled as standalone classes.",
     "Typed bibliographic relations (lrm:R12i) and place relations (rico:hasOrHadLocation)."),
    ("PublicationEvent", "Subclass of BiographicalEvent, which merges bibliographic publication history with personal life events.",
     "Placed directly under Event since 0.3.0, separate from biographical events."),
    ("ProvenanceFeatureInstance", "Typed under crm:E13_Attribute_Assignment, an assertion act, instead of a physical feature.",
     "Realigned under crm:E25_Human-Made_Feature; attribution acts belong to layer B. Corrected in 0.4.0."),
    ("scribalHand", "Accepted rico:RecordResource in its domain and sat under rico:hasCreator, so a copyist could be inferred to be the intellectual creator.",
     "Scoped exclusively to rico:Instantiation (corrected in 0.4.0); rico:hasCreator stays because RiC-O 1.1 defines it on an instantiation as a contribution to production."),
    ("sender, receiver", "Domain restricted to BundleOfCorrespondence, which blocks attachment to single letters.",
     "Domain widened to single records and bundles in 0.4.0, matching rico:hasSender and rico:hasAddressee."),
    ("hasManifestation", "Links lrm:E2 directly to lrm:E4 and skips lrm:E3.",
     "Full WEMI chain (lrm:R2, R3, R4) in the generic core; shortcuts only as project-level convenience."),
    ("isAdaptationOf", "Scoped to lrm:E3, whereas lrm:R22 relates two works.",
     "Scoped to lrm:E2 as a subproperty of lrm:R22. Corrected in 0.4.0."),
    ("editor, illustrator, writerForeword, writerAfterword", "Scoped to Manifestation with intended alignment to lrm:R7, which denotes physical production.",
     "hasPublisher aligned with lrm:R7; editorial, illustrative and prefatory contributions on lrm:E3 via lrm:R6 or lrm:R25."),
    ("writingMaterial, writingInstrument, format, binding, identifyingInscription, hasExtent", "Attached to RecordResource instead of Instantiation.",
     "Physical carrier properties scoped solely to rico:Instantiation in the clean extension."),
)
AUDIT_TERMS = frozenset({
    "Book", "Manuscript", "Typescript", "CarbonCopyTypescript", "Notebook", "GalleyProof",
    "Autograph", "PersonalDocument", "SecondaryLiterature", "PlaceOfOrigin", "PublicationEvent",
    "ProvenanceFeatureInstance", "scribalHand", "sender", "receiver", "hasManifestation",
    "isAdaptationOf", "editor", "illustrator", "writerForeword", "writerAfterword",
    "writingMaterial", "writingInstrument", "format", "binding", "identifyingInscription",
    "hasExtent",
})
PILLAR_OF_TERM = {
    name: num for num, _de, _en, _gde, _gen, names in PILLARS if num in (1, 2, 3) for name in names
}


def _pillar_cell(site: Site, page: PageSpec, g: Graph, number: int, names: tuple[str, ...]) -> str:
    """Terms named for a pillar, linked where the file declares them."""
    parts = []
    if number == 4:
        found = {}
        for s, _p, o in list(g.triples((None, RDFS.subClassOf, None))) + list(g.triples((None, RDFS.subPropertyOf, None))):
            if isinstance(s, URIRef) and str(s).startswith(PAGE_BY_KEY["nachlass"].namespace) \
                    and str(o).startswith(str(CRM)) and local_name(o) in names:
                found.setdefault(local_name(o), []).append(term_link(site, page, s))
        for name in names:
            crm = term_link(site, page, CRM[name])
            mapped = found.get(name)
            parts.append(f"{crm}" + (f" &larr; {comma(mapped)}" if mapped else ""))
        return "<br>".join(parts)
    spec = PAGE_BY_KEY["assertion" if number == 5 else "nachlass"]
    for name in names:
        if name in site.declared[spec.key]:
            parts.append(term_link(site, page, URIRef(spec.namespace + name)))
        else:
            parts.append(f'<span class="absent"><code>{escape(name)}</code> {bi("(Zielterm, noch nicht in dieser Datei)", "(target term, not yet in this file)")}</span>')
    return "<br>".join(parts)


def nachlass_prose(site: Site, page: PageSpec, g: Graph, version: str) -> str:
    """Overview and extension profile of the Nachlass Ontology page."""
    szdo = _page_link("szdo", "SZDO", "SZDO")
    assertion = _page_link("assertion", "Aussageschicht", "assertion layer")
    overview = f'''<section class="onto-prose" id="overview">

  <h2>{bi("Überblick", "Overview")}</h2>

  <p class="en-only">
    The Nachlass Ontology (<code>nachlass:</code>, version {escape(version)}) is the generic estate layer beneath
    {szdo}. It extends the Records in Contexts Ontology (RiC-O 1.1) for literary, scholarly and personal
    archives, and any estate project can reuse it. {szdo} imports it and specialises its core classes.
    It is specified as a community extension proposal for the ICA Expert Group on Archival Description
    (EGAD) in the working document <code>RICO-EXTENSION-PROPOSAL.md</code> of the repository, which has the
    status draft.
  </p>
  <p class="de-only">
    Die Nachlass-Ontologie (<code>nachlass:</code>, Version {escape(version)}) ist die generische Nachlassschicht
    unterhalb von {szdo}. Sie erweitert die Records in Contexts Ontology (RiC-O 1.1) für literarische,
    wissenschaftliche und persönliche Archive und kann von jedem Nachlassprojekt nachgenutzt werden.
    {szdo} importiert sie und spezialisiert ihre Kernklassen. Als Vorschlag für eine Community-Erweiterung
    der ICA Expert Group on Archival Description (EGAD) ist sie im Arbeitsdokument
    <code>RICO-EXTENSION-PROPOSAL.md</code> des Repositories spezifiziert, das den Status Entwurf hat.
  </p>

  <h3>{bi("Ausrichtung an externen Standards", "Alignment to external standards")}</h3>

  <p class="en-only">
    Alignments to RiC-O, LRMer and CIDOC CRM use <code>rdfs:subClassOf</code> and
    <code>rdfs:subPropertyOf</code>, never equivalence, so that the external domain and range axioms narrow the
    local classes without merging them. Domains and ranges written as unions appear here as
    "A or B". Terms of the {assertion} (layer B) are documented on their own page. Empirical validation rests on
    Stefan Zweig Digital, a dispersed exile estate, joined with the Klawiter bibliography.
  </p>
  <p class="de-only">
    Ausrichtungen an RiC-O, LRMer und CIDOC CRM verwenden <code>rdfs:subClassOf</code> und
    <code>rdfs:subPropertyOf</code>, nie Äquivalenz, damit die externen Definitions- und Wertebereiche die lokalen
    Klassen einengen, ohne sie zu verschmelzen. Definitions- und Wertebereiche, die als Vereinigung
    geschrieben sind, erscheinen hier als "A oder B". Die Terme der {assertion} (Schicht B) sind auf einer eigenen Seite
    dokumentiert. Die empirische Validierung stützt sich auf Stefan Zweig Digital, einen verstreuten Exilnachlass,
    zusammen mit der Klawiter-Bibliographie.
  </p>

</section>
'''
    pillar_rows = ""
    for number, de, en, gap_de, gap_en, names in PILLARS:
        pillar_rows += (f'    <tr><td>{number}</td><td><strong>{bi(escape(de), escape(en))}</strong><br>'
                        f'{bi(escape(gap_de), escape(gap_en))}</td>'
                        f'<td>{_pillar_cell(site, page, g, number, names)}</td></tr>\n')
    audit_rows = "".join(
        f"    <tr><td>{escape(term)}</td><td>{escape(defect)}</td><td>{escape(fix)}</td></tr>\n"
        for term, defect, fix in AUDIT_FINDINGS
    )
    profile = f'''<section class="onto-section" id="extension-profile">
  <h2>{bi("Native RiC-O- und LRMer-Wrapper und die Erweiterungssäulen", "Native RiC-O and LRMer wrappers and the extension pillars")}</h2>

  <p class="en-only">
    An audit checked every term of the draft of 2026-12-11 against RiC-O 1.1, LRMer, FOAF and CIDOC CRM 7.1.3 and
    sorted the vocabulary into three groups. The figures describe that draft, not the current file.
  </p>
  <p class="de-only">
    Ein Audit hat jeden Term des Entwurfs vom 2026-12-11 gegen RiC-O 1.1, LRMer, FOAF und CIDOC CRM 7.1.3 geprüft
    und das Vokabular in drei Gruppen geteilt. Die Zahlen beschreiben diesen Entwurf, nicht die aktuelle Datei.
  </p>
  <div class="table-scroll"><table class="prop-table grid">
    <tr><th>{bi("Gruppe", "Group")}</th><th>{bi("Klassen", "Classes")}</th><th>Object Properties</th><th>Datatype Properties</th><th>{bi("Folge für die Erweiterung", "Action in the extension")}</th></tr>
    <tr><td>{bi("Direkte Wrapper von Standardtermen", "Direct standard wrappers")}</td><td>30</td><td>27</td><td>26</td>
      <td>{bi("Durch native Terme aus RiC-O 1.1, LRMer, FOAF oder CIDOC CRM ersetzen", "Replace with native RiC-O 1.1, LRMer, FOAF or CIDOC CRM terms")}</td></tr>
    <tr><td>{bi("Terme mit konzeptionellen Mängeln", "Terms with conceptual defects")}</td><td>11</td><td>10</td><td>6</td>
      <td>{bi("Definitions- und Wertebereich, Polarität oder Ausrichtung vor der Standardisierung korrigieren", "Correct domain, range, polarity or alignment before standardisation")}</td></tr>
    <tr><td>{bi("Echte Erweiterungsprimitive", "Genuine extension primitives")}</td><td>2</td><td>8</td><td>1</td>
      <td>{bi("Als kompakter Kern über die fünf Säulen behalten, dazu 2 SKOS-Schemata", "Keep as the compact core across the five pillars, plus 2 concept schemes")}</td></tr>
  </table></div>
  <p class="en-only">
    The proposal states these counts, not a list of the wrappers term by term. Version 0.4.0 keeps every
    identifier for compatibility with GAMS production data, so the wrappers still appear below. Retiring the
    redundant wrapper classes and extracting <code>nachlass-vocab.ttl</code> belong to the clean
    <code>nachlass:</code> profile, planned for a later version.
  </p>
  <p class="de-only">
    Der Vorschlag nennt diese Zahlen, aber keine Liste der Wrapper Term für Term. Version 0.4.0 behält jeden
    Bezeichner, um mit den GAMS-Produktivdaten kompatibel zu bleiben, die Wrapper erscheinen daher weiterhin unten.
    Die redundanten Wrapper-Klassen abzulösen und <code>nachlass-vocab.ttl</code> auszulagern, ist dem bereinigten
    Profil einer späteren Version vorbehalten.
  </p>

  <h3 id="pillars">{bi("Fünf Erweiterungssäulen", "Five extension pillars")}</h3>
  <p class="en-only">
    Once redundant wrappers and defects are removed, five requirements of literary and personal archives remain
    outside RiC-O 1.1. The right column lists the terms the proposal names. A term that this file already declares
    is linked and marked "Pillar" on its card; a target term of the proposal that the file does not yet declare is
    greyed out.
  </p>
  <p class="de-only">
    Nach Abzug der redundanten Wrapper und der Mängel bleiben fünf Anforderungen literarischer und persönlicher
    Archive, die RiC-O 1.1 nicht abdeckt. Die rechte Spalte nennt die Terme des Vorschlags. Ein Term, den diese Datei
    bereits deklariert, ist verlinkt und auf seiner Karte als "Säule" markiert, ein Zielterm des Vorschlags, den die
    Datei noch nicht deklariert, ist ausgegraut.
  </p>
  <div class="table-scroll"><table class="prop-table grid">
    <tr><th>#</th><th>{bi("Anforderung", "Requirement")}</th><th>{bi("Terme", "Terms")}</th></tr>
{pillar_rows}  </table></div>

  <h3 id="audit-findings">{bi("Befunde des Audits vom 2026-12-11", "Findings of the audit of 2026-12-11")}</h3>
  <p class="note">
    {bi("Die Tabelle folgt dem englischen Vorschlagsdokument. Betroffene Terme sind auf ihrer Karte als Auditbefund markiert.",
        "Affected terms are marked as audit finding on their card.")}
  </p>
  <div class="table-scroll"><table class="prop-table grid" lang="en">
    <tr><th>Terms</th><th>Conceptual defect</th><th>Target resolution</th></tr>
{audit_rows}  </table></div>
  <p class="note">{bi("Quelle: RICO-EXTENSION-PROPOSAL.md, Abschnitte 2 und 3.", "Source: RICO-EXTENSION-PROPOSAL.md, sections 2 and 3.")}</p>
</section>
'''
    return overview + profile


# Acceptance rules: (German text, English text, source term or file, needles that must occur in the source).
RULES = (
    ("Nur eine Prüfung durch eine Person (<code>prov:Person</code>) kann den Status einer Aussage auf bestätigt oder verworfen setzen.",
     "Only a review by a person (<code>prov:Person</code>) can set the status of an assertion to confirmed or rejected.",
     "Review", ("Only a review by a prov:Person can set an assertion's status to confirmed or rejected",)),
    ("Eine Person bestätigt oder verwirft nicht gegen das gegenteilige Urteil einer anderen Person.",
     "A person does not confirm or reject against another person's opposite verdict.",
     "shapes", ("not against another person's opposite verdict",)),
    ("Ein LLM-Agent darf vorschlagen und prüfen. Seine Prüfung wird festgehalten und lässt den Status unverändert, die wissenschaftliche Verantwortung liegt nie bei ihm.",
     "An LLM agent may propose and review. Its review is recorded and leaves the status unchanged, and scholarly responsibility never rests with it.",
     "LLMAgent", ("may propose and review", "scholarly responsibility never rests with it")),
    ("Ein Regelprogramm bestätigt nur dann per Regel, wenn eine Person es validiert hat (<code>grounds:validatedBy</code>). Reproduzierbar heißt nicht korrekt.",
     "A rule program confirms by rule only when a person has validated it (<code>grounds:validatedBy</code>). Reproducible is not the same as correct.",
     "RuleProgram", ("only a rule program a person has validated", "Reproducible is not the same as correct")),
    ("Validiert heißt, dass eine Person das Programm über die gesamten echten Daten laufen ließ und prüfte, dass es an bekannten Fällen dort scheitert, wo es scheitern soll. Nur die Ausgabe eines validierten Regelprogramms darf den Status <code>confirmedByRule</code> erhalten.",
     "Validated means that a person ran the program over the whole of the real data and checked that it fails where it should on known cases. Only the output of a validated rule program may take the status <code>confirmedByRule</code>.",
     "validatedBy", ("whole of the real data", "may take the status confirmedByRule")),
    ("Nur eine bestätigte Aussage wird freigegeben. Die Freigabe erfolgt durch eine Person, die dafür Verantwortung übernimmt, und für eine genannte Verwendung (<code>grounds:releasedFor</code>): Suche, Aggregation, Zitation oder Nachnutzung.",
     "Only a confirmed assertion is released. A person who takes responsibility makes the release, for a stated use (<code>grounds:releasedFor</code>): discovery, aggregation, quotation or reuse.",
     "Release", ("by a person who takes responsibility for it", "stated use")),
    ("Das Urteil einer Prüfung bezieht sich auf den vorgeschlagenen Wert. Eine Korrektur seiner Qualifizierung, etwa der Beziehungsart, steht in <code>grounds:suggestedRelationKind</code>.",
     "The verdict of a review concerns the proposed value. A correction of its qualification, such as the relation kind, goes into <code>grounds:suggestedRelationKind</code>.",
     "verdict", ("suggestedRelationKind",)),
    ("Ein Rangwert des Erzeugers dient nur dem Sortieren. Er ist keine Wahrscheinlichkeit und setzt nie einen Status.",
     "A producer's score serves only for sorting. It is not a probability and never sets a status.",
     "score", ("not a probability and never sets a status",)),
)
RULE_SHAPES_NEEDLE = ("only a confirmed assertion is released",)

PROJECTION_POINTS = (
    ("Nur eine Aussage, die eine Person bestätigt hat oder die ein validiertes Regelprogramm bestätigt hat, wird zu einem einfachen Tripel (betrifft, Eigenschaft, Wert).",
     "Only an assertion that a person confirmed, or that a validated rule program confirmed, becomes a plain triple (about, property, object or value).",
     "Only an assertion that a person confirmed"),
    ("Lücken, Vorschläge, bezweifelte und verworfene Aussagen bleiben in Schicht B, ebenso bestätigte Datumsspannen, die keinen einzelnen Wert haben.",
     "Gaps, proposals, doubted and rejected assertions stay in layer B, and so do confirmed date ranges, which have no single value.",
     "confirmed date ranges, which have no single value"),
    ("Eine bestätigte Aussage verlässt Schicht A nur, wenn eine spätere, selbst bestätigte Aussage sie ersetzt. Ein Vorschlag kann keine bestätigte Tatsache entfernen.",
     "A confirmed assertion leaves layer A only when a later assertion that is itself confirmed supersedes it. A proposal cannot remove a confirmed fact.",
     "a proposal cannot remove a confirmed fact"),
    ("Die Abfrage vertraut dem Status und läuft deshalb nur über Daten, die den SHACL-Shapes entsprechen (<code>grounds-shapes.ttl</code>). Das Ergebnis wird neu erzeugt und nie von Hand bearbeitet.",
     "The query trusts the status, so it runs only over data that conforms to the SHACL shapes (<code>grounds-shapes.ttl</code>). The result is regenerated and never edited by hand.",
     "regenerated, never edited by hand"),
)

GAP_KINDS = (
    ("notChecked", "Niemand hat nachgesehen.", "Nobody looked.",
     "Ein Werk, das nach dem Lauf des Titelabgleichs in den Index kam.", "A work added to the index after the matcher run."),
    ("noResult", "Es wurde nachgesehen und nichts gefunden.", "Looked, found nothing.",
     "Ein Werk, das der Titelabgleich ohne Treffer durchsuchte.", "A work the title matcher searched without a match."),
    ("absenceStated", "Das Fehlen wird von der Quelle oder von einer Person, die sie las, bezeugt.", "Absence is attested by the source or by a person who read it.",
     "Der Archivvermerk &bdquo;Vollmacht, fehlt&ldquo; an einem Brief.", "The archival note &ldquo;Vollmacht, fehlt&rdquo; on a letter."),
)


def _norm_comments(text: str) -> str:
    """Join comment lines of a Turtle or SPARQL header into one searchable string."""
    return re.sub(r"\s*\n#?\s*", " ", text)


def _check_rules(g: Graph, shapes_text: str, query_text: str) -> None:
    """Fail the build when a stated rule no longer appears in its source text."""
    nla = PAGE_BY_KEY["assertion"].namespace
    shapes = _norm_comments(shapes_text)
    query = _norm_comments(query_text)
    problems = []
    for _de, _en, source, needles in RULES:
        text = shapes if source == "shapes" else " ".join(comments_of(g, URIRef(nla + source)).values())
        problems += [f"{source}: {n!r}" for n in needles if n not in text]
    problems += [f"shapes: {n!r}" for n in RULE_SHAPES_NEEDLE if n not in shapes]
    problems += [f"materialise-confirmed.rq: {n!r}" for _d, _e, n in PROJECTION_POINTS if n not in query]
    gap_text = " ".join(comments_of(g, URIRef(nla + "gapKind")).values())
    for needle in ("notChecked (nobody looked)", "noResult (looked, found nothing)", "absenceStated", "never merged"):
        if needle not in gap_text:
            problems.append(f"gapKind: {needle!r}")
    status_text = " ".join(comments_of(g, URIRef(nla + "status")).values())
    if "proposal, confirmedByRule, confirmed, doubted, rejected" not in status_text:
        problems.append("status: list of status values")
    if problems:
        raise SystemExit("assertion prose no longer matches its sources:\n  " + "\n  ".join(problems))


def assertion_prose(site: Site, page: PageSpec, g: Graph, version: str, query_text: str) -> str:
    """Overview, not-knowing, acceptance rules and projection of the assertion page."""
    nachlass = _page_link("nachlass", "Nachlass-Ontologie", "Nachlass Ontology")
    szdo = _page_link("szdo", "SZDO", "SZDO")

    def term(name: str) -> str:
        return term_link(site, page, URIRef(page.namespace + name))

    overview = f'''<section class="onto-prose" id="overview">

  <h2>{bi("Überblick", "Overview")}</h2>

  <p class="en-only">
    The assertion layer (<code>grounds:</code>, version {escape(version)}, built on W3C PROV-O) is layer B of the estate
    ontology. Layer A ({nachlass}, {szdo}) describes what the estate holds: records, their instantiations, record
    sets, works and agents. Layer B holds what is said about those resources whenever the saying needs grounds of
    its own: a dating, an identification, an attribution, a link to an authority record or to an external
    bibliography. Each assertion names the layer-A resource it is about, the layer-A property it proposes, its
    producer, its evidence, its status and, where nothing is known, the kind of not-knowing.
  </p>
  <p class="de-only">
    Die Aussageschicht (<code>grounds:</code>, Version {escape(version)}, auf W3C PROV-O) ist Schicht B der Nachlass-Ontologie.
    Schicht A ({nachlass}, {szdo}) beschreibt, was der Nachlass enthält: Records, ihre Instantiations, Record Sets,
    Werke und Akteure. Schicht B hält fest, was über diese Ressourcen ausgesagt wird, sobald die Aussage einen
    eigenen Beleg braucht: eine Datierung, eine Identifikation, eine Zuschreibung, eine Verknüpfung mit einem
    Normdatensatz oder einer externen Bibliographie. Jede Aussage nennt die Ressource aus Schicht A, auf die sie
    sich bezieht, die vorgeschlagene Eigenschaft aus Schicht A, ihren Erzeuger, ihren Beleg, ihren Status und,
    wo nichts bekannt ist, die Art des Nichtwissens.
  </p>

  <ol class="layer-flow">
    <li><strong>{bi("Schicht A", "Layer A")}</strong>{bi("Was der Nachlass enthält", "What the estate holds")} <code>nachlass:</code> <code>szdo:</code></li>
    <li><strong>{bi("Schicht B", "Layer B")}</strong>{bi("Was darüber mit Beleg gesagt wird: Aussage, Lücke, Lauf, Prüfung, Freigabe", "What is said about it, with grounds: assertion, gap, run, review, release")} <code>grounds:</code></li>
    <li><strong>{bi("Projektion", "Projection")}</strong>{bi("Nur Bestätigtes wird als einfaches Tripel nach Schicht A kopiert", "Only what is confirmed is copied into layer A as a plain triple")} <code>materialise-confirmed.rq</code></li>
  </ol>

  <p class="en-only">
    No OWL reasoning is required. The module is validated with SHACL (<code>grounds-shapes.ttl</code>)
    run without inference. The namespace <code>https://w3id.org/grounds#</code> is independent of the estate
    ontology, because an assertion attaches to any resource that has an IRI. Status values and gap kinds are
    concepts of this module, mapped to their counterparts in the Findbuch core model
    (<code>https://chpollin.github.io/findbuch#</code>) with <code>skos:exactMatch</code> or
    <code>skos:closeMatch</code>. No class or property is a subclass or subproperty of a Findbuch term.
  </p>
  <p class="de-only">
    Es ist keine OWL-Inferenz nötig. Das Modul wird mit SHACL ohne Inferenz validiert
    (<code>grounds-shapes.ttl</code>). Der Namensraum <code>https://w3id.org/grounds#</code> ist von der
    Nachlass-Ontologie unabhängig, weil sich eine Aussage auf jede Ressource mit IRI beziehen kann. Status und
    Lückenarten sind Konzepte dieses Moduls, die mit <code>skos:exactMatch</code> oder <code>skos:closeMatch</code>
    auf ihre Entsprechungen im Findbuch-Kernmodell (<code>https://chpollin.github.io/findbuch#</code>) verweisen.
    Keine Klasse und keine Property ist Unterklasse oder Unterproperty eines Findbuch-Terms.
  </p>

</section>
'''
    gap_rows = ""
    for name, de, en, ex_de, ex_en in GAP_KINDS:
        gap_rows += (f"    <tr><td><code>grounds:gapKind-{name}</code></td><td>{bi(de, en)}</td>"
                     f"<td>{bi(ex_de, ex_en)}</td></tr>\n")
    not_knowing = f'''<section class="onto-section" id="not-knowing">
  <h2>{bi("Drei Arten des Nichtwissens", "Three kinds of not-knowing")}</h2>
  <p class="en-only">
    {term("Gap")} is an assertion that a layer-A value of a resource is not known. It carries no
    {term("object")} and no {term("value")} and names exactly one {term("gapKind")}. The three kinds are never
    merged on export.
  </p>
  <p class="de-only">
    {term("Gap")} ist eine Aussage, dass ein Wert aus Schicht A für eine Ressource nicht bekannt ist. Sie hat kein
    {term("object")} und kein {term("value")} und nennt genau eine {term("gapKind")}. Die drei Arten werden beim Export nie
    zusammengelegt.
  </p>
  <div class="table-scroll"><table class="prop-table grid">
    <tr><th>{bi("Wert", "Value")}</th><th>{bi("Bedeutung", "Meaning")}</th><th>{bi("Beispiel aus den SZD-Daten", "Example from the SZD data")}</th></tr>
{gap_rows}  </table></div>
</section>
'''
    rules = "".join(
        f'    <li>{bi(de, en)} <span class="src">{bi("Quelle:", "Source:")} '
        f'{"<code>grounds-shapes.ttl</code>" if src == "shapes" else term(src)}</span></li>\n'
        for de, en, src, _ in RULES
    )
    acceptance = f'''<section class="onto-section" id="acceptance">
  <h2>{bi("Wer bestätigt, verwirft und freigibt", "Who confirms, rejects and releases")}</h2>
  <p class="en-only">
    The status of an assertion takes one of the values of <code>grounds:StatusScheme</code>: <code>proposal</code>,
    <code>confirmedByRule</code>, <code>confirmed</code>, <code>doubted</code> and <code>rejected</code>.
    The SHACL shapes enforce the following rules.
  </p>
  <p class="de-only">
    Der Status einer Aussage hat einen der Werte aus <code>grounds:StatusScheme</code>: <code>proposal</code>,
    <code>confirmedByRule</code>, <code>confirmed</code>, <code>doubted</code> und <code>rejected</code>.
    Die SHACL-Shapes setzen die folgenden Regeln durch.
  </p>
  <ol>
{rules}  </ol>
</section>
'''
    points = "".join(f"    <li>{bi(de, en)}</li>\n" for de, en, _ in PROJECTION_POINTS)
    projection = f'''<section class="onto-section" id="projection">
  <h2>{bi("Projektionsregel nach Schicht A", "Projection rule into layer A")}</h2>
  <p class="en-only">
    The SPARQL CONSTRUCT query <code>materialise-confirmed.rq</code> projects layer B into layer A. It is
    deterministic and needs no reasoning.
  </p>
  <p class="de-only">
    Die SPARQL-CONSTRUCT-Abfrage <code>materialise-confirmed.rq</code> projiziert Schicht B nach Schicht A. Sie ist
    deterministisch und braucht keine Inferenz.
  </p>
  <ul>
{points}  </ul>
  <pre lang="en"><code>{escape(query_text.strip())}</code></pre>
  <p class="note"><a href="materialise-confirmed.rq">materialise-confirmed.rq</a></p>
</section>
'''
    return overview + not_knowing + acceptance + projection


# ---------------------------------------------------------------------------
# Page shell
# ---------------------------------------------------------------------------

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


def _sidebar(page: PageSpec, headers: dict[str, dict], side: list[tuple[str, str, str, list[URIRef]]],
             g: Graph, extra_links: list[tuple[str, str, str]]) -> str:
    html = '<nav class="onto-sidebar" aria-label="Navigation">\n'
    html += f'  <h3>{bi("Seiten", "Pages")}</h3>\n'
    for spec in PAGES:
        current = ' aria-current="page"' if spec.key == page.key else ""
        html += (f'  <a href="{spec.file}"{current}>{bi(escape(spec.short_de), escape(spec.short_en))} '
                 f'<span class="gloss">{escape(headers[spec.key]["version"])}</span></a>\n')
    html += f'  <h3>{bi("Auf dieser Seite", "On this page")}</h3>\n'
    html += f'  <a href="#overview">{bi("Überblick", "Overview")}</a>\n'
    for anchor, de, en in extra_links:
        html += f'  <a href="#{anchor}">{bi(escape(de), escape(en))}</a>\n'
    for sec_id, de, en, terms in side:
        is_class_section = sec_id.startswith("section-")
        if is_class_section:
            html += f'  <h3><a href="#{sec_id}">{bi(escape(de), escape(en))}</a></h3>\n'
            for t in terms:
                lab = labels_of(g, t)
                shown = localized({k: v for k, v in lab.items() if k in ("de", "en")}) or escape(local_name(t))
                html += f'  <a href="#{escape(local_name(t))}">{shown}</a>\n'
        else:
            html += (f'  <details><summary>{bi(escape(de), escape(en))} ({len(terms)})</summary>\n'
                     f'  <a href="#{sec_id}">{bi("Zum Abschnitt", "Go to section")}</a>\n')
            for t in terms:
                html += f'    <a href="#{escape(local_name(t))}">{escape(local_name(t))}</a>\n'
            html += "  </details>\n"
    html += '  <div class="download-links">\n'
    html += f'    <h3>{bi("Downloads", "Downloads")}</h3>\n'
    for file, de, en in DOWNLOADS:
        html += f'    <a href="{file}">{bi(escape(de), escape(en))}</a>\n'
    html += "  </div>\n</nav>\n"
    return html


def _page_switch(page: PageSpec, headers: dict[str, dict]) -> str:
    html = f'  <nav class="page-switch" aria-label="{escape("Ontology pages")}">\n'
    for spec in PAGES:
        current = ' aria-current="page"' if spec.key == page.key else ""
        html += (f'    <a href="{spec.file}"{current}><strong>{bi(escape(spec.short_de), escape(spec.short_en))} '
                 f'{escape(headers[spec.key]["version"])}</strong><code>{spec.prefix}:</code> '
                 f'{bi(escape(spec.blurb_de), escape(spec.blurb_en))}</a>\n')
    return html + "  </nav>\n"


def _json_ld(page: PageSpec, header: dict) -> str:
    title = header["title"]
    data = {
        "@context": "https://schema.org",
        "@type": "DefinedTermSet",
        "name": [{"@language": lang, "@value": text} for lang, text in sorted(title.items()) if lang],
        "description": [{"@language": lang, "@value": text} for lang, text in sorted(header["description"].items()) if lang],
        "url": BASE_URL if page.key == "szdo" else BASE_URL + page.file,
        "identifier": page.ontology_iri,
        "version": header["version"],
        "license": header["license"],
        "creator": header["creator"],
        "dateModified": header["modified"],
    }
    text = json.dumps(data, ensure_ascii=False, indent=2)
    return text.replace("</", "<\\/")


def build_page(site: Site, page: PageSpec, headers: dict[str, dict], query_text: str, shapes_text: str) -> str:
    g = site.graphs[page.key]
    header = headers[page.key]
    version = header["version"]
    terms_html, side = render_terms(site, page, g)

    extra_links: list[tuple[str, str, str]] = []
    if page.key == "szdo":
        prose = szdo_prose(version)
    elif page.key == "nachlass":
        prose = nachlass_prose(site, page, g, version)
        extra_links = [("extension-profile", "Wrapper und Säulen", "Wrappers and pillars")]
    else:
        _check_rules(g, shapes_text, query_text)
        prose = assertion_prose(site, page, g, version, query_text)
        extra_links = [("not-knowing", "Nichtwissen", "Not-knowing"),
                       ("acceptance", "Annahmeregeln", "Acceptance rules"),
                       ("projection", "Projektionsregel", "Projection rule")]
    notes = version_notes_section(header)
    if notes:
        extra_links.append(("version-notes", "Versionshinweise", "Version notes"))
    sidebar = _sidebar(page, headers, side, g, extra_links)

    title_de = header["title"].get("de") or header["title"].get("en", "")
    title_en = header["title"].get("en") or title_de
    page_title_de = f"{title_de} ({version})"
    page_title_en = f"{title_en} ({version})"
    description = header["description"].get("de") or header["description"].get("en", "")
    namespace_html = f'<code>{escape(page.namespace)}</code>'
    license_html = (f'<a href="{escape(header["license"])}" target="_blank" rel="noopener">CC BY 4.0</a>'
                    if header["license"].endswith("/by/4.0/") else escape(header["license"]))
    viz = ""
    if page.key == "szdo":
        viz = f'  <p><a href="visualize.html">{bi("Interaktive Visualisierung", "Interactive visualisation")}</a></p>\n'
    shown = PAGE_BADGES[page.key]
    badges = ('  <div class="badge-row">\n    '
              + " ".join(f'<span class="badge {cls}">{label}</span>' for label, cls in shown) + "\n  </div>\n")
    content = (
        '<main class="onto-content" id="main">\n'
        f'  <h1>{bi(escape(title_de), escape(title_en))}</h1>\n'
        f'  <div class="onto-version"><span>{bi("Version", "Version")} {escape(version)}</span>'
        f'<span>Namespace: {namespace_html}</span>'
        + (f'<span>{bi("Geändert", "Modified")} {escape(header["modified"])}</span>' if header["modified"] else "")
        + f'<span>{bi("Lizenz", "Licence")}: {license_html}</span></div>\n'
        + _page_switch(page, headers) + viz + badges + prose + notes + terms_html + "</main>\n"
    )
    json_ld = _json_ld(page, header)
    return f'''<!DOCTYPE html>
<html lang="de">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(page_title_de)}</title>
  <meta name="description" content="{escape(description)}">
  <link rel="alternate" type="text/turtle" href="{escape(page.ttl.name)}">
  <link rel="stylesheet" href="../css/szd-ontology.css">
  <link rel="stylesheet" href="ontology-pages.css">
  <script type="application/ld+json">
{json_ld}
  </script>
</head>
<body class="lang-de" data-title-de="{escape(page_title_de)}" data-title-en="{escape(page_title_en)}">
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
    {sidebar}
    {content}
  </div>

  <footer class="site-footer">
    <div class="footer-inner">
      <p>&copy; 2026 Stefan Zweig Digital | <a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener">CC-BY 4.0</a> | Generated from <a href="{escape(page.ttl.name)}">{escape(page.ttl.name)}</a></p>
    </div>
  </footer>
  <script>
{TOGGLE_JS}
  </script>
</body>
</html>
'''


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    print("SZDO Documentation Generator")
    print("=" * 40)

    print("[1/5] Parsing ontologies ...")
    graphs = {}
    for spec in PAGES:
        g = Graph()
        g.parse(str(spec.ttl), format="turtle")
        graphs[spec.key] = g
        print(f"       {spec.ttl.name}: {len(g)} triples")
    site = Site(graphs, {spec.key: declared_in(graphs[spec.key], spec) for spec in PAGES})
    headers = {spec.key: read_header(graphs[spec.key], spec) for spec in PAGES}
    query_text = PROJECTION_QUERY.read_text(encoding="utf-8")
    shapes_text = ASSERTION_SHAPES.read_text(encoding="utf-8")

    print("[2/5] Generating HTML pages ...")
    ONTO_DOCS_DIR.mkdir(parents=True, exist_ok=True)
    if not PAGES_CSS.exists():
        raise SystemExit(f"missing static stylesheet {PAGES_CSS}")
    for spec in PAGES:
        html = build_page(site, spec, headers, query_text, shapes_text)
        (ONTO_DOCS_DIR / spec.file).write_text(html, encoding="utf-8")
        print(f"       Written {ONTO_DOCS_DIR / spec.file}")

    print("[3/5] Copying Turtle and query files ...")
    for spec in PAGES:
        shutil.copy2(str(spec.ttl), str(ONTO_DOCS_DIR / spec.ttl.name))
    shutil.copy2(str(PROJECTION_QUERY), str(ONTO_DOCS_DIR / PROJECTION_QUERY.name))

    print("[4/5] Generating graph data ...")
    subprocess.run([sys.executable, str(Path(__file__).parent / "generate_graph.py")], check=True)

    print("[5/5] Generating JSON-LD ...")
    jsonld_str = graphs["szdo"].serialize(format="json-ld", indent=2)
    (ONTO_DOCS_DIR / "szd-ontology.jsonld").write_text(jsonld_str, encoding="utf-8")
    print(f"       Written {ONTO_DOCS_DIR / 'szd-ontology.jsonld'}")

    print("\nDone! Preview with: python -m http.server -d docs 8000")


if __name__ == "__main__":
    main()

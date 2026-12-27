"""
Stefan Zweig Digital Estate Ontology -- Validation Pipeline
==============================================================

Runs an 8-stage validation of szd-ontology.ttl, nachlass-ontology.ttl and grounds.ttl:
  1. Syntax check (rdflib parse of both ontologies, shapes, sample instances)
  2. Structural metrics and two-layer alignment (szdo: -> nachlass:)
  3. SHACL validation (szd-shapes.ttl) + non-vacuous instance-shape coverage +
     mis-typed cases of instance-negative-fixtures.ttl
  4. OWL 2 DL profile checks + OWL 2 RL deductive closure (owlrl) with
     RiC-O / CRM / LRM-ER external axioms + retired v1.2.0 identifier guard
  5. OntoClean rigidity and taxonomic category checks (over transitive subClassOf)
  6. Competency question SPARQL tests (both TBox schema and ABox data queries
     over the OWL-RL-inferred sample instance graph)
  7. Assertion layer: SHACL validation of the assertion files against
     grounds-shapes.ttl, the positive and negative cases of
     assertion-fixtures.ttl, and the projection materialise-confirmed.rq
  8. Glossary health diagnostics (non-blocking) and explicit validation scope

Usage:
    python ontology/validate.py
    python ontology/validate.py --verbose
"""

import argparse
import csv
import os
import sys
from collections import defaultdict
from pathlib import Path

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")

from rdflib import OWL, RDF, RDFS, Graph, Literal, Namespace, URIRef
from rdflib.collection import Collection
from rdflib.namespace import SKOS

# ---------------------------------------------------------------------------
# Namespaces and paths
# ---------------------------------------------------------------------------
SZDO = Namespace("https://gams.uni-graz.at/o:szd.ontology#")
SZDG = Namespace("https://gams.uni-graz.at/o:szd.glossar#")
NACHLASS = Namespace("https://w3id.org/nachlass#")
RICO = Namespace("https://www.ica.org/standards/RiC/ontology#")
LRM = Namespace("http://iflastandards.info/ns/lrm/lrmer/")
CRM = Namespace("http://www.cidoc-crm.org/cidoc-crm/")
GAMS = Namespace("https://gams.uni-graz.at/o:gams-ontology#")
DCTERMS = Namespace("http://purl.org/dc/terms/")
SH = Namespace("http://www.w3.org/ns/shacl#")
GROUNDS = Namespace("https://w3id.org/grounds#")

ONTOLOGY_DIR = Path(__file__).parent
ONTOLOGY_FILE = ONTOLOGY_DIR / "szd-ontology.ttl"
NACHLASS_FILE = ONTOLOGY_DIR / "nachlass-ontology.ttl"
SHAPES_FILE = ONTOLOGY_DIR / "szd-shapes.ttl"
SAMPLE_FILE = ONTOLOGY_DIR / "sample-instances.ttl"
INSTANCE_NEG_FIXTURES = ONTOLOGY_DIR / "instance-negative-fixtures.ttl"
ASSERTION_FILE = ONTOLOGY_DIR / "grounds.ttl"
ASSERTION_SHAPES_FILE = ONTOLOGY_DIR / "grounds-shapes.ttl"
ASSERTION_DATA_FILE = ONTOLOGY_DIR / "klawiter-assertions.ttl"
ANCHOR_ASSERTIONS = ONTOLOGY_DIR / "szd-anchor-assertions.ttl"
ASSERTION_FIXTURES = ONTOLOGY_DIR / "assertion-fixtures.ttl"
MATERIALISE_QUERY = ONTOLOGY_DIR / "materialise-confirmed.rq"
MIGRATION_FILE = ONTOLOGY_DIR / "migration-v2.csv"
GLOSSARY_FILE = ONTOLOGY_DIR.parent / "data" / "Glossary" / "szd-Glossary.xml"

INSTANCE_FILES = [SAMPLE_FILE, ASSERTION_DATA_FILE, ANCHOR_ASSERTIONS]

# Minimal external RiC-O / LRM-ER / CRM axioms relevant to our alignments,
# so OWL 2 RL deductive closure catches real cross-ontology contradictions
# without requiring live network downloads.
EXTERNAL_AXIOMS_TTL = """
@prefix rico: <https://www.ica.org/standards/RiC/ontology#> .
@prefix lrm:  <http://iflastandards.info/ns/lrm/lrmer/> .
@prefix crm:  <http://www.cidoc-crm.org/cidoc-crm/> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .

rico:RecordResource a owl:Class .
rico:RecordSet a owl:Class ; rdfs:subClassOf rico:RecordResource .
rico:Record a owl:Class ; rdfs:subClassOf rico:RecordResource .
rico:RecordPart a owl:Class .
rico:Instantiation a owl:Class .
rico:Agent a owl:Class .
rico:Person a owl:Class ; rdfs:subClassOf rico:Agent .
rico:CorporateBody a owl:Class ; rdfs:subClassOf rico:Agent .
rico:Place a owl:Class .

rico:Agent owl:disjointWith rico:Place .
rico:RecordResource owl:disjointWith rico:Agent .
rico:RecordResource owl:disjointWith rico:Place .

rico:includesOrIncluded a owl:ObjectProperty ;
    rdfs:domain rico:RecordSet ;
    rdfs:range rico:RecordResource ;
    owl:inverseOf rico:isOrWasIncludedIn .
rico:isOrWasIncludedIn a owl:ObjectProperty ;
    rdfs:domain rico:RecordResource ;
    rdfs:range rico:RecordSet ;
    owl:inverseOf rico:includesOrIncluded .
rico:hasOrHadInstantiation a owl:ObjectProperty ;
    rdfs:domain rico:RecordResource ;
    rdfs:range rico:Instantiation .
rico:hasOrHadHolder a owl:ObjectProperty ;
    rdfs:range rico:Agent .
rico:hasOrHadLocation a owl:ObjectProperty ;
    rdfs:range rico:Place .
rico:hasOrHadSubject a owl:ObjectProperty ;
    rdfs:domain rico:RecordResource .

lrm:E2 a owl:Class .
lrm:E3 a owl:Class .
lrm:E4 a owl:Class .
lrm:E5 a owl:Class .
[] a owl:AllDisjointClasses ;
    owl:members ( lrm:E2 lrm:E3 lrm:E4 lrm:E5 ) .
lrm:R2 a owl:ObjectProperty ;
    rdfs:domain lrm:E2 ;
    rdfs:range lrm:E3 .
lrm:R3 a owl:ObjectProperty ;
    rdfs:domain lrm:E3 ;
    rdfs:range lrm:E4 .
lrm:R4 a owl:ObjectProperty ;
    rdfs:domain lrm:E4 ;
    rdfs:range lrm:E5 .

crm:E5_Event a owl:Class .
crm:E7_Activity a owl:Class ; rdfs:subClassOf crm:E5_Event .
crm:E13_Attribute_Assignment a owl:Class ; rdfs:subClassOf crm:E7_Activity .
crm:E26_Physical_Feature a owl:Class .
crm:E25_Human-Made_Feature a owl:Class ; rdfs:subClassOf crm:E26_Physical_Feature .
crm:E39_Actor a owl:Class .
crm:E21_Person a owl:Class ; rdfs:subClassOf crm:E39_Actor .
crm:E74_Group a owl:Class ; rdfs:subClassOf crm:E39_Actor .
crm:E53_Place a owl:Class .
crm:E54_Dimension a owl:Class .
crm:E67_Birth a owl:Class ; rdfs:subClassOf crm:E5_Event .
crm:E69_Death a owl:Class ; rdfs:subClassOf crm:E5_Event .
"""

# W3C OWL 2 Datatype Map (OWL 2 Structural Specification §4)
OWL2_DATATYPE_MAP = {
    RDFS.Literal,
    URIRef("http://www.w3.org/1999/02/22-rdf-syntax-ns#PlainLiteral"),
    URIRef("http://www.w3.org/1999/02/22-rdf-syntax-ns#XMLLiteral"),
    URIRef("http://www.w3.org/2002/07/owl#real"),
    URIRef("http://www.w3.org/2002/07/owl#rational"),
    URIRef("http://www.w3.org/2001/XMLSchema#decimal"),
    URIRef("http://www.w3.org/2001/XMLSchema#integer"),
    URIRef("http://www.w3.org/2001/XMLSchema#nonNegativeInteger"),
    URIRef("http://www.w3.org/2001/XMLSchema#nonPositiveInteger"),
    URIRef("http://www.w3.org/2001/XMLSchema#positiveInteger"),
    URIRef("http://www.w3.org/2001/XMLSchema#negativeInteger"),
    URIRef("http://www.w3.org/2001/XMLSchema#long"),
    URIRef("http://www.w3.org/2001/XMLSchema#int"),
    URIRef("http://www.w3.org/2001/XMLSchema#short"),
    URIRef("http://www.w3.org/2001/XMLSchema#byte"),
    URIRef("http://www.w3.org/2001/XMLSchema#unsignedLong"),
    URIRef("http://www.w3.org/2001/XMLSchema#unsignedInt"),
    URIRef("http://www.w3.org/2001/XMLSchema#unsignedShort"),
    URIRef("http://www.w3.org/2001/XMLSchema#unsignedByte"),
    URIRef("http://www.w3.org/2001/XMLSchema#string"),
    URIRef("http://www.w3.org/2001/XMLSchema#normalizedString"),
    URIRef("http://www.w3.org/2001/XMLSchema#token"),
    URIRef("http://www.w3.org/2001/XMLSchema#language"),
    URIRef("http://www.w3.org/2001/XMLSchema#Name"),
    URIRef("http://www.w3.org/2001/XMLSchema#NCName"),
    URIRef("http://www.w3.org/2001/XMLSchema#NMTOKEN"),
    URIRef("http://www.w3.org/2001/XMLSchema#boolean"),
    URIRef("http://www.w3.org/2001/XMLSchema#hexBinary"),
    URIRef("http://www.w3.org/2001/XMLSchema#base64Binary"),
    URIRef("http://www.w3.org/2001/XMLSchema#anyURI"),
    URIRef("http://www.w3.org/2001/XMLSchema#dateTime"),
    URIRef("http://www.w3.org/2001/XMLSchema#dateTimeStamp"),
    URIRef("http://www.w3.org/2001/XMLSchema#double"),
    URIRef("http://www.w3.org/2001/XMLSchema#float"),
}

OWL2_BUILTIN_CLASSES = {OWL.Thing, OWL.Nothing}
OWL2_BUILTIN_ANNOTATIONS = {
    RDFS.label,
    RDFS.comment,
    RDFS.seeAlso,
    RDFS.isDefinedBy,
    OWL.versionInfo,
    OWL.deprecated,
    OWL.priorVersion,
    OWL.backwardCompatibleWith,
    OWL.incompatibleWith,
}
OWL2_STRUCTURAL_PREDICATES = {
    RDF.type,
    RDF.first,
    RDF.rest,
    RDFS.subClassOf,
    RDFS.subPropertyOf,
    RDFS.domain,
    RDFS.range,
    OWL.equivalentClass,
    OWL.equivalentProperty,
    OWL.disjointWith,
    OWL.inverseOf,
    OWL.members,
    OWL.imports,
    OWL.versionIRI,
    OWL.unionOf,
    OWL.onProperty,
    OWL.hasValue,
}

CQ_PREFIX_BLOCK = """
    PREFIX szdo:     <https://gams.uni-graz.at/o:szd.ontology#>
    PREFIX szdg:     <https://gams.uni-graz.at/o:szd.glossar#>
    PREFIX nachlass: <https://w3id.org/nachlass#>
    PREFIX rico:     <https://www.ica.org/standards/RiC/ontology#>
    PREFIX lrm:      <http://iflastandards.info/ns/lrm/lrmer/>
    PREFIX crm:      <http://www.cidoc-crm.org/cidoc-crm/>
    PREFIX owl:      <http://www.w3.org/2002/07/owl#>
    PREFIX rdf:      <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs:     <http://www.w3.org/2000/01/rdf-schema#>
    PREFIX skos:     <http://www.w3.org/2004/02/skos/core#>
    PREFIX dcterms:  <http://purl.org/dc/terms/>
"""

# SZD-specific properties that intentionally have no nachlass: superproperty.
SZD_ONLY_PROPERTIES = {
    SZDO.gamsIdentifier,
    SZDO.timePeriod,
    SZDO.correspondsToPID,
}


class ValidationResult:
    def __init__(self):
        self.errors = []
        self.warnings = []
        self.info = []

    def error(self, stage, msg):
        self.errors.append((stage, msg))

    def warn(self, stage, msg):
        self.warnings.append((stage, msg))

    def add_info(self, stage, msg):
        self.info.append((stage, msg))

    def print_report(self):
        print("\n" + "=" * 72)
        print("  SZDO VALIDATION REPORT")
        print("=" * 72)

        if self.info:
            print("\n--- INFO ---")
            for stage, msg in self.info:
                print(f"  [{stage}] {msg}")

        if self.warnings:
            print(f"\n--- WARNINGS ({len(self.warnings)}) ---")
            for stage, msg in self.warnings:
                print(f"  [{stage}] {msg}")

        if self.errors:
            print(f"\n--- ERRORS ({len(self.errors)}) ---")
            for stage, msg in self.errors:
                print(f"  [{stage}] {msg}")

        print("\n" + "-" * 72)
        print(f"  Total: {len(self.errors)} errors, {len(self.warnings)} warnings, {len(self.info)} info")
        if not self.errors:
            print("  PASS: Ontology validation succeeded")
        else:
            print("  FAIL: Ontology validation failed")
        print("-" * 72 + "\n")

        return len(self.errors) == 0


def local_name(uri):
    s = str(uri)
    if "#" in s:
        return s.split("#")[-1]
    return s.split("/")[-1]


def is_szdo(uri):
    return str(uri).startswith(str(SZDO))


def is_nachlass(uri):
    return str(uri).startswith(str(NACHLASS))


def is_project_term(uri):
    return is_szdo(uri) or is_nachlass(uri)


def is_deprecated(g, uri):
    return (uri, OWL.deprecated, Literal(True)) in g


def transitive_superclasses(g, cls):
    """Return all transitive rdfs:subClassOf targets of cls."""
    seen = set()
    stack = list(g.objects(cls, RDFS.subClassOf))
    while stack:
        cur = stack.pop()
        if cur not in seen:
            seen.add(cur)
            stack.extend(g.objects(cur, RDFS.subClassOf))
    return seen


def collect_disjoint_pairs(g):
    """Expand both pairwise owl:disjointWith and owl:AllDisjointClasses."""
    pairs = set()
    for a, b in g.subject_objects(OWL.disjointWith):
        if isinstance(a, URIRef) and isinstance(b, URIRef):
            pairs.add((a, b))
            pairs.add((b, a))
    for node in g.subjects(RDF.type, OWL.AllDisjointClasses):
        for lst in g.objects(node, OWL.members):
            members = [m for m in Collection(g, lst) if isinstance(m, URIRef)]
            for i, a in enumerate(members):
                for b in members[i + 1 :]:
                    pairs.add((a, b))
                    pairs.add((b, a))
    return pairs


# ---------------------------------------------------------------------------
# Stage 1: Syntax Check
# ---------------------------------------------------------------------------

def stage_syntax(result, verbose=False):
    print("\n[1/8] Syntax Check ...")
    g = Graph()
    for path in (ONTOLOGY_FILE, NACHLASS_FILE):
        if not path.exists():
            result.error("SYNTAX", f"Required ontology file missing: {path.name}")
            return None
        before = len(g)
        try:
            g.parse(str(path), format="turtle")
            result.add_info("SYNTAX", f"Parsed OK: {path.name} ({len(g) - before} triples)")
        except Exception as e:
            result.error("SYNTAX", f"Failed to parse {path.name}: {e}")
            return None

    for path in (SHAPES_FILE, SAMPLE_FILE):
        if not path.exists():
            result.error("SYNTAX", f"Required validation file missing: {path.name}")
            return None
        try:
            tmp = Graph()
            tmp.parse(str(path), format="turtle")
            result.add_info("SYNTAX", f"Parsed OK: {path.name} ({len(tmp)} triples)")
        except Exception as e:
            result.error("SYNTAX", f"Failed to parse {path.name}: {e}")
            return None

    return g


# ---------------------------------------------------------------------------
# Stage 2: Structural Metrics and Two-Layer Alignment
# ---------------------------------------------------------------------------

def stage_metrics(g, result, verbose=False):
    print("[2/8] Structural Metrics & Layer Alignment ...")

    classes = set(g.subjects(RDF.type, OWL.Class))
    obj_props = set(g.subjects(RDF.type, OWL.ObjectProperty))
    dat_props = set(g.subjects(RDF.type, OWL.DatatypeProperty))
    ann_props = set(g.subjects(RDF.type, OWL.AnnotationProperty))

    szdo_active_cls = [c for c in classes if is_szdo(c) and not is_deprecated(g, c)]
    nach_cls = [c for c in classes if is_nachlass(c)]
    szdo_active_obj = [p for p in obj_props if is_szdo(p) and not is_deprecated(g, p)]
    nach_obj = [p for p in obj_props if is_nachlass(p)]
    szdo_active_dat = [p for p in dat_props if is_szdo(p) and not is_deprecated(g, p)]
    nach_dat = [p for p in dat_props if is_nachlass(p)]

    result.add_info(
        "METRICS",
        f"Active OWL Classes: szdo={len(szdo_active_cls)}, nachlass={len(nach_cls)}",
    )
    result.add_info(
        "METRICS",
        f"Active ObjectProperties: szdo={len(szdo_active_obj)}, nachlass={len(nach_obj)}",
    )
    result.add_info(
        "METRICS",
        f"Active DatatypeProperties: szdo={len(szdo_active_dat)}, nachlass={len(nach_dat)}",
    )
    result.add_info("METRICS", f"AnnotationProperties: {len(ann_props)}")

    # Verify two-layer alignment: every active szdo: class reaches a declared
    # nachlass: class, and every shared active szdo: property aligns via
    # rdfs:subPropertyOf to a declared nachlass: property of the exact same kind.
    nach_cls_set = set(nach_cls)
    nach_obj_set = set(nach_obj)
    nach_dat_set = set(nach_dat)

    unaligned_cls = []
    for cls in szdo_active_cls:
        supers = transitive_superclasses(g, cls)
        nach_targets = [s for s in supers if is_nachlass(s)]
        if not nach_targets:
            unaligned_cls.append(local_name(cls))
        else:
            for t in nach_targets:
                if t not in nach_cls_set:
                    result.error("ALIGNMENT", f"{local_name(cls)} references undeclared nachlass: class {t}")
    if unaligned_cls:
        result.error(
            "ALIGNMENT",
            f"Active szdo: classes not aligned to nachlass:: {', '.join(sorted(unaligned_cls))}",
        )

    unaligned_props = []
    for prop in szdo_active_obj:
        if prop in SZD_ONLY_PROPERTIES:
            continue
        nach_targets = [s for s in g.objects(prop, RDFS.subPropertyOf) if is_nachlass(s)]
        if not nach_targets:
            unaligned_props.append(local_name(prop))
        else:
            for t in nach_targets:
                if t not in nach_obj_set:
                    result.error(
                        "ALIGNMENT",
                        f"ObjectProperty {local_name(prop)} aligns to {t}, which is not a declared nachlass: ObjectProperty",
                    )
    for prop in szdo_active_dat:
        if prop in SZD_ONLY_PROPERTIES:
            continue
        nach_targets = [s for s in g.objects(prop, RDFS.subPropertyOf) if is_nachlass(s)]
        if not nach_targets:
            unaligned_props.append(local_name(prop))
        else:
            for t in nach_targets:
                if t not in nach_dat_set:
                    result.error(
                        "ALIGNMENT",
                        f"DatatypeProperty {local_name(prop)} aligns to {t}, which is not a declared nachlass: DatatypeProperty",
                    )
    if unaligned_props:
        result.error(
            "ALIGNMENT",
            f"Active szdo: properties not aligned to nachlass:: {', '.join(sorted(unaligned_props))}",
        )
    else:
        result.add_info(
            "ALIGNMENT",
            "Two-layer alignment verified: all active szdo: classes and shared properties align to declared same-kind nachlass: terms.",
        )


# ---------------------------------------------------------------------------
# Stage 3: SHACL Validation + Non-Vacuous Instance-Shape Coverage
# ---------------------------------------------------------------------------

def _shacl_violations(data: Graph, shapes_file: Path) -> list[tuple[URIRef, str]]:
    """Run pyshacl with inference='none' and return violations as (focus, message) pairs."""
    from pyshacl import validate
    _, report, _ = validate(
        data_graph=data,
        shacl_graph=str(shapes_file),
        inference="none",
        abort_on_first=False,
    )
    found = []
    for node in report.subjects(RDF.type, SH.ValidationResult):
        if report.value(node, SH.resultSeverity) == SH.Violation:
            found.append((report.value(node, SH.focusNode), str(report.value(node, SH.resultMessage))))
    return found


def stage_shacl(g, result, verbose=False):
    print("[3/8] SHACL Validation ...")

    data = Graph()
    data += g
    data.parse(str(SAMPLE_FILE), format="turtle")

    try:
        from pyshacl import validate
    except ImportError:
        result.error("SHACL", "pyshacl not installed -- cannot run SHACL validation.")
        return

    try:
        conforms, results_graph, results_text = validate(
            data_graph=data,
            shacl_graph=str(SHAPES_FILE),
            inference="none",
            abort_on_first=False,
        )
    except Exception as e:
        result.error("SHACL", f"SHACL validation error: {e}")
        return

    # Always inspect ValidationResult nodes so sh:Warning items are reported
    # even when pySHACL returns conforms == True.
    warning_count = 0
    for report_node in results_graph.subjects(RDF.type, SH.ValidationResult):
        severity = list(results_graph.objects(report_node, SH.resultSeverity))
        message = list(results_graph.objects(report_node, SH.resultMessage))
        focus = list(results_graph.objects(report_node, SH.focusNode))
        sev_str = local_name(severity[0]) if severity else "?"
        msg_str = str(message[0]) if message else "?"
        focus_str = local_name(focus[0]) if focus else "?"
        if sev_str == "Violation":
            result.error("SHACL", f"{focus_str}: {msg_str}")
        else:
            warning_count += 1
            result.warn("SHACL", f"[{sev_str}] {focus_str}: {msg_str}")

    if conforms:
        result.add_info(
            "SHACL",
            f"All SHACL shapes conform ({warning_count} warnings).",
        )
    elif verbose:
        print(results_text[:2000])

    # Non-vacuous check: every instance shape targeting a szdo: class or
    # property must match at least one node in sample-instances.ttl.
    shapes_g = Graph()
    shapes_g.parse(str(SHAPES_FILE), format="turtle")
    sample_g = Graph()
    sample_g.parse(str(SAMPLE_FILE), format="turtle")

    # Compute RDFS subclass closure for instance typing check.
    inst_types = defaultdict(set)
    for s, o in sample_g.subject_objects(RDF.type):
        inst_types[s].add(o)
        inst_types[s].update(transitive_superclasses(g, o))

    vacuous = []
    for shape in shapes_g.subjects(RDF.type, SH.NodeShape):
        for tc in shapes_g.objects(shape, SH.targetClass):
            if is_szdo(tc):
                matched = [s for s, ts in inst_types.items() if tc in ts]
                if not matched:
                    vacuous.append(f"{local_name(shape)} (targetClass {local_name(tc)})")
        for to in shapes_g.objects(shape, SH.targetObjectsOf):
            if is_szdo(to):
                matched = list(sample_g.objects(None, to))
                if not matched:
                    vacuous.append(f"{local_name(shape)} (targetObjectsOf {local_name(to)})")

    if vacuous:
        result.error("SHACL", f"Vacuous instance shapes with 0 matched sample nodes: {', '.join(vacuous)}")
    else:
        result.add_info("SHACL", "All instance SHACL shapes executed against >=1 sample node.")

    # Stage 3b: negative instance fixtures proving RDFS-range masking is gone.
    if INSTANCE_NEG_FIXTURES.exists():
        neg_ns = "https://example.org/szd-instance-negative-fixture/"
        neg_graph = Graph()
        neg_graph += g
        neg_graph.parse(str(INSTANCE_NEG_FIXTURES), format="turtle")
        neg_violations = _shacl_violations(neg_graph, SHAPES_FILE)
        expects = {s: str(o) for s, o in neg_graph.subject_objects(URIRef(neg_ns + "expects"))}
        if not expects:
            result.error("SHACL", f"{INSTANCE_NEG_FIXTURES.name} defines no expected violations")
        for node, expected in sorted(expects.items()):
            if not any(focus == node and expected in message for focus, message in neg_violations):
                got = [m for f, m in neg_violations if f == node] or ["no violation"]
                result.error("SHACL", f"Negative fixture {local_name(node)} expected '{expected}', got {got}")
        for focus, message in neg_violations:
            if focus not in expects:
                result.error("SHACL", f"Negative fixture {local_name(focus)} unexpectedly violates: {message}")
        result.add_info(
            "SHACL",
            f"Negative instance fixtures ({INSTANCE_NEG_FIXTURES.name}): "
            f"{len(expects)} mis-typed cases rejected under inference='none'",
        )
    else:
        result.error("SHACL", f"Negative instance fixtures not found: {INSTANCE_NEG_FIXTURES.name}")


# ---------------------------------------------------------------------------
# Stage 4: OWL 2 DL Profile Checks + OWL 2 RL Deductive Closure with RiC-O
# ---------------------------------------------------------------------------

def _check_owl2_dl_profile(g, sample_g, result):
    """Check strict OWL 2 DL profile constraints on szdo:, nachlass:, and sample instances."""
    all_classes = set(g.subjects(RDF.type, OWL.Class))
    all_obj_props = set(g.subjects(RDF.type, OWL.ObjectProperty))
    all_dat_props = set(g.subjects(RDF.type, OWL.DatatypeProperty))
    all_ann_props = set(g.subjects(RDF.type, OWL.AnnotationProperty))

    classes = {c for c in all_classes if is_project_term(c)}
    obj_props = {p for p in all_obj_props if is_project_term(p)}
    dat_props = {p for p in all_dat_props if is_project_term(p)}
    ann_props = {p for p in all_ann_props if is_project_term(p)}
    bare_props = {
        p for p in g.subjects(RDF.type, RDF.Property)
        if is_project_term(p) and p not in (obj_props | dat_props | ann_props)
    }

    for p in sorted(bare_props, key=str):
        result.error("OWL2-DL", f"Untyped rdf:Property (illegal in OWL 2 DL): {p}")

    # Punning between disjoint property kinds or class/property
    for p in sorted(obj_props & dat_props, key=str):
        result.error("OWL2-DL", f"Property declared as both ObjectProperty and DatatypeProperty: {p}")
    for p in sorted((obj_props | dat_props) & ann_props, key=str):
        result.error("OWL2-DL", f"Property declared as both logical and AnnotationProperty: {p}")
    for x in sorted(classes & (obj_props | dat_props | ann_props), key=str):
        result.error("OWL2-DL", f"Term declared as both Class and Property: {x}")

    # Disallow subPropertyOf / equivalentProperty crossing ObjectProperty and DatatypeProperty
    for pred in (RDFS.subPropertyOf, OWL.equivalentProperty):
        for s, o in g.subject_objects(pred):
            if (s in all_obj_props and o in all_dat_props) or (s in all_dat_props and o in all_obj_props):
                result.error(
                    "OWL2-DL",
                    f"Property axiom {local_name(pred)} crosses ObjectProperty/DatatypeProperty: {s} -> {o}",
                )

    # W3C OWL 2 Datatype Map check on all DatatypeProperty ranges and typed literals
    for p in all_dat_props:
        for r in g.objects(p, RDFS.range):
            if isinstance(r, URIRef) and r not in OWL2_DATATYPE_MAP:
                result.error("OWL2-DL", f"Datatype {r} on {p} is outside the W3C OWL 2 Datatype Map")

    for label_src, src_g in (("ontology", g), ("sample-instances", sample_g)):
        for s, p, o in src_g:
            if isinstance(o, Literal) and o.datatype is not None and o.language is None:
                if o.datatype not in OWL2_DATATYPE_MAP:
                    result.error(
                        "OWL2-DL",
                        f"Literal datatype {o.datatype} in {label_src} ({s} {local_name(p)}) is outside the W3C OWL 2 Datatype Map",
                    )

    # Disallow rdfs:Resource as domain or range (OWL 2 DL requires owl:Thing or class expr)
    for pred in (RDFS.domain, RDFS.range):
        for s in g.subjects(pred, RDFS.Resource):
            if is_project_term(s):
                result.error("OWL2-DL", f"{s} uses rdfs:Resource as {local_name(pred)} (use owl:Thing)")

    # Disallow fabricated LRM-ER local names (must use E2..E5)
    bad_lrm = {LRM.Work, LRM.Expression, LRM.Manifestation, LRM.Item}
    for s, p, o in g:
        if o in bad_lrm:
            result.error("OWL2-DL", f"{s} references non-existent LRM-ER IRI {o} (use lrm:E2..E5)")

    # Disallow SKOS concept individuals as rdfs:range
    for s, o in g.subject_objects(RDFS.range):
        if is_project_term(s) and str(o).startswith(str(SZDG)):
            result.error(
                "OWL2-DL",
                f"{s} uses SKOS concept individual {o} as rdfs:range (use skos:Concept + SHACL)",
            )

    # OWL 2 Syntax §5.8.1: external classes, object properties, and annotation
    # properties referenced in axioms must be explicitly declared.
    declared_classes = all_classes | OWL2_BUILTIN_CLASSES
    declared_obj_props = all_obj_props
    declared_dat_props = all_dat_props
    declared_ann_props = all_ann_props | OWL2_BUILTIN_ANNOTATIONS

    for pred in (RDFS.subClassOf, OWL.equivalentClass, OWL.disjointWith):
        for s, o in g.subject_objects(pred):
            for term in (s, o):
                if isinstance(term, URIRef) and term not in declared_classes:
                    result.error("OWL2-DL", f"Undeclared class in {local_name(pred)}: {term}")

    for p in all_obj_props:
        for d in g.objects(p, RDFS.domain):
            if isinstance(d, URIRef) and d not in declared_classes:
                result.error("OWL2-DL", f"Undeclared domain class on {p}: {d}")
        for r in g.objects(p, RDFS.range):
            if isinstance(r, URIRef) and r not in declared_classes:
                result.error("OWL2-DL", f"Undeclared range class on {p}: {r}")
        for sup in list(g.objects(p, RDFS.subPropertyOf)) + list(g.objects(p, OWL.equivalentProperty)) + list(g.objects(p, OWL.inverseOf)):
            if isinstance(sup, URIRef) and sup not in declared_obj_props:
                result.error("OWL2-DL", f"Undeclared ObjectProperty referenced by {p}: {sup}")

    for p in all_dat_props:
        for d in g.objects(p, RDFS.domain):
            if isinstance(d, URIRef) and d not in declared_classes:
                result.error("OWL2-DL", f"Undeclared domain class on {p}: {d}")
        for sup in list(g.objects(p, RDFS.subPropertyOf)) + list(g.objects(p, OWL.equivalentProperty)):
            if isinstance(sup, URIRef) and sup not in declared_dat_props:
                result.error("OWL2-DL", f"Undeclared DatatypeProperty referenced by {p}: {sup}")

    for s, p, o in g:
        if p in OWL2_STRUCTURAL_PREDICATES or p in declared_ann_props:
            continue
        # Object property assertions on the module's own SKOS concepts and schemes.
        if p in declared_obj_props and {SKOS.Concept, SKOS.ConceptScheme} & set(g.objects(s, RDF.type)):
            continue
        result.error("OWL2-DL", f"Undeclared annotation predicate in ontology: {p} (on {s})")

    # Full DFS cycle detection across all rdfs:subClassOf edges
    all_proj_classes = [c for c in classes if not is_deprecated(g, c)]
    for cls in all_proj_classes:
        if cls in transitive_superclasses(g, cls):
            result.error("OWL2-DL", f"Circular rdfs:subClassOf cycle detected involving {cls}")

    # Inverse symmetry
    for prop in obj_props:
        if is_deprecated(g, prop):
            continue
        for inv in g.objects(prop, OWL.inverseOf):
            if (inv, OWL.inverseOf, prop) not in g:
                result.error("OWL2-DL", f"{prop} declares owl:inverseOf {inv} without symmetric inverse")

    # Retired v1.2.0 identifiers
    if not MIGRATION_FILE.exists():
        result.error("OWL2-DL", f"Mapping file not found: {MIGRATION_FILE.name}")
    else:
        with MIGRATION_FILE.open(encoding="utf-8") as f:
            retired = {URIRef(row["old_iri"]) for row in csv.DictReader(f)}
        check_g = Graph()
        check_g += g
        for inst_file in INSTANCE_FILES:
            if inst_file.exists():
                check_g.parse(str(inst_file), format="turtle")
        used = {t for triple in check_g for t in triple if isinstance(t, URIRef)}
        for uri in sorted(retired & used, key=str):
            result.error("OWL2-DL", f"Retired v1.2.0 identifier still used: {uri}")


def _run_owlrl_consistency(g, sample_g, extra_axioms_ttl=None):
    """Expand OWL 2 RL closure with external RiC-O/LRM/CRM axioms and return
    a list of inconsistency descriptions plus the expanded graph."""
    import owlrl

    expanded = Graph()
    expanded += g
    expanded += sample_g
    expanded.parse(data=EXTERNAL_AXIOMS_TTL, format="turtle")
    if extra_axioms_ttl:
        expanded.parse(data=extra_axioms_ttl, format="turtle")

    owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(expanded)

    issues = []
    # Check owl:Nothing
    for s in expanded.subjects(RDF.type, OWL.Nothing):
        issues.append(f"Resource typed owl:Nothing: {s}")

    # Check AllDisjointClasses and owl:disjointWith clashes on every typed instance
    disjoint_pairs = collect_disjoint_pairs(expanded)
    types_by_node = defaultdict(set)
    for s, o in expanded.subject_objects(RDF.type):
        if isinstance(o, URIRef) and o != OWL.Class:
            types_by_node[s].add(o)

    seen_clashes = set()
    for node, node_types in types_by_node.items():
        if OWL.Class in node_types or OWL.ObjectProperty in node_types:
            continue
        tlist = sorted(node_types, key=str)
        for i, a in enumerate(tlist):
            for b in tlist[i + 1 :]:
                if (a, b) in disjoint_pairs:
                    key = (str(node), str(a), str(b))
                    if key not in seen_clashes:
                        seen_clashes.add(key)
                        issues.append(
                            f"Disjoint class clash on {node}: both {local_name(a)} and {local_name(b)}"
                        )

    return issues, expanded


def stage_owl_checks(g, result, verbose=False):
    print("[4/8] OWL 2 DL Profile & OWL 2 RL Reasoner Consistency ...")
    sample_g = Graph()
    sample_g.parse(str(SAMPLE_FILE), format="turtle")

    _check_owl2_dl_profile(g, sample_g, result)

    try:
        issues, expanded = _run_owlrl_consistency(g, sample_g)
    except ImportError:
        result.error("OWL2-RL", "owlrl not installed -- cannot run deductive closure check.")
        return None
    except Exception as e:
        result.error("OWL2-RL", f"OWL 2 RL reasoning error: {e}")
        return None

    if issues:
        for issue in issues[:20]:
            result.error("OWL2-RL", issue)
    else:
        result.add_info(
            "OWL2-RL",
            f"OWL 2 RL deductive closure with RiC-O/LRM/CRM axioms is consistent ({len(expanded)} inferred triples).",
        )

    # Self-test guard: verify our reasoner actually catches a RiC-O contradiction
    # if szdo:location (range szdo:Location, an agent) is made a place property again.
    planted = """
        @prefix szdo: <https://gams.uni-graz.at/o:szd.ontology#> .
        @prefix rico: <https://www.ica.org/standards/RiC/ontology#> .
        @prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
        szdo:location rdfs:subPropertyOf rico:hasOrHadLocation .
    """
    planted_issues, _ = _run_owlrl_consistency(g, sample_g, extra_axioms_ttl=planted)
    if not planted_issues:
        result.error("OWL2-RL", "Reasoner self-test failed: planted RiC-O disjointness clash was not detected.")
    elif verbose:
        result.add_info("OWL2-RL", f"Reasoner self-test caught planted RiC-O clash ({len(planted_issues)} violations).")

    return expanded


# ---------------------------------------------------------------------------
# Stage 5: Real OntoClean Taxonomy Checks (Graph Traversal)
# ---------------------------------------------------------------------------

def stage_ontoclean(g, result, verbose=False):
    print("[5/8] OntoClean Taxonomy & Category Checks ...")

    # Rigid (+R) entity classes vs anti-rigid (~R) role classes
    rigid_classes = {
        SZDO.Person, SZDO.Organisation, SZDO.Estate, SZDO.Collection,
        SZDO.Record, SZDO.Manuscript, SZDO.Typescript, SZDO.CarbonCopyTypescript,
        SZDO.Notebook, SZDO.Ensemble, SZDO.GalleyProof, SZDO.CorrespondenceItem,
        SZDO.BundleOfCorrespondence, SZDO.Autograph, SZDO.Book,
        SZDO.PersonalDocument, SZDO.WorkIndexEntry, SZDO.Expression,
        SZDO.Manifestation, SZDO.Item, SZDO.Place, SZDO.GeographicalPlace,
        SZDO.Location, SZDO.Event, SZDO.BiographicalEvent, SZDO.ProvenanceEvent,
        SZDO.ProvenanceFeatureInstance, SZDO.DigitalObject, SZDO.METSObject,
        SZDO.IIIFManifest, SZDO.Facsimile,
        NACHLASS.Person, NACHLASS.Organisation, NACHLASS.Estate,
        NACHLASS.Collection, NACHLASS.Record, NACHLASS.Work, NACHLASS.Expression,
        NACHLASS.Manifestation, NACHLASS.Item, NACHLASS.Place,
        NACHLASS.GeographicalPlace, NACHLASS.Repository, NACHLASS.Event,
        NACHLASS.ProvenanceEvent, NACHLASS.ProvenanceFeatureInstance,
    }
    # Deprecated since 2.2.0 / 0.4.0, kept as tagged classes so that no rigid
    # class is placed below them again.
    anti_rigid_classes = {
        SZDO.PlaceOfOrigin,
        NACHLASS.PlaceOfOrigin,
    }

    all_classes = set(g.subjects(RDF.type, OWL.Class))
    for cls in rigid_classes | anti_rigid_classes:
        if cls not in all_classes:
            result.error("ONTOCLEAN", f"Tagged class missing from ontology: {cls}")

    # Rule 1: No rigid class (+R) may be a subclass of an anti-rigid class (~R)
    for rcls in rigid_classes:
        supers = transitive_superclasses(g, rcls)
        bad = supers & anti_rigid_classes
        if bad:
            result.error(
                "ONTOCLEAN",
                f"Rigidity violation: rigid class {local_name(rcls)} is subClassOf anti-rigid {[local_name(b) for b in bad]}",
            )

    # Rule 2: Category boundaries (guard against past taxonomic errors)
    forbidden_subsumptions = [
        (SZDO.Extent, SZDO.Record, "Extent is a Dimension (crm:E54_Dimension), not an archival Record"),
        (NACHLASS.Extent, NACHLASS.Record, "nachlass:Extent is a Dimension, not a Record"),
        (SZDO.Enclosure, SZDO.Record, "Enclosure is a rico:RecordPart, not a standalone Record"),
        (NACHLASS.Enclosure, NACHLASS.Record, "nachlass:Enclosure is a rico:RecordPart, not a Record"),
        (SZDO.ProvenanceFeatureInstance, CRM.E13_Attribute_Assignment, "ProvenanceFeatureInstance is a physical feature (E26), not an E13 assertion event"),
        (NACHLASS.ProvenanceFeatureInstance, CRM.E13_Attribute_Assignment, "nachlass:ProvenanceFeatureInstance is a physical feature (E26), not E13"),
        (SZDO.ScholarlyEvent, SZDO.BiographicalEvent, "Posthumous ScholarlyEvent is an Event, not a BiographicalEvent"),
        (NACHLASS.ScholarlyEvent, NACHLASS.BiographicalEvent, "nachlass:ScholarlyEvent is an Event, not a BiographicalEvent"),
        (SZDO.PublicationEvent, SZDO.BiographicalEvent, "PublicationEvent (including posthumous editions) is an Event, not a BiographicalEvent"),
        (NACHLASS.PublicationEvent, NACHLASS.BiographicalEvent, "nachlass:PublicationEvent is an Event, not a BiographicalEvent"),
    ]
    for sub, sup, reason in forbidden_subsumptions:
        if sup in transitive_superclasses(g, sub):
            result.error("ONTOCLEAN", f"Category error: {sub} rdfs:subClassOf+ {sup} ({reason})")

    result.add_info(
        "ONTOCLEAN",
        f"Verified rigidity and category boundaries over {len(rigid_classes)} rigid and {len(anti_rigid_classes)} anti-rigid classes.",
    )


# ---------------------------------------------------------------------------
# Stage 6: Competency Question Tests (TBox Schema + ABox Inferred Data)
# ---------------------------------------------------------------------------

def stage_competency_questions(g, expanded_g, result, verbose=False):
    print("[6/8] Competency Question Tests (TBox + ABox Data) ...")

    tbox_cqs = [
        ("CQ-T01", "WEMI uses official IFLA LRM-ER IRIs (E2-E5) and R2/R3/R4", """
            ASK {
                szdo:WorkIndexEntry rdfs:subClassOf lrm:E2 , nachlass:Work .
                szdo:Expression rdfs:subClassOf lrm:E3 , nachlass:Expression .
                szdo:Manifestation rdfs:subClassOf lrm:E4 , nachlass:Manifestation .
                szdo:Item rdfs:subClassOf lrm:E5 , nachlass:Item .
                szdo:hasExpression rdfs:subPropertyOf lrm:R2 .
                szdo:isEmbodiedIn rdfs:subPropertyOf lrm:R3 .
                szdo:hasItem rdfs:subPropertyOf lrm:R4 .
            }
        """),
        ("CQ-T02", "RiC-O alignments use subPropertyOf (not conflicting equivalentProperty)", """
            ASK {
                szdo:contains rdfs:subPropertyOf rico:includesOrIncluded .
                szdo:isPartOf rdfs:subPropertyOf rico:isOrWasIncludedIn .
                szdo:hasDigitalObject rdfs:subPropertyOf rico:hasOrHadInstantiation .
                szdo:location rdfs:subPropertyOf rico:hasOrHadHolder .
                FILTER NOT EXISTS { szdo:location rdfs:subPropertyOf rico:hasOrHadLocation }
                FILTER NOT EXISTS { szdo:contains owl:equivalentProperty rico:includesOrIncluded }
                FILTER NOT EXISTS { szdo:isPartOf owl:equivalentProperty rico:isOrWasIncludedIn }
                FILTER NOT EXISTS { szdo:location owl:equivalentProperty rico:hasOrHadHolder }
            }
        """),
        ("CQ-T03", "szdo:language is owl:ObjectProperty and szdo:languageLabel is owl:DatatypeProperty", """
            ASK {
                szdo:language a owl:ObjectProperty ; rdfs:subPropertyOf nachlass:language .
                szdo:languageLabel a owl:DatatypeProperty ; rdfs:subPropertyOf nachlass:languageLabel .
            }
        """),
        ("CQ-T04", "szdo:name is an active canonical DatatypeProperty aligned to nachlass:name", """
            ASK {
                szdo:name a owl:DatatypeProperty ; rdfs:subPropertyOf nachlass:name .
                FILTER NOT EXISTS { szdo:name owl:deprecated true }
            }
        """),
        ("CQ-T05", "szdo:EssayCollection carries live PID o:szd.aufsatzablage", """
            ASK {
                szdo:EssayCollection szdo:correspondsToPID "o:szd.aufsatzablage" .
            }
        """),
        ("CQ-T07", "Date evidence and certainty moved from the object to the assertion layer", """
            ASK {
                szdo:dateEvidence owl:deprecated true . szdo:certainty owl:deprecated true .
                nachlass:dateEvidence owl:deprecated true . nachlass:certainty owl:deprecated true .
            }
        """),
        ("CQ-T06", "SZDO imports nachlass: and aligns core properties", """
            ASK {
                <https://gams.uni-graz.at/o:szd.ontology> owl:imports <https://w3id.org/nachlass> .
                szdo:author rdfs:subPropertyOf nachlass:author .
                szdo:sender rdfs:subPropertyOf nachlass:sender .
                szdo:location rdfs:subPropertyOf nachlass:isHeldAt .
                szdo:signature rdfs:subPropertyOf nachlass:shelfmark .
            }
        """),
    ]

    abox_cqs = [
        ("CQ-A01", "Which collections does the estate comprise?", """
            ASK { ?estate a nachlass:Estate ; nachlass:contains ?col . ?col a nachlass:Collection . }
        """),
        ("CQ-A02", "Which manuscript witnesses exist for a work (via generic nachlass:)?", """
            ASK { ?w a nachlass:Work ; nachlass:hasManuscriptWitness ?r . ?r a nachlass:Record . }
        """),
        ("CQ-A03", "Full WEMI traversal: Work -> Expression -> Manifestation -> Item", """
            ASK {
                ?w a lrm:E2 ; szdo:hasExpression ?e .
                ?e a lrm:E3 ; szdo:isEmbodiedIn ?m .
                ?m a lrm:E4 ; szdo:hasItem ?i .
                ?i a lrm:E5 .
            }
        """),
        ("CQ-A04", "Can a work carry multiple genre classes (BiographicalWork + HistoricalWork)?", """
            ASK { ?w a szdo:BiographicalWork , szdo:HistoricalWork . }
        """),
        ("CQ-A05", "Provenance chain and physical provenance feature on a library book", """
            ASK {
                ?b a szdo:Book ;
                   szdo:hasProvenance ?pe ;
                   szdo:hasProvenanceFeature ?pf .
                ?pe a crm:E7_Activity ; szdo:previousOwner ?prev .
                ?pf a crm:E26_Physical_Feature ; szdo:hasFeatureType ?ft .
            }
        """),
        ("CQ-A06", "Scribal hand on the carrier of a record, its holder (an agent) and shelfmark", """
            ASK {
                ?r a szdo:Record ;
                   nachlass:hasInstantiation ?carrier ;
                   szdo:location ?holder ;
                   szdo:signature ?sig .
                ?carrier szdo:scribalHand ?p .
                ?holder a rico:Agent .
                FILTER NOT EXISTS { ?holder a rico:Place }
            }
        """),
        ("CQ-A07", "Klawiter Manifestation with language URI and typed Person blank node via szdo:name", """
            ASK {
                ?m a szdo:Manifestation ;
                   szdo:dateOfPublication ?y ;
                   szdo:language ?lang ;
                   szdo:translator ?t .
                ?t a szdo:Person ; szdo:name ?tname .
                FILTER(isIRI(?lang))
            }
        """),
        ("CQ-A08", "Corporate Organisation acting as correspondence sender and publisher", """
            ASK {
                ?org a szdo:Organisation ; szdo:name ?oname .
                ?cor a szdo:CorrespondenceItem ; szdo:sender ?org .
                ?m a szdo:Manifestation ; szdo:hasPublisher ?org .
            }
        """),
        ("CQ-A09", "A correspondence bundle is a record set and not itself a record", """
            ASK {
                ?b a szdo:BundleOfCorrespondence , rico:RecordSet .
                FILTER NOT EXISTS { ?b a szdo:Record }
            }
        """),
        ("CQ-A10", "Extent and Enclosure exist without being typed as archival Records", """
            ASK {
                ?ext a szdo:Extent ; a crm:E54_Dimension .
                ?enc a szdo:Enclosure ; a rico:RecordPart .
                FILTER NOT EXISTS { ?ext a szdo:Record }
                FILTER NOT EXISTS { ?enc a szdo:Record }
            }
        """),
        ("CQ-A11", "Where was a record written? The place of origin is a plain geographical place", """
            ASK { ?r a szdo:Record ; szdo:hasPlaceOfOrigin ?p . ?p a szdo:GeographicalPlace . }
        """),
        ("CQ-A12", "ScholarlyEvent is an Event without being a BiographicalEvent", """
            ASK {
                ?ev a szdo:ScholarlyEvent , szdo:Event .
                FILTER NOT EXISTS { ?ev a szdo:BiographicalEvent }
            }
        """),
        ("CQ-A13", "Secondary literature links to a work via isSubjectOf", """
            ASK { ?w a szdo:WorkIndexEntry ; szdo:isSubjectOf ?sec . ?sec a szdo:SecondaryLiterature . }
        """),
        ("CQ-A14", "Active participants (partyInvolved via subPropertyOf) are distinct from affectedPerson", """
            ASK {
                ?r1 a szdo:Record ; szdo:partyInvolved ?active .
                ?r2 a szdo:Record ; szdo:affectedPerson ?affected .
                FILTER NOT EXISTS { ?r2 szdo:partyInvolved ?affected }
            }
        """),
        ("CQ-A15", "Translation expression chain (isTranslationOf -> isEmbodiedIn) and uncoded languageLabel fallback", """
            ASK {
                ?eRo a lrm:E3 ; szdo:isTranslationOf ?eDe ; szdo:isEmbodiedIn ?mRo .
                ?eDe a lrm:E3 ; szdo:isEmbodiedIn ?mDe .
                ?mUnc a szdo:Manifestation ; szdo:languageLabel ?lbl .
                FILTER(?mRo != ?mDe)
            }
        """),
    ]

    passed = 0
    failed = 0
    for cid, label, query in tbox_cqs:
        try:
            ok = bool(g.query(CQ_PREFIX_BLOCK + query).askAnswer)
        except Exception as e:
            result.error("CQ", f"{cid}: Query error -- {e}")
            failed += 1
            continue
        if ok:
            passed += 1
            if verbose:
                result.add_info("CQ", f"{cid} PASS: {label}")
        else:
            result.error("CQ", f"{cid} FAIL: {label}")
            failed += 1

    target_g = expanded_g if expanded_g is not None else g
    for cid, label, query in abox_cqs:
        try:
            ok = bool(target_g.query(CQ_PREFIX_BLOCK + query).askAnswer)
        except Exception as e:
            result.error("CQ", f"{cid}: Query error -- {e}")
            failed += 1
            continue
        if ok:
            passed += 1
            if verbose:
                result.add_info("CQ", f"{cid} PASS: {label}")
        else:
            result.error("CQ", f"{cid} FAIL: {label}")
            failed += 1

    result.add_info("CQ", f"Competency Questions: {passed}/{passed + failed} passed ({len(tbox_cqs)} TBox + {len(abox_cqs)} ABox)")


# ---------------------------------------------------------------------------
# Stage 7: Assertion layer
# ---------------------------------------------------------------------------

_EWA_NON_ASSERTION_TURTLE = """
@prefix grounds:      <https://w3id.org/grounds#> .
@prefix nachlass: <https://w3id.org/nachlass#> .
@prefix szdo:     <https://gams.uni-graz.at/o:szd.ontology#> .
@prefix prov:     <http://www.w3.org/ns/prov#> .
@prefix owl:      <http://www.w3.org/2002/07/owl#> .
@prefix rdfs:     <http://www.w3.org/2000/01/rdf-schema#> .
@prefix ewa:      <https://example.org/ewa-non-assertion-test/> .

ewa:ArchivalGap a owl:Class ;
    rdfs:subClassOf grounds:Gap .

ewa:person a prov:Person ; rdfs:label "EWA reviewer" .
ewa:llm a grounds:LLMAgent ; rdfs:label "EWA LLM agent" .
ewa:unvalidated-rule a grounds:RuleProgram ; rdfs:label "EWA unvalidated matcher" .

ewa:llm-run a grounds:Run ; prov:wasAssociatedWith ewa:llm .
ewa:rule-run a grounds:Run ; prov:wasAssociatedWith ewa:unvalidated-rule .

# 1. Object proposal
ewa:prop-obj a grounds:Assertion ;
    grounds:about ewa:rec-1 ; grounds:property nachlass:hasBibliographicRecord ; grounds:object ewa:bib-1 ;
    grounds:status grounds:status-proposal ; prov:wasGeneratedBy ewa:llm-run .

# 2. Literal proposal
ewa:prop-lit a grounds:Assertion ;
    grounds:about ewa:rec-1 ; grounds:property szdo:when ; grounds:value "1937-10-26" ;
    grounds:status grounds:status-proposal ; prov:wasGeneratedBy ewa:llm-run .

# 3. Doubted assertion (reviewed by person with doubts)
ewa:doubted-1 a grounds:Assertion ;
    grounds:about ewa:rec-2 ; grounds:property szdo:when ; grounds:value "1934-02-29" ;
    grounds:status grounds:status-doubted ; prov:wasGeneratedBy ewa:llm-run .
ewa:rev-doubted a grounds:Review ; grounds:reviews ewa:doubted-1 ; grounds:verdict grounds:doubts ;
    prov:wasAssociatedWith ewa:person .

# 4. Rejected assertion (reviewed by person with rejects)
ewa:rejected-1 a grounds:Assertion ;
    grounds:about ewa:rec-2 ; grounds:property szdo:when ; grounds:value "1934-03-01" ;
    grounds:status grounds:status-rejected ; prov:wasGeneratedBy ewa:llm-run .
ewa:rev-rejected a grounds:Review ; grounds:reviews ewa:rejected-1 ; grounds:verdict grounds:rejects ;
    prov:wasAssociatedWith ewa:person .

# 5. Gaps: notChecked, noResult, absenceStated (proposal + confirmed), plus Gap subclass
ewa:gap-not-checked a grounds:Gap ;
    grounds:about ewa:rec-3 ; grounds:property szdo:previousOwner ;
    grounds:gapKind grounds:gapKind-notChecked ;
    grounds:status grounds:status-proposal ; prov:wasGeneratedBy ewa:rule-run .

ewa:gap-no-result a grounds:Gap ;
    grounds:about ewa:rec-3 ; grounds:property szdo:when ;
    grounds:gapKind grounds:gapKind-noResult ;
    grounds:status grounds:status-proposal ; prov:wasGeneratedBy ewa:rule-run .

ewa:gap-absence-proposal a grounds:Gap ;
    grounds:about ewa:rec-3 ; grounds:property szdo:enclosures ;
    grounds:gapKind grounds:gapKind-absenceStated ;
    grounds:status grounds:status-proposal ; prov:wasGeneratedBy ewa:llm-run .

ewa:gap-absence-confirmed a grounds:Gap ;
    grounds:about ewa:rec-4 ; grounds:property szdo:enclosures ;
    grounds:gapKind grounds:gapKind-absenceStated ;
    grounds:status grounds:status-confirmed ; prov:wasGeneratedBy ewa:llm-run .
ewa:rev-gap-confirmed a grounds:Review ; grounds:reviews ewa:gap-absence-confirmed ; grounds:verdict grounds:supports ;
    prov:wasAssociatedWith ewa:person .

ewa:gap-subclass-confirmed a ewa:ArchivalGap ;
    grounds:about ewa:rec-4 ; grounds:property szdo:when ;
    grounds:gapKind grounds:gapKind-absenceStated ;
    grounds:status grounds:status-confirmed ; prov:wasGeneratedBy ewa:llm-run .
ewa:rev-gap-sub-confirmed a grounds:Review ; grounds:reviews ewa:gap-subclass-confirmed ; grounds:verdict grounds:supports ;
    prov:wasAssociatedWith ewa:person .

# 6. Unvalidated RuleProgram proposal
ewa:unvalidated-rule-prop a grounds:Assertion ;
    grounds:about ewa:rec-5 ; grounds:property nachlass:hasBibliographicRecord ; grounds:object ewa:bib-2 ;
    grounds:status grounds:status-proposal ; prov:wasGeneratedBy ewa:rule-run .

# 7. LLM-reviewed-only proposals (supports, doubts, rejects)
ewa:llm-sup a grounds:Assertion ;
    grounds:about ewa:rec-6 ; grounds:property szdo:when ; grounds:value "1938-01" ;
    grounds:status grounds:status-proposal ; prov:wasGeneratedBy ewa:llm-run .
ewa:rev-llm-sup a grounds:Review ; grounds:reviews ewa:llm-sup ; grounds:verdict grounds:supports ;
    prov:wasAssociatedWith ewa:llm .

ewa:llm-dbt a grounds:Assertion ;
    grounds:about ewa:rec-6 ; grounds:property szdo:when ; grounds:value "1938-02" ;
    grounds:status grounds:status-proposal ; prov:wasGeneratedBy ewa:llm-run .
ewa:rev-llm-dbt a grounds:Review ; grounds:reviews ewa:llm-dbt ; grounds:verdict grounds:doubts ;
    prov:wasAssociatedWith ewa:llm .

ewa:llm-rej a grounds:Assertion ;
    grounds:about ewa:rec-6 ; grounds:property szdo:when ; grounds:value "1938-03" ;
    grounds:status grounds:status-proposal ; prov:wasGeneratedBy ewa:llm-run .
ewa:rev-llm-rej a grounds:Review ; grounds:reviews ewa:llm-rej ; grounds:verdict grounds:rejects ;
    prov:wasAssociatedWith ewa:llm .

# 8. Confirmed date range (earliest + latest)
ewa:confirmed-range a grounds:Assertion ;
    grounds:about ewa:rec-7 ; grounds:property szdo:when ;
    grounds:earliest "1937-10-01" ; grounds:latest "1937-10-31" ;
    grounds:status grounds:status-confirmed ; prov:wasGeneratedBy ewa:llm-run .
ewa:rev-range a grounds:Review ; grounds:reviews ewa:confirmed-range ; grounds:verdict grounds:supports ;
    prov:wasAssociatedWith ewa:person .
"""


def _stage_non_assertion_regression(module: Graph, query: str, result: ValidationResult) -> None:
    """7d: EWA/Conjectures zero-leak non-assertion regression test."""
    ewa = Graph()
    ewa += module
    ewa.parse(data=_EWA_NON_ASSERTION_TURTLE, format="turtle")
    violations = _shacl_violations(ewa, ASSERTION_SHAPES_FILE)
    for focus, message in violations:
        result.error("ASSERT", f"7d EWA regression SHACL violation on {local_name(focus)}: {message}")
    projected = list(ewa.query(query))
    if projected:
        result.error(
            "ASSERT",
            f"7d EWA regression leak: expected 0 projected triples, got {len(projected)}: {projected[:3]}",
        )
    if not violations and not projected:
        result.add_info(
            "ASSERT",
            "7d EWA/Conjectures non-assertion regression: 0 SHACL violations, 0 triples projected",
        )


def stage_assertions(g, result, verbose=False):
    print("[7/8] Assertion layer ...")
    for f in (ASSERTION_FILE, ASSERTION_SHAPES_FILE, ASSERTION_DATA_FILE,
              ANCHOR_ASSERTIONS, ASSERTION_FIXTURES, MATERIALISE_QUERY):
        if not f.exists():
            result.error("ASSERT", f"File not found: {f.name}")
            return
    module = Graph()
    module.parse(str(ASSERTION_FILE), format="turtle")
    module += g
    query = MATERIALISE_QUERY.read_text(encoding="utf-8")

    # 7a: the generated Klawiter assertions and the sample instances conform,
    # and 0 triples project into layer A (none are confirmed).
    data = Graph()
    data += module
    data.parse(str(ASSERTION_DATA_FILE), format="turtle")
    if SAMPLE_FILE.exists():
        data.parse(str(SAMPLE_FILE), format="turtle")
    violations = _shacl_violations(data, ASSERTION_SHAPES_FILE)
    for focus, message in violations:
        result.error("ASSERT", f"{local_name(focus)}: {message}")
    n_assert = len(set(data.subjects(RDF.type, URIRef(GROUNDS + "Assertion"))))
    n_gap = len(set(data.subjects(RDF.type, URIRef(GROUNDS + "Gap"))))
    n_projected = len(data.query(query))
    if n_projected != 0:
        result.error("ASSERT", f"{ASSERTION_DATA_FILE.name}: expected 0 projected triples, got {n_projected}")
    result.add_info("ASSERT", f"{ASSERTION_DATA_FILE.name}: {n_assert} assertions, {n_gap} gaps, "
                              f"{len(violations)} violations")
    result.add_info("ASSERT", f"{ASSERTION_DATA_FILE.name}: {n_projected} triples projected into layer A (asserted == 0)")

    # 7b: each fx:invalid-* raises the violation its fx:expects names, and
    # nothing else raises one.
    fx_ns = "https://example.org/grounds-fixture/"
    fx = Graph()
    fx += module
    fx.parse(str(ASSERTION_FIXTURES), format="turtle")
    violations = _shacl_violations(fx, ASSERTION_SHAPES_FILE)
    expects = {s: str(o) for s, o in fx.subject_objects(URIRef(fx_ns + "expects"))}
    if not expects:
        result.error("ASSERT", "Fixtures define no expected violations")
    for node, expected in sorted(expects.items()):
        if not any(focus == node and expected in message for focus, message in violations):
            got = [m for f, m in violations if f == node] or ["no violation"]
            result.error("ASSERT", f"Fixture {local_name(node)} expected '{expected}', got {got}")
    for focus, message in violations:
        if focus not in expects:
            result.error("ASSERT", f"Fixture {local_name(focus)} unexpectedly violates: {message}")

    # 7c: projection over the conforming fixtures, compared with full IRIs.
    valid = Graph()
    for t in fx:
        if t[0] not in expects:
            valid.add(t)
    projected = {f"{s} {p} {o}" for s, p, o in valid.query(query)}
    expected = {str(o) for o in fx.objects(URIRef(fx_ns + "projects"), RDFS.comment)}
    if projected != expected:
        result.error("ASSERT", f"Projection of fixtures: missing {sorted(expected - projected)}, "
                               f"unexpected {sorted(projected - expected)}")
    else:
        result.add_info("ASSERT", f"Fixtures: {len(expects)} invalid cases rejected as specified, "
                                  f"{len(expected)} triples projected")

    # 7d: EWA/Conjectures zero-leak non-assertion regression test.
    _stage_non_assertion_regression(module, query, result)

    # 7e: real-data SZD anchor assertions conform and project 0 triples.
    anchors = Graph()
    anchors += module
    anchors.parse(str(ANCHOR_ASSERTIONS), format="turtle")
    anchor_violations = _shacl_violations(anchors, ASSERTION_SHAPES_FILE)
    for focus, message in anchor_violations:
        result.error("ASSERT", f"{ANCHOR_ASSERTIONS.name} {local_name(focus)}: {message}")
    anchor_projected = len(anchors.query(query))
    if anchor_projected != 0:
        result.error("ASSERT", f"{ANCHOR_ASSERTIONS.name}: expected 0 projected triples, got {anchor_projected}")
    n_anchor_a = len(set(anchors.subjects(RDF.type, URIRef(GROUNDS + "Assertion"))))
    n_anchor_g = len(set(anchors.subjects(RDF.type, URIRef(GROUNDS + "Gap"))))
    result.add_info(
        "ASSERT",
        f"{ANCHOR_ASSERTIONS.name}: {n_anchor_a} assertions, {n_anchor_g} gaps, "
        f"{len(anchor_violations)} violations, {anchor_projected} triples projected (asserted == 0)",
    )


# ---------------------------------------------------------------------------
# Stage 8: Glossary Health Check (Non-Blocking) & Explicit Validation Scope
# ---------------------------------------------------------------------------

def stage_glossary_and_scope(result, verbose=False):
    print("[8/8] Glossary Diagnostics & Scope ...")

    if GLOSSARY_FILE.exists():
        try:
            gl = Graph()
            gl.parse(str(GLOSSARY_FILE), format="xml")
            concepts = set(gl.subjects(RDF.type, SKOS.Concept))
            result.add_info("GLOSSARY", f"Parsed {GLOSSARY_FILE.name}: {len(concepts)} skos:Concept entries")

            # Known GAMS-coupled glossary defects reported as warnings (non-blocking)
            bad_scheme = list(gl.subjects(RDF.type, URIRef(str(SKOS) + "Schema")))
            if bad_scheme:
                result.warn(
                    "GLOSSARY",
                    "szd-Glossary.xml uses non-standard skos:Schema (kept while szd-static.xsl matches //skos:Schema).",
                )
            for top in gl.objects(None, SKOS.hasTopConcept):
                if top not in concepts:
                    result.warn("GLOSSARY", f"Dangling skos:hasTopConcept in szd-Glossary.xml: {top}")
        except Exception as e:
            result.warn("GLOSSARY", f"Could not parse {GLOSSARY_FILE.name}: {e}")

    result.add_info(
        "SCOPE",
        "Validated: nachlass-ontology.ttl, szd-ontology.ttl, grounds.ttl, szd-shapes.ttl, grounds-shapes.ttl, sample-instances.ttl and the assertion files (strict OWL 2 DL profile + OWL 2 RL ABox closure over sample instances with RiC-O/LRM-ER/CRM axioms; uninstantiated TBox classes are not tableau-checked).",
    )
    result.add_info(
        "SCOPE",
        "Not claimed: live GAMS szd-TORDF.xsl output is a legacy v0.x search projection tested by local-test-build/test/tordf.*.mjs; no assertion is confirmed by a person yet.",
    )


def main():
    parser = argparse.ArgumentParser(description="SZDO Ontology Validation Pipeline")
    parser.add_argument("--verbose", "-v", action="store_true", help="Show detailed output")
    args = parser.parse_args()

    result = ValidationResult()

    g = stage_syntax(result, args.verbose)
    if g is None:
        result.print_report()
        sys.exit(1)

    stage_metrics(g, result, args.verbose)
    stage_shacl(g, result, args.verbose)
    expanded_g = stage_owl_checks(g, result, args.verbose)
    stage_ontoclean(g, result, args.verbose)
    stage_competency_questions(g, expanded_g, result, args.verbose)
    stage_assertions(g, result, args.verbose)
    stage_glossary_and_scope(result, args.verbose)

    ok = result.print_report()
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()

"""
Reproducible OWL-RL Alignment & Consistency Checker for SZDO and Nachlass-Ontologie.

Regime: script pipeline (flat script inside ontology/, sharing rdflib and owlrl
with ontology/validate.py; never installed as a package).

Purpose and data flow:
Loads the local ontology modules (nachlass-ontology.ttl, szd-ontology.ttl,
nachlass-assertion.ttl), optional external reference vocabularies (RiC-O 1.1,
IFLA LRMer, CIDOC CRM 7.1.3) verified by pinned SHA-256 digests, sample instance
data, and a dedicated Probe ABox covering all v2.0.0/v2.1.1 alignments. Runs a
canary self-test to prove OWL-RL contradiction detection is active, expands the
combined graph under owlrl.OWLRL_Semantics, inspects all three contradiction
channels (owlrl ERRNS.error, rdf:type owl:Nothing, rdfs:subClassOf owl:Nothing),
and verifies both positive alignment inferences and negative type-bleed guards.

Usage:
    python -X utf8 ontology/check_alignment_owlrl.py --fetch
    python -X utf8 ontology/check_alignment_owlrl.py
    python -X utf8 ontology/check_alignment_owlrl.py --local-only
    python -X utf8 ontology/check_alignment_owlrl.py --cache-dir path/to/cache

Design decisions:
- Uses stdlib urllib.request (no extra HTTP dependency) with an identifying
  project User-Agent, explicit timeout, skip-if-exists caching, atomic
  Path.replace writes, and strict SHA-256 verification on every cached or fetched
  external vocabulary.
- Checks all three OWL-RL contradiction channels because owlrl records disjoint
  class violations via ERRNS.error as well as owl:Nothing typing/subsumption.
"""

from __future__ import annotations

import argparse
import hashlib
import sys
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

import owlrl
from owlrl.Namespaces import ERRNS
from rdflib import OWL, RDF, RDFS, Graph, Namespace, URIRef

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

ONTO_DIR = Path(__file__).parent
DEFAULT_CACHE_DIR = ONTO_DIR / ".vocab-cache"
USER_AGENT = "SZD-ontology-owlrl-checker/1.0 (https://github.com/chpollin/SZD)"
HTTP_TIMEOUT_SECONDS = 60

SZDO = Namespace("https://gams.uni-graz.at/o:szd.ontology#")
NACHLASS = Namespace("https://w3id.org/nachlass#")
RICO = Namespace("https://www.ica.org/standards/RiC/ontology#")
LRM = Namespace("http://iflastandards.info/ns/lrm/lrmer/")
CRM = Namespace("http://www.cidoc-crm.org/cidoc-crm/")
PROBE = Namespace("https://example.org/szd-owlrl-probe/")


@dataclass(frozen=True)
class ExternalVocab:
    name: str
    filename: str
    url: str
    rdf_format: str
    sha256: str


EXTERNAL_VOCABS: tuple[ExternalVocab, ...] = (
    ExternalVocab(
        name="RiC-O 1.1",
        filename="RiC-O_1-1.rdf",
        url="https://www.ica.org/standards/RiC/RiC-O_1-1.rdf",
        rdf_format="xml",
        sha256="885422d9a3603789b61198087e252cb88839705cfbbfebcc2510d0b16bf13ccd",
    ),
    ExternalVocab(
        name="IFLA LRMer",
        filename="lrmer.ttl",
        url="http://iflastandards.info/ns/lrm/lrmer.ttl",
        rdf_format="turtle",
        sha256="aa66e044b8c88be95b384affb7f2491e1ba4fb6437b78633ff8400417edbd1b2",
    ),
    ExternalVocab(
        name="CIDOC CRM 7.1.3",
        filename="CIDOC_CRM_v7.1.3.rdf",
        url="https://cidoc-crm.org/rdfs/7.1.3/CIDOC_CRM_v7.1.3.rdf",
        rdf_format="xml",
        sha256="3f9c634092e34f65927ea73b6ac232cda724da927dd93ff9efb8624cfff562d2",
    ),
)

LOCAL_MODULES: tuple[Path, ...] = (
    ONTO_DIR / "nachlass-ontology.ttl",
    ONTO_DIR / "szd-ontology.ttl",
    ONTO_DIR / "nachlass-assertion.ttl",
    ONTO_DIR / "sample-instances.ttl",
)

PROBE_ABOX_TURTLE = """
@prefix szdo:     <https://gams.uni-graz.at/o:szd.ontology#> .
@prefix nachlass: <https://w3id.org/nachlass#> .
@prefix rico:     <https://www.ica.org/standards/RiC/ontology#> .
@prefix skos:     <http://www.w3.org/2004/02/skos/core#> .
@prefix dcterms:  <http://purl.org/dc/terms/> .
@prefix xsd:      <http://www.w3.org/2001/XMLSchema#> .
@prefix probe:    <https://example.org/szd-owlrl-probe/> .

# Archival hierarchy
probe:estate a szdo:Estate ;
    szdo:contains probe:col-works , probe:col-corr , probe:col-bib , probe:col-thema .

probe:col-works a szdo:WorksCollection .
probe:col-corr  a szdo:CorrespondenceCollection .
probe:col-bib   a szdo:LibraryCollection .
probe:col-thema a szdo:ThematicCollection .

probe:ensemble-1 a szdo:Ensemble ;
    szdo:isPartOf probe:col-works ;
    szdo:containsRecord probe:ms-1 .

probe:ms-1 a szdo:Manuscript ;
    szdo:isPartOf probe:ensemble-1 , probe:col-thema ;
    nachlass:hasInstantiation probe:inst-1 ;
    szdo:hasDigitalObject probe:facs-1 ;
    szdo:relationToWork probe:work-1 ;
    szdo:affectedPerson probe:person-montaigne ;
    szdo:location probe:repo-salzburg ;
    szdo:hasPlaceOfOrigin probe:place-london ;
    szdo:hasProvenance probe:prov-event-1 ;
    szdo:enclosures probe:encl-1 ;
    szdo:extent probe:ext-1 ;
    szdo:dateOfCreation "1941-05" .

probe:inst-1 a nachlass:Instantiation ;
    nachlass:instantiationKind nachlass:typescript ;
    szdo:scribalHand probe:person-scribe ;
    szdo:hasProvenanceFeature probe:stamp-1 ;
    szdo:dateOfCreation "1941-05-06" .

probe:book-1 a szdo:Book ;
    szdo:isPartOf probe:col-bib ;
    szdo:location probe:repo-salzburg ;
    szdo:hasProvenance probe:prov-event-1 ;
    szdo:hasProvenanceFeature probe:stamp-1 .

probe:bundle-1 a szdo:BundleOfCorrespondence ;
    szdo:isPartOf probe:col-corr ;
    szdo:sender probe:org-publisher ;
    szdo:receiver probe:person-zweig .

probe:facs-1 a szdo:Facsimile .
probe:mets-1 a szdo:METSObject ; szdo:hasFacsimile probe:facs-1 .
probe:iiif-1 a szdo:IIIFManifest ; szdo:hasFacsimile probe:facs-1 .

probe:encl-1 a szdo:Enclosure .
probe:ext-1 a szdo:Extent ; szdo:leafCount 4 .

# WEMI + LRMer + secondary literature
probe:work-1 a szdo:FictionalWork ;
    szdo:author probe:person-zweig ;
    szdo:hasExpression probe:expr-orig ;
    szdo:hasManifestation probe:manif-1 ;
    szdo:hasPart probe:work-part ;
    szdo:isSubjectOf probe:sec-lit ;
    nachlass:hasBibliographicRecord probe:bib-rec-1 .

probe:work-part a szdo:EssayisticWork .

probe:work-adapted a szdo:DramaticWork ;
    szdo:isAdaptationOf probe:work-1 .

probe:expr-orig a szdo:Expression .
probe:expr-trans a szdo:Expression ;
    szdo:isTranslationOf probe:expr-orig ;
    szdo:translator probe:person-translator .

probe:manif-1 a szdo:Manifestation ;
    szdo:hasItem probe:book-1 ;
    szdo:hasPublisher probe:org-publisher ;
    szdo:hasPublicationPlace probe:place-london ;
    szdo:dateOfPublication "1919" .

probe:manif-reprint a szdo:Manifestation ;
    szdo:isReprintOf probe:manif-1 .

probe:sec-lit a szdo:SecondaryLiterature .
probe:bib-rec-1 a dcterms:BibliographicResource .

# Agents, repositories, places
probe:person-zweig a szdo:Person ; szdo:surname "Zweig" .
probe:person-scribe a szdo:Person ; szdo:surname "Altmann" .
probe:person-translator a szdo:Person ; szdo:surname "Paul" .
probe:person-montaigne a szdo:Person ; szdo:surname "Montaigne" .
probe:org-publisher a szdo:Organisation .
probe:repo-salzburg a szdo:Location ;
    rico:agentHasOrHadLocation probe:place-salzburg .
probe:place-salzburg a szdo:GeographicalPlace .
probe:place-london a szdo:GeographicalPlace .

# Events and provenance
probe:bio-1 a szdo:Birth ;
    szdo:when "1881-11-28" ;
    szdo:hasPlace probe:place-salzburg ;
    szdo:concernsPerson probe:person-zweig .

probe:prov-event-1 a szdo:ProvenanceEvent ;
    szdo:previousOwner probe:person-zweig ;
    szdo:subsequentOwner probe:repo-salzburg .

probe:stamp-1 a szdo:ProvenanceFeatureInstance ;
    szdo:hasFeatureType probe:concept-stamp .

probe:concept-stamp a skos:Concept .
"""


@dataclass
class CheckReport:
    errors: list[str] = field(default_factory=list)
    info: list[str] = field(default_factory=list)


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _ensure_external_vocab(vocab: ExternalVocab, cache_dir: Path, allow_fetch: bool) -> Path:
    """Return verified local cache path for an external vocabulary, fetching if allowed."""
    dest = cache_dir / vocab.filename
    if not dest.exists():
        if not allow_fetch:
            raise FileNotFoundError(
                f"Cached vocabulary missing: {dest}. Re-run with --fetch (or use --local-only)."
            )
        cache_dir.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(vocab.url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=HTTP_TIMEOUT_SECONDS) as resp:
            payload = resp.read()
        tmp = dest.with_suffix(dest.suffix + ".tmp")
        tmp.write_bytes(payload)
        tmp.replace(dest)
    actual_sha = _sha256_file(dest)
    if actual_sha != vocab.sha256:
        raise ValueError(
            f"SHA-256 mismatch for {vocab.name} ({dest}): "
            f"expected {vocab.sha256}, got {actual_sha}"
        )
    return dest


def _collect_contradictions(g: Graph) -> list[str]:
    """Inspect all three OWL-RL contradiction channels on an expanded graph."""
    findings: list[str] = []
    for s, _p, o in g.triples((None, ERRNS.error, None)):
        findings.append(f"ERRNS.error on {s}: {o}")
    for s in g.subjects(RDF.type, OWL.Nothing):
        findings.append(f"rdf:type owl:Nothing on {s}")
    for s in g.subjects(RDFS.subClassOf, OWL.Nothing):
        if s != OWL.Nothing:
            findings.append(f"rdfs:subClassOf owl:Nothing on {s}")
    return sorted(findings)


def _run_canary_self_test(report: CheckReport) -> None:
    """Prove OWL-RL contradiction detection fires on a known disjointness violation."""
    canary = Graph()
    canary.parse(str(ONTO_DIR / "nachlass-ontology.ttl"), format="turtle")
    canary.parse(str(ONTO_DIR / "szd-ontology.ttl"), format="turtle")
    bad = URIRef(str(PROBE) + "canary-person-and-org")
    canary.add((bad, RDF.type, SZDO.Person))
    canary.add((bad, RDF.type, SZDO.Organisation))
    owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(canary)
    hits = _collect_contradictions(canary)
    if not hits:
        report.errors.append(
            "Canary self-test FAILED: owlrl did not flag disjoint Person/Organisation instance"
        )
    else:
        report.info.append(f"Canary self-test PASS ({len(hits)} contradiction signal(s) detected)")


def _check_type_bleed_and_inferences(g: Graph, external_loaded: bool, report: CheckReport) -> None:
    """Verify negative type-bleed guards and positive alignment entailments."""
    # Negative type-bleed assertions: none of these may become rico:Record.
    must_not_be_record = (
        ("WorksCollection", PROBE["col-works"]),
        ("CorrespondenceCollection", PROBE["col-corr"]),
        ("LibraryCollection", PROBE["col-bib"]),
        ("WorkIndexEntry", PROBE["work-1"]),
        ("Ensemble", PROBE["ensemble-1"]),
        ("BundleOfCorrespondence", PROBE["bundle-1"]),
        ("Estate", PROBE["estate"]),
    )
    for label, node in must_not_be_record:
        if (node, RDF.type, RICO.Record) in g:
            report.errors.append(f"Type bleed: {label} ({node}) inferred as rico:Record")

    # Location must be an Agent, never a Place.
    repo = PROBE["repo-salzburg"]
    if (repo, RDF.type, RICO.Place) in g:
        report.errors.append("Type bleed: szdo:Location inferred as rico:Place")
    if (repo, RDF.type, CRM["E53_Place"]) in g:
        report.errors.append("Type bleed: szdo:Location inferred as crm:E53_Place")
    if (repo, RDF.type, RICO.Agent) not in g:
        report.errors.append("Missing entailment: szdo:Location not inferred as rico:Agent")

    # Organisation sender must never become a Person.
    org = PROBE["org-publisher"]
    if (org, RDF.type, SZDO.Person) in g or (org, RDF.type, RICO.Person) in g:
        report.errors.append("Type bleed: Organisation sender inferred as Person")

    # Digital surrogate container documents must never become rico:Instantiation.
    for label, node in (("METSObject", PROBE["mets-1"]), ("IIIFManifest", PROBE["iiif-1"])):
        if (node, RDF.type, RICO.Instantiation) in g:
            report.errors.append(f"Type bleed: {label} inferred as rico:Instantiation")

    # ProvenanceFeatureInstance must be crm:E25_Human-Made_Feature, never crm:E13.
    stamp = PROBE["stamp-1"]
    if (stamp, RDF.type, CRM["E25_Human-Made_Feature"]) not in g:
        report.errors.append(
            "Missing entailment: ProvenanceFeatureInstance not inferred as crm:E25_Human-Made_Feature"
        )
    if (stamp, RDF.type, CRM["E13_Attribute_Assignment"]) in g:
        report.errors.append(
            "Type bleed: ProvenanceFeatureInstance inferred as crm:E13_Attribute_Assignment"
        )

    # Positive property alignment entailments (active in both local and full modes).
    expected_triples: list[tuple[str, tuple[URIRef, URIRef, URIRef]]] = [
        ("isTranslationOf -> lrm:R24", (PROBE["expr-trans"], LRM.R24, PROBE["expr-orig"])),
        ("isReprintOf -> lrm:R27i", (PROBE["manif-reprint"], LRM.R27i, PROBE["manif-1"])),
        ("hasPublisher -> lrm:R7", (PROBE["manif-1"], LRM.R7, PROBE["org-publisher"])),
        ("isSubjectOf -> lrm:R12i", (PROBE["work-1"], LRM.R12i, PROBE["sec-lit"])),
        ("isAdaptationOf -> lrm:R22", (PROBE["work-adapted"], LRM.R22, PROBE["work-1"])),
        ("scribalHand -> rico:hasCreator", (PROBE["inst-1"], RICO.hasCreator, PROBE["person-scribe"])),
        ("hasProvenanceFeature -> crm:P56_bears_feature", (PROBE["book-1"], CRM["P56_bears_feature"], PROBE["stamp-1"])),
        ("hasFeatureType -> crm:P2_has_type", (PROBE["stamp-1"], CRM["P2_has_type"], PROBE["concept-stamp"])),
    ]
    if external_loaded:
        expected_triples.extend([
            ("CRM entailment E25 -> E26", (PROBE["stamp-1"], RDF.type, CRM["E26_Physical_Feature"])),
            ("LRM entailment R12i range -> E2", (PROBE["sec-lit"], RDF.type, LRM.E2)),
            ("LRM entailment R7 range -> E6", (PROBE["org-publisher"], RDF.type, LRM.E6)),
        ])
    for desc, triple in expected_triples:
        if triple not in g:
            report.errors.append(f"Missing alignment entailment ({desc}): {triple}")

    report.info.append(
        f"Alignment & type-bleed guards checked ({len(must_not_be_record) + 6} negative, "
        f"{len(expected_triples)} positive entailments)"
    )


def _load_graph(cache_dir: Path, fetch: bool, local_only: bool, report: CheckReport) -> Graph:
    """Assemble local ontologies, optional external vocabularies, and the Probe ABox."""
    g = Graph()
    for path in LOCAL_MODULES:
        if not path.exists():
            raise FileNotFoundError(f"Required local ontology file missing: {path}")
        before = len(g)
        g.parse(str(path), format="turtle")
        report.info.append(f"Loaded local {path.name}: +{len(g) - before} triples")

    before_probe = len(g)
    g.parse(data=PROBE_ABOX_TURTLE, format="turtle")
    report.info.append(f"Loaded Probe ABox: +{len(g) - before_probe} triples")

    if local_only:
        report.info.append("External vocabularies skipped (--local-only mode)")
        return g

    for vocab in EXTERNAL_VOCABS:
        cached = _ensure_external_vocab(vocab, cache_dir, allow_fetch=fetch)
        before = len(g)
        g.parse(str(cached), format=vocab.rdf_format)
        report.info.append(
            f"Loaded {vocab.name} ({vocab.filename}, sha256 verified): +{len(g) - before} triples"
        )
    return g


def run_check(cache_dir: Path, fetch: bool, local_only: bool) -> CheckReport:
    """Execute the full OWL-RL consistency and alignment verification."""
    report = CheckReport()
    _run_canary_self_test(report)
    g = _load_graph(cache_dir, fetch=fetch, local_only=local_only, report=report)
    raw_triples = len(g)
    owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g)
    report.info.append(f"OWL-RL closure expanded graph: {raw_triples} -> {len(g)} triples")

    contradictions = _collect_contradictions(g)
    for finding in contradictions:
        report.errors.append(f"OWL-RL contradiction: {finding}")
    if not contradictions:
        report.info.append(
            "All 3 OWL-RL contradiction channels clean (ERRNS.error=0, rdf:type owl:Nothing=0, "
            "rdfs:subClassOf owl:Nothing=0)"
        )

    _check_type_bleed_and_inferences(g, external_loaded=not local_only, report=report)
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Reproducible OWL-RL alignment and consistency checker for SZDO + nachlass-ontology."
    )
    parser.add_argument(
        "--fetch",
        action="store_true",
        help="Download missing external standard vocabularies (RiC-O 1.1, LRMer, CIDOC CRM 7.1.3) into cache.",
    )
    parser.add_argument(
        "--cache-dir",
        type=Path,
        default=DEFAULT_CACHE_DIR,
        help=f"Directory for cached external vocabularies (default: {DEFAULT_CACHE_DIR}).",
    )
    parser.add_argument(
        "--local-only",
        action="store_true",
        help="Run OWL-RL check on local ontologies and Probe ABox only (skip external vocabularies).",
    )
    args = parser.parse_args(argv)

    try:
        report = run_check(cache_dir=args.cache_dir, fetch=args.fetch, local_only=args.local_only)
    except Exception as exc:
        print(f"FEHLER: {exc}", file=sys.stderr)
        return 1

    print("=" * 72)
    print("  SZDO / NACHLASS OWL-RL ALIGNMENT REPORT")
    print("=" * 72)
    for line in report.info:
        print(f"  [OK] {line}")
    if report.errors:
        print("\n--- ERRORS ---")
        for err in report.errors:
            print(f"  [FEHLER] {err}", file=sys.stderr)
        print("-" * 72)
        print(f"  OWL-RL alignment check FAILED ({len(report.errors)} error(s))")
        return 1

    print("-" * 72)
    print("  OWL-RL alignment check PASSED (0 errors)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

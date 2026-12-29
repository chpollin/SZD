"""
Checks of the merged ontology variant (script pipeline, shares rdflib, pyshacl and owlrl with ../validate.py).

    python -X utf8 check_variant.py model
    python -X utf8 check_variant.py assertions
    python -X utf8 check_variant.py data   --rdf <dir> [<dir> ...] --vocab <dir>
    python -X utf8 check_variant.py reason --rdf <dir> [<dir> ...] --vocab <dir>

model       OWL 2 DL profile, two languages, mapping table, estate shapes and samples of the present state after mapping
assertions  shapes, fixtures and assertion files of the present state after mapping
data        every term the GAMS RDF uses is defined with the right kind, no statement contradicts domain, range or a
            disjointness of RiC-O, LRMer or CIDOC CRM, and the competency questions have answers
reason      OWL RL closure over the variant, the three vocabularies, the mapped samples and one real entry per class and file

--rdf   directories with the *.rdf.xml that local-test-build/build-rdf.mjs writes
--vocab the cache of ../check_alignment_owlrl.py --fetch, whose digests are checked before reading

The instance files of the present state are mapped in memory through migration-v3.csv, so they prove the table as well.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import re
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from rdflib import OWL, RDF, RDFS, SKOS, BNode, Graph, Literal, URIRef
from rdflib.collection import Collection

HERE = Path(__file__).parent
ONTO = HERE.parent
sys.path.insert(0, str(ONTO))
import check_alignment_owlrl as present_alignment  # noqa: E402
import validate as present  # noqa: E402

S = "https://gams.uni-graz.at/o:szd.ontology#"
PREFIX = {S: "szdo", "https://w3id.org/nachlass#": "nachlass", "https://w3id.org/grounds#": "grounds"}
PREFIX_IRI = {v: k for k, v in PREFIX.items()}
VARIANT = HERE / "szd-ontology.ttl"
TABLE = HERE / "migration-v3.csv"

# Questions the data must answer, asked with the terms of the variant.
QUESTIONS = {
    "objects of the estate that belong to a work": "?a szdo:relationToWork ?b . ?b a szdo:WorkIndexEntry",
    "bundles of letters with sender and receiver": "?a a szdo:BundleOfCorrespondence ; szdo:sender ?b ; szdo:receiver ?c",
    "letters with date and bundle": "?a a szdo:Correspondence ; szdo:sentDate ?b ; szdo:isPartOfKonvolut ?c",
    "objects at a holder with city": "?a szdo:location ?b . ?b szdo:settlement ?c",
    "library books with a presentation inscription": "?a a szdo:Book ; szdo:provenanceCharacteristic ?b . ?b szdo:presentationinscription ?c",
    "library books with an original shelfmark": "?a a szdo:Book ; szdo:provenanceCharacteristic/szdo:originalShelfmark ?b . ?b a szdo:OriginalShelfmark",
    "library books with publisher and place": "?a szdo:publicationStmt ?b . ?b szdo:publisher ?c ; szdo:pubPlace ?d",
    "editions with translator and language": "?a a szdo:Manifestation ; szdo:translator/szdo:name ?b ; szdo:language ?c",
    "life events with a person or an object of the estate": "?a a szdo:BiographicalEvent ; szdo:when ?b ; szdo:relationTo ?c",
    "persons in the index with an authority record": "?a a szdo:Agent ; szdo:surname ?b ; szdo:wikidata|szdo:gnd ?c",
    "persons and objects of the theme pages": "?a a szdo:Collection ; szdo:connectedWithPerson ?b ; szdo:connectedWithDocument ?c",
    "objects with writing material and instrument": "?a szdo:writingMaterial ?b ; szdo:writingInstrument ?c",
}
# Spellings that stand in the search data or were published in version 1.0 and therefore stay.
FIXED_SPELLING = {"pubDateStmt", "creationStmt", "AfterwordWrittenBy", "ForewordWrittenBy"}
# Three links that szd-TORDF.xsl also writes as text. README.md names the places; the terms are defined by their main use.
ALSO_TEXT = {"binding", "extent", "language"}
failures: list[str] = []


def report(ok: bool, what: str, detail: str = "") -> None:
    print(("  ok    " if ok else "  FAIL  ") + what + (f": {detail}" if detail else ""))
    if not ok:
        failures.append(what)


def mapping() -> dict[URIRef, URIRef | None]:
    with TABLE.open(encoding="utf-8") as f:
        return {URIRef(r["old_iri"]): URIRef(r["new_iri"]) if r["new_iri"] else None for r in csv.DictReader(f) if r["old_iri"]}


def inverse_terms() -> set[URIRef]:
    with TABLE.open(encoding="utf-8") as f:
        return {URIRef(r["old_iri"]) for r in csv.DictReader(f) if r["decision"] == "inverse"}


def mapped_graph(*paths: Path) -> Graph:
    """A removed term has no counterpart, its statements are left out. An inverse term exchanges subject and object."""
    table, inverse, out = mapping(), inverse_terms(), Graph()
    for path in paths:
        for t in Graph().parse(path, format="turtle"):
            new = tuple(table.get(x, x) if isinstance(x, URIRef) else x for x in t)
            if None not in new:
                out.add(new[::-1] if t[1] in inverse else new)
    return out


def mapped_text(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    names = {f"{PREFIX[str(o).split('#')[0] + '#']}:{str(o).split('#')[1]}": n for o, n in mapping().items()}
    turned = [old for old in names if URIRef(PREFIX_IRI[old.split(":")[0]] + old.split(":")[1]) in inverse_terms() and re.search(rf"(?<![\w:]){re.escape(old)}(?![\w-])", text)]
    if turned:
        raise ValueError(f"{path.name}: {turned} change direction and cannot be replaced as text")
    for old, new in names.items():
        if new is not None and old != "szdo:" + str(new).split("#")[1]:
            text = re.sub(rf"(?<![\w:]){re.escape(old)}(?![\w-])", "szdo:" + str(new).split("#")[1], text)
            iri = old.replace("szdo:", S).replace("nachlass:", "https://w3id.org/nachlass#").replace("grounds:", "https://w3id.org/grounds#")
            text = re.sub(re.escape(iri) + r"(?![\w-])", str(new), text)
    if "szdo:" in text and "prefix szdo:" not in text.lower():
        text = f"PREFIX szdo: <{S}>\n" + text
    return text


def mapped_shapes(path: Path) -> Graph:
    return Graph().parse(data=mapped_text(path), format="turtle")


def violations(data: Graph, shapes: Graph) -> list[tuple[str, str, str]]:
    from pyshacl import validate

    sh = "http://www.w3.org/ns/shacl#"
    _, result, _ = validate(data, shacl_graph=shapes, inference="none")
    get = lambda n, p: result.value(n, URIRef(sh + p))  # noqa: E731
    return [(str(get(n, "focusNode")), str(get(n, "resultMessage")), str(get(n, "resultSeverity")).split("#")[1]) for n in result.subjects(RDF.type, URIRef(sh + "ValidationResult"))]


def check_fixture(name: str, g: Graph, shapes: Graph, expects: URIRef) -> Graph:
    wanted = {str(s): str(o) for s, o in g.subject_objects(expects)}
    found = [(f, m) for f, m, sev in violations(g, shapes) if sev == "Violation"]
    missing = [n for n, w in wanted.items() if not any(f == n and w in m for f, m in found)]
    extra = [(f, m) for f, m in found if f not in wanted and f.removeprefix(S) not in FIXED_SPELLING]
    report(bool(wanted) and not missing and not extra, f"{name}: {len(wanted)} wrong cases are rejected", f"missing {missing}, extra {extra[:3]}" if missing or extra else "")
    return g


def check_model() -> None:
    g = Graph().parse(VARIANT)
    own = {s for s in g.subjects(RDF.type) if str(s).startswith(S)}
    concept = {s for s in own if {SKOS.Concept, SKOS.ConceptScheme} & set(g.objects(s, RDF.type))}
    lacking = [
        f"{str(t)[len(S) :]} {lang}"
        for t in own
        for lang in ("de", "en")
        for p in ((SKOS.prefLabel, SKOS.definition) if t in concept else (RDFS.label, RDFS.comment))
        if lang not in {o.language for o in g.objects(t, p)}
    ]
    report(not lacking, f"{len(own)} terms with name and definition in German and English", ", ".join(lacking[:8]))
    foreign = {str(x) for t in g for x in t if isinstance(x, URIRef) and "w3id.org" in x}
    report(not foreign, "no term of the two side addresses left", ", ".join(sorted(foreign)[:5]))

    table = mapping()
    before = Graph()
    for f in ("szd-ontology.ttl", "nachlass-ontology.ttl", "grounds.ttl"):
        before.parse(ONTO / f)
    kinds = {OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty, OWL.AnnotationProperty, SKOS.Concept, SKOS.ConceptScheme}
    old = {s for k in kinds for s in before.subjects(RDF.type, k) if isinstance(s, URIRef) and str(s).startswith(tuple(PREFIX))}
    report(old <= set(table), f"the table decides on all {len(old)} terms of the present state", ", ".join(sorted(old - set(table))[:5]))
    dangling = {n for n in table.values() if n is not None} - own
    report(not dangling, "every target of the table is defined", ", ".join(sorted(dangling)[:5]))
    with TABLE.open(encoding="utf-8") as f:
        said = {r["old_iri"] for r in csv.DictReader(f) if "now a " in r["reason"]}
    turned = {str(o) for o, n in table.items() if n and o in old and not (set(before.objects(o, RDF.type)) & set(g.objects(n, RDF.type)) & kinds)}
    report(turned == said, f"the table names the {len(said)} terms that changed between link and text", ", ".join(sorted(turned ^ said)))

    result = present.ValidationResult()
    present.MIGRATION_FILE, present.INSTANCE_FILES = ONTO / "migration-v2.csv", []
    present.OWL2_BUILTIN_ANNOTATIONS |= {SKOS.prefLabel, SKOS.definition}
    samples = mapped_graph(ONTO / "sample-instances.ttl")
    present._check_owl2_dl_profile(g, samples, result)
    outdated = {str(t) for t in g.subjects(OWL.deprecated)}  # version 1.0 terms that 1.2.0 had retired are valid again
    errors = [e for e in result.errors if not any(e[1].endswith(f"still used: {t}") for t in outdated)]
    report(not errors, "OWL 2 DL profile", "; ".join(str(e) for e in errors[:6]))

    shapes = mapped_shapes(ONTO / "szd-shapes.ttl")
    found = violations(g + samples, shapes)
    bad = [f"{f} {m}" for f, m, sev in found if sev == "Violation" and f.removeprefix(S) not in FIXED_SPELLING]
    report(not bad, "mapped samples and terms conform to the estate shapes", "; ".join(bad[:6]))
    check_fixture("estate", g + mapped_graph(ONTO / "instance-negative-fixtures.ttl"), shapes, URIRef("https://example.org/szd-instance-negative-fixture/expects"))


def assertion_shapes() -> Graph:
    """The shape against certainty at the object becomes: certainty stands only at an assertion."""
    text = mapped_text(ONTO / "grounds-shapes.ttl")
    head, tail = text.split("groundssh:DeprecatedObjectLevelShape")
    rest = tail[re.search(r"\] \.\s*(\n|$)", tail).end() :]
    new = 'groundssh:CertaintyShape a sh:NodeShape ; sh:targetSubjectsOf szdo:statedCertainty ; sh:class szdo:Assertion ; sh:message "Certainty stands only at an assertion." .\n'
    return Graph().parse(data=head + new + rest, format="turtle")


def check_assertions() -> None:
    g, table = Graph().parse(VARIANT), mapping()
    shapes, query = assertion_shapes(), mapped_text(ONTO / "materialise-confirmed.rq")
    fx = "https://example.org/grounds-fixture/"
    fixtures = g + mapped_graph(ONTO / "assertion-fixtures.ttl")
    # The present case uses a term the variant removes. The same mistake there is the assertion term at an object.
    fixtures.add((URIRef(fx + "invalid-object-level"), URIRef(S + "statedCertainty"), URIRef(S + "certainty-high")))
    for s, o in list(fixtures.subject_objects(URIRef(fx + "expects"))):
        said = str(o).replace("Deprecated", "Certainty stands only").replace("grounds:", "szdo:")
        fixtures.set((s, URIRef(fx + "expects"), Literal(said)))
    check_fixture("assertions", fixtures, shapes, URIRef(fx + "expects"))
    wrong = set(fixtures.subjects(URIRef(fx + "expects")))
    valid = Graph()
    for t in fixtures:
        if t[0] not in wrong:
            valid.add(t)
    table_text = {str(o): str(n) for o, n in table.items() if n}
    expected = {" ".join(table_text.get(w, w) for w in str(o).split(" ")) for o in fixtures.objects(URIRef(fx + "projects"), RDFS.comment)}
    projected = {f"{s} {p} {o}" for s, p, o in valid.query(query)}
    report(bool(expected) and projected == expected, f"{len(expected)} confirmed assertions reach the data", f"{sorted(expected ^ projected)[:4]}" if expected != projected else "")
    for f in ("klawiter-assertions.ttl", "szd-anchor-assertions.ttl"):
        data = g + mapped_graph(ONTO / f)
        bad = [f"{a} {m}" for a, m, sev in violations(data, shapes) if sev == "Violation"]
        n = len(set(data.subjects(RDF.type, URIRef(S + "Assertion"))) | set(data.subjects(RDF.type, URIRef(S + "Gap"))))
        report(n > 0 and not bad and len(data.query(query)) == 0, f"{f}: {n} assertions conform, no proposal reaches the data", "; ".join(bad[:4]))


def vocabularies(cache: Path) -> Graph:
    g = Graph()
    for v in present_alignment.EXTERNAL_VOCABS:
        raw = (cache / v.filename).read_bytes()
        if hashlib.sha256(raw).hexdigest() != v.sha256:
            raise SystemExit(f"{v.filename} differs from the pinned digest, fetch it again with check_alignment_owlrl.py --fetch")
        g.parse(data=raw, format=v.rdf_format)
    return g


def rdf_files(dirs: list[Path]) -> list[Path]:
    files = sorted(p for d in dirs for p in d.glob("*.rdf.xml"))
    if not files:
        raise SystemExit("no *.rdf.xml in " + ", ".join(map(str, dirs)))
    return files


class Axioms:
    """Superclasses, domains, ranges and disjoint pairs that hold on the data."""

    def __init__(self, g: Graph):
        self.g = g
        self.up: dict = {}
        self.disjoint = present.collect_disjoint_pairs(g)
        self.props = {p for k in (OWL.ObjectProperty, OWL.DatatypeProperty) for p in g.subjects(RDF.type, k)}

    def classes(self, c) -> set:
        if c not in self.up:
            seen, todo = set(), [c]
            while todo:
                x = todo.pop()
                if x not in seen and not isinstance(x, BNode):
                    seen.add(x)
                    todo += [*self.g.objects(x, RDFS.subClassOf), *self.g.objects(x, OWL.equivalentClass), *self.g.subjects(OWL.equivalentClass, x)]
            self.up[c] = seen
        return self.up[c]

    def supers(self, p) -> set:
        seen, todo = set(), [p]
        while todo:
            x = todo.pop()
            if x not in seen:
                seen.add(x)
                todo += [*self.g.objects(x, RDFS.subPropertyOf), *self.g.objects(x, OWL.equivalentProperty)]
        return seen

    def ends(self, p, side) -> list[list]:
        out = []
        for q in self.supers(p):
            for c in self.g.objects(q, side):
                union = self.g.value(c, OWL.unionOf)
                out.append(list(Collection(self.g, union)) if union else [c])
        return [m for m in out if not any(isinstance(x, BNode) for x in m)]

    def clash(self, have: set, wanted: list) -> bool:
        return all(any((a, b) in self.disjoint for a in have for b in self.classes(w)) for w in wanted)


def read_file(path: Path) -> tuple[Counter, dict, list]:
    """Terms with the kind of their values, types per node, statements per pattern."""
    g = Graph().parse(path, format="xml")
    used: Counter = Counter()
    types: dict = defaultdict(set)
    links = []
    for s, p, o in g:
        if p == RDF.type:
            types[s].add(o)
            if str(o).startswith(S):
                used[(o, "class")] += 1
        elif str(p).startswith(S):
            used[(p, "text" if isinstance(o, Literal) else "link")] += 1
            links.append((s, p, None if isinstance(o, Literal) else o))
    keep = lambda n: (path.stem, n) if isinstance(n, BNode) else n  # noqa: E731
    return used, {keep(k): v for k, v in types.items()}, [(keep(s), p, keep(o)) for s, p, o in links]


def check_data(dirs: list[Path], cache: Path) -> None:
    files = rdf_files(dirs)
    g = Graph().parse(VARIANT)
    used: Counter = Counter()
    types: dict = defaultdict(set)
    links: list = []
    with ProcessPoolExecutor(4) as pool:
        for u, t, found in pool.map(read_file, files):
            used += u
            links += found
            for k, v in t.items():
                types[k] |= v
    print(f"  {len(files)} files, {len(links)} statements with own terms")
    kind = {"class": OWL.Class, "text": OWL.DatatypeProperty, "link": OWL.ObjectProperty}
    undefined = sorted({str(t)[len(S) :] for t, _ in used if (t, RDF.type, None) not in g})
    report(not undefined, f"all {len({t for t, _ in used})} terms in use are defined", ", ".join(undefined))
    old = sorted({str(t)[len(S) :] for t, _ in used if (t, OWL.deprecated, None) in g})
    report(not old, "no term in use is marked as outdated", ", ".join(old))
    turned = {f"{str(t)[len(S) :]} as {k}": n for (t, k), n in used.items() if (t, RDF.type, None) in g and (t, RDF.type, kind[k]) not in g}
    known = {f"{t} as text" for t in ALSO_TEXT}
    report(
        set(turned) == known,
        "links and texts are used as defined, but for the known " + ", ".join(f"{k} ({n})" for k, n in sorted(turned.items()) if k in known),
        ", ".join(sorted(set(turned) ^ known)),
    )

    ax = Axioms(g + vocabularies(cache))
    have = {n: set().union(*(ax.classes(c) for c in cs)) for n, cs in types.items()}
    ends = {p: (ax.ends(p, RDFS.domain), ax.ends(p, RDFS.range)) for p in {p for _, p, _ in links}}
    for s, p, o in links:  # what the axioms add to the types before the contradictions are counted
        for node, wanted in ((s, ends[p][0]), (o, ends[p][1])):
            if node is not None:
                have.setdefault(node, set()).update(*(ax.classes(w[0]) for w in wanted if len(w) == 1))
    short = lambda x: re.split(r"[#/]", str(x))[-1]  # noqa: E731
    clashes: Counter = Counter()
    for s, p, o in links:
        for side, node, wanted in (("subject", s, ends[p][0]), ("object", o, ends[p][1])):
            for w in wanted if node is not None else []:
                if ax.clash(have[node], w):
                    clashes[f"{short(p)} {side} {'/'.join(sorted(map(short, types.get(node, {'untyped'}))))} against {'|'.join(map(short, w))}"] += 1
    report(not clashes, "no statement contradicts domain or range", "; ".join(f"{k} ({n})" for k, n in clashes.most_common(12)))
    # A union as domain or range infers no single class, so a statement at the wrong kind of entry would pass the check above.
    foreign: Counter = Counter()
    for s, p, o in links:
        for side, node, end in (("subject", s, RDFS.domain), ("object", o, RDFS.range)):
            stated = types.get(node)
            for c in g.objects(p, end) if stated else []:
                members = set(Collection(g, g.value(c, OWL.unionOf))) if isinstance(c, BNode) else {c}
                if not members & {OWL.Thing, SKOS.Concept} and not members & set().union(*(ax.classes(x) for x in stated)):
                    foreign[f"{short(p)} {side} {'/'.join(sorted(map(short, stated)))}"] += 1
    report(not foreign, "every statement stands at a kind of entry its term names", "; ".join(f"{k} ({n})" for k, n in foreign.most_common(12)))
    double: Counter = Counter()
    for n, cs in have.items():
        for a in cs:
            for b in cs:
                if str(a) < str(b) and (a, b) in ax.disjoint:
                    double[f"{'/'.join(sorted(map(short, types.get(n, {'untyped'}))))}: {short(a)} and {short(b)}"] += 1
    report(not double, "no entry belongs to two classes that exclude each other", "; ".join(f"{k} ({n})" for k, n in double.most_common(12)))
    check_questions(files)


def ask(job: tuple[str, list[Path]]) -> int:
    pattern, files = job
    names = set(re.findall(r"szdo:(\w+)", pattern))
    g = Graph()
    for f in files:
        text = f.read_text(encoding="utf-8")
        if any(re.search(rf"szd:{n}[ />]", text) for n in names):
            g.parse(data=text, format="xml")
    return int(next(iter(g.query(f"PREFIX szdo: <{S}> SELECT (COUNT(DISTINCT ?a) AS ?n) WHERE {{ {pattern} }}")))[0])


def check_questions(files: list[Path]) -> None:
    with ProcessPoolExecutor(4) as pool:
        for name, n in zip(QUESTIONS, pool.map(ask, [(q, files) for q in QUESTIONS.values()])):
            report(n > 0, f"question answered, {name}", str(n))


def check_reason(dirs: list[Path], cache: Path) -> None:
    import owlrl
    from owlrl.Namespaces import ERRNS

    g = Graph().parse(VARIANT) + vocabularies(cache) + mapped_graph(ONTO / "sample-instances.ttl")
    picked = 0
    for f in rdf_files(dirs):
        data = Graph().parse(f, format="xml")
        for c in {c for c in data.objects(None, RDF.type) if str(c).startswith(S)}:
            entry = max(sorted(data.subjects(RDF.type, c), key=str)[:40], key=lambda s: len(set(data.predicates(s))))
            g += data.cbd(entry)
            picked += 1
    print(f"  {picked} real entries, {len(g)} statements before the closure")
    owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g)
    wrong = [str(o) for o in g.objects(None, ERRNS.error)] + [f"{s} is nothing" for p in (RDF.type, RDFS.subClassOf) for s in g.subjects(p, OWL.Nothing) if s != OWL.Nothing]
    report(not wrong, f"no contradiction in {len(g)} statements", "; ".join(wrong[:6]))
    probe = Graph().parse(VARIANT)
    for c in ("Estate", "Agent"):
        probe.add((URIRef(S + "probe"), RDF.type, URIRef(S + c)))
    owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(probe)
    report(any(probe.objects(None, ERRNS.error)), "a planted contradiction is found")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=("model", "assertions", "data", "reason"))
    ap.add_argument("--rdf", nargs="+", type=Path, default=[])
    ap.add_argument("--vocab", type=Path, default=ONTO / ".vocab-cache")
    a = ap.parse_args()
    print(a.what)
    if a.what == "model":
        check_model()
    elif a.what == "assertions":
        check_assertions()
    elif a.what == "data":
        check_data(a.rdf, a.vocab)
    else:
        check_reason(a.rdf, a.vocab)
    print(f"{a.what}: {'passed' if not failures else str(len(failures)) + ' failed'}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())

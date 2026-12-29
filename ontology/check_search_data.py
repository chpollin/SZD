"""Checks the search data of GAMS against the ontology (script pipeline, shares rdflib and owlrl with validate.py).

    python -X utf8 ontology/check_search_data.py data   --rdf <dir> [<dir> ...]
    python -X utf8 ontology/check_search_data.py reason --rdf <dir> [<dir> ...]

data    every term the search data use is defined with the right kind, no statement contradicts domain, range or a
        disjointness of RiC-O, LRMer or CIDOC CRM, and the questions of the search have answers. With --write-terms
        the terms in use are written to search-terms.txt, which generate_docs.py reads
reason  OWL RL closure over the ontology, the three vocabularies, the samples and one real entry per class and file

--rdf   directories with the *.rdf.xml that local-test-build/build-rdf.mjs writes
--vocab the cache of check_alignment_owlrl.py --fetch, whose digests are checked before reading
"""

from __future__ import annotations

import argparse
import hashlib
import re
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from rdflib import OWL, RDF, RDFS, SKOS, BNode, Graph, Literal, URIRef
from rdflib.collection import Collection

import check_alignment_owlrl
import validate

HERE = Path(__file__).parent

S = "https://gams.uni-graz.at/o:szd.ontology#"
ONTOLOGY_FILE = HERE / "szd-ontology.ttl"
SEARCH_TERMS = HERE / "search-terms.txt"

# Questions the data must answer, asked with the terms of the ontology.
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
# Three links that szd-TORDF.xsl also writes as text. README.md names the places. The terms are defined by their main use.
ALSO_TEXT = {"binding", "extent", "language"}
failures: list[str] = []


def report(ok: bool, what: str, detail: str = "") -> None:
    print(("  ok    " if ok else "  FAIL  ") + what + (f": {detail}" if detail else ""))
    if not ok:
        failures.append(what)


def vocabularies(cache: Path) -> Graph:
    g = Graph()
    for v in check_alignment_owlrl.EXTERNAL_VOCABS:
        raw = (cache / v.filename).read_bytes()
        if hashlib.sha256(raw).hexdigest() != v.sha256:
            raise SystemExit(
                f"{v.filename} differs from the pinned digest, fetch it again with check_alignment_owlrl.py --fetch"
            )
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
        self.disjoint = validate.collect_disjoint_pairs(g)
        self.props = {p for k in (OWL.ObjectProperty, OWL.DatatypeProperty) for p in g.subjects(RDF.type, k)}

    def classes(self, c) -> set:
        if c not in self.up:
            seen, todo = set(), [c]
            while todo:
                x = todo.pop()
                if x not in seen and not isinstance(x, BNode):
                    seen.add(x)
                    todo += [
                        *self.g.objects(x, RDFS.subClassOf),
                        *self.g.objects(x, OWL.equivalentClass),
                        *self.g.subjects(OWL.equivalentClass, x),
                    ]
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


def write_terms(names: set[str]) -> None:
    head = (
        "# Terms of szd-ontology.ttl in the search data of GAMS, written by check_search_data.py data --write-terms.\n"
    )
    SEARCH_TERMS.write_text(head + "\n".join(sorted(names)) + "\n", encoding="utf-8", newline="\n")


def check_data(dirs: list[Path], cache: Path, write: bool) -> None:
    files = rdf_files(dirs)
    g = Graph().parse(ONTOLOGY_FILE)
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
    names = {str(t)[len(S) :] for t, _ in used}
    if write:
        write_terms(names)
    listed = {x for x in SEARCH_TERMS.read_text(encoding="utf-8").split("\n") if x and not x.startswith("#")}
    report(names <= listed, f"{SEARCH_TERMS.name} lists every term in use", ", ".join(sorted(names - listed)))
    kind = {"class": OWL.Class, "text": OWL.DatatypeProperty, "link": OWL.ObjectProperty}
    undefined = sorted({str(t)[len(S) :] for t, _ in used if (t, RDF.type, None) not in g})
    report(not undefined, f"all {len({t for t, _ in used})} terms in use are defined", ", ".join(undefined))
    old = sorted({str(t)[len(S) :] for t, _ in used if (t, OWL.deprecated, None) in g})
    report(not old, "no term in use is marked as outdated", ", ".join(old))
    turned = {
        f"{str(t)[len(S) :]} as {k}": n
        for (t, k), n in used.items()
        if (t, RDF.type, None) in g and (t, RDF.type, kind[k]) not in g
    }
    known = {f"{t} as text" for t in ALSO_TEXT}
    report(
        set(turned) == known,
        "links and texts are used as defined, but for the known "
        + ", ".join(f"{k} ({n})" for k, n in sorted(turned.items()) if k in known),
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
                    clashes[
                        f"{short(p)} {side} {'/'.join(sorted(map(short, types.get(node, {'untyped'}))))} against {'|'.join(map(short, w))}"
                    ] += 1
    report(
        not clashes,
        "no statement contradicts domain or range",
        "; ".join(f"{k} ({n})" for k, n in clashes.most_common(12)),
    )
    # A union as domain or range infers no single class, so a statement at the wrong kind of entry would pass the check above.
    foreign: Counter = Counter()
    for s, p, o in links:
        for side, node, end in (("subject", s, RDFS.domain), ("object", o, RDFS.range)):
            stated = types.get(node)
            for c in g.objects(p, end) if stated else []:
                members = set(Collection(g, g.value(c, OWL.unionOf))) if isinstance(c, BNode) else {c}
                if not members & {OWL.Thing, SKOS.Concept} and not members & set().union(
                    *(ax.classes(x) for x in stated)
                ):
                    foreign[f"{short(p)} {side} {'/'.join(sorted(map(short, stated)))}"] += 1
    report(
        not foreign,
        "every statement stands at a kind of entry its term names",
        "; ".join(f"{k} ({n})" for k, n in foreign.most_common(12)),
    )
    double: Counter = Counter()
    for n, cs in have.items():
        for a in cs:
            for b in cs:
                if str(a) < str(b) and (a, b) in ax.disjoint:
                    double[f"{'/'.join(sorted(map(short, types.get(n, {'untyped'}))))}: {short(a)} and {short(b)}"] += 1
    report(
        not double,
        "no entry belongs to two classes that exclude each other",
        "; ".join(f"{k} ({n})" for k, n in double.most_common(12)),
    )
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
        for name, n in zip(QUESTIONS, pool.map(ask, [(q, files) for q in QUESTIONS.values()]), strict=True):
            report(n > 0, f"question answered, {name}", str(n))


def check_reason(dirs: list[Path], cache: Path) -> None:
    import owlrl
    from owlrl.Namespaces import ERRNS

    g = Graph().parse(ONTOLOGY_FILE) + vocabularies(cache) + Graph().parse(HERE / "sample-instances.ttl")
    picked = 0
    for f in rdf_files(dirs):
        data = Graph().parse(f, format="xml")
        for c in {c for c in data.objects(None, RDF.type) if str(c).startswith(S)}:
            entry = max(sorted(data.subjects(RDF.type, c), key=str)[:40], key=lambda s: len(set(data.predicates(s))))
            g += data.cbd(entry)
            picked += 1
    print(f"  {picked} real entries, {len(g)} statements before the closure")
    owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g)
    wrong = [str(o) for o in g.objects(None, ERRNS.error)] + [
        f"{s} is nothing" for p in (RDF.type, RDFS.subClassOf) for s in g.subjects(p, OWL.Nothing) if s != OWL.Nothing
    ]
    report(not wrong, f"no contradiction in {len(g)} statements", "; ".join(wrong[:6]))
    probe = Graph().parse(ONTOLOGY_FILE)
    for c in ("Estate", "Agent"):
        probe.add((URIRef(S + "probe"), RDF.type, URIRef(S + c)))
    owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(probe)
    report(any(probe.objects(None, ERRNS.error)), "a planted contradiction is found")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=("data", "reason"))
    ap.add_argument("--rdf", nargs="+", type=Path, required=True)
    ap.add_argument("--vocab", type=Path, default=HERE / ".vocab-cache")
    ap.add_argument("--write-terms", action="store_true")
    a = ap.parse_args()
    print(a.what)
    if a.what == "data":
        check_data(a.rdf, a.vocab, a.write_terms)
    else:
        check_reason(a.rdf, a.vocab)
    print(f"{a.what}: {'passed' if not failures else str(len(failures)) + ' failed'}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())

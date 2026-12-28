#!/usr/bin/env python3
"""Build the thematic TEI folders for the ingest on GAMS production.

GAMS staging is out of use since December 2026 (operator decision), so the data goes from this
repository to production after local tests. The package holds what production does not have yet:

    1-klawiter               the bibliography, on its own because it goes online first
    2-indizes                all four indexes, before everything that refers to them
    3-bestaende              the catalogues except Klawiter
    4-korrespondenz-konvolute the Konvolute changed since --base
    5-themenseiten           the theme pages changed since --base
    7-website-texte          the news page, a datastream of context:szd
    8-suchabfrage            the full-text query that reads Klawiter too, for query:szd.fulltext

The facsimile packages come from scripts/facsimile_repair_2026_12_28 and do not belong to this script.

The files come from HEAD, because parallel sessions edit the working tree. --base is the commit of the
last ingest, so the Konvolute and theme pages that differ from it are the ones production does not have yet. The run asks
no server. It stops on a data check that fails, on a file that does not name its own PID, on a graphic
that would make Cirilo look for a local image, and on an existing folder, because the operator may
already be ingesting from it.

Usage:
    python scripts/production_package/build_production_package.py --out <folder> --base <commit of the last ingest>

Regime: script pipeline, standard library only.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _load(name: str):
    """A neighbouring script as a module, by path because the scripts run as plain files."""
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    # Registered before it runs, because the dataclasses of check_data look their module up by name.
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


szd_io = _load("_szd_io")
check_data = _load("check_data")

KONVOLUT_DIR = "data/Correspondence/konvolute/"
# szd-TORDF.xsl resolves persons, repositories and corporate bodies against the index objects at
# ingest time, so the indexes go in before everything that refers to them.
INDEXES = {
    "o:szd.organisation": "data/Index/Organisation/SZDORG.xml",
    "o:szd.personen": "data/Index/Person/SZDPER.xml",
    "o:szd.standorte": "data/Index/Location/SZDSTA.xml",
    "o:szd.werkindex": "data/Index/Werke/SZDWRK.xml",
}
HOLDINGS = {
    "o:szd.korrespondenzen": "data/Correspondence/SZDKOR.xml",
    "o:szd.bibliothek": "data/Library/SZDBIB.xml",
    "o:szd.lebensdokumente": "data/PersonalDocument/SZDLEB.xml",
    "o:szd.werke": "data/Work/SZDMSK.xml",
    "o:szd.aufsatzablage": "data/Aufsatzablage/SZDESS.xml",
    "o:szd.autographen": "data/Autograph/SZDAUT.xml",
    "o:szd.lebenskalender": "data/Biography/SZDBIO.xml",
    "o:szd.klawiter": "data/Klawiter/SZDKLA.xml",
}
KLAWITER = "o:szd.klawiter"
THEMES = {
    "o:szd.thema.1": "data/Issue/MarieAntoinette/szd-thema1.xml",
    "o:szd.thema.2": "data/Issue/Textgenese/szd-thema2.xml",
    "o:szd.thema.3": "data/Issue/Bibliothek/szd-thema3.xml",
    "o:szd.thema.4": "data/Issue/Autographen/szd-thema4.xml",
    "o:szd.thema.5": "data/Issue/Abschiedsbrief/szd-thema5.xml",
    "o:szd.thema.6": "data/Issue/Freud/szd-thema6.xml",
    "o:szd.thema.7": "data/Issue/Masereel-Aufsatz/szd-thema7-masareel.xml",
    "o:szd.thema.8": "data/Issue/Familienkorrespondenz/szd-thema8.xml",
}


def own_pid(pid: str, content: bytes) -> bool:
    """Whether the file names pid as its PID, whitespace around tags ignored."""
    compact = re.sub(r">\s+|\s+<", lambda m: m.group(0).strip(), content.decode("utf-8"))
    return f'<idno type="PID">{pid}</idno>' in compact


def konvolute(files: dict[str, bytes]) -> tuple[dict[str, str], list[str]]:
    """The Konvolute by PID, and the files left out because they do not name their own PID.

    Cirilo takes the PID of a new object from the file and would create a wrong object from those.
    """
    found, left_out = {}, []
    for path in sorted(p for p in files if p.startswith(KONVOLUT_DIR) and "/" not in p[len(KONVOLUT_DIR) :]):
        pid = f"o:{Path(path).stem}"
        if own_pid(pid, files[path]):
            found[pid] = path
        else:
            left_out.append(path)
    return found, left_out


def changed_since(base: str) -> set[str]:
    """Paths under data/ that differ between base and HEAD, deleted ones left out."""
    run = subprocess.run(
        ["git", "-C", str(ROOT), "diff", "--name-only", "--diff-filter=d", base, "HEAD", "--", "data/"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    return set(run.stdout.split("\n")) - {""}


def main() -> int:
    szd_io.console_utf8()
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--base", required=True, help="commit of the last ingest")
    args = parser.parse_args()
    if args.out.resolve().is_relative_to(ROOT):
        sys.exit(f"{args.out} lies inside the repository")

    files = szd_io.head_files(ROOT, "data/")
    if open_paths := szd_io.uncommitted(ROOT, "data/"):
        print(f"uncommitted and therefore not in the package: {open_paths}")
    if check_data.summarise(check_data.check(files)):
        sys.exit("data checks failed, no package built")
    # Without a fixed file the holdings would be ingested against a stale index.
    missing = [path for path in [*INDEXES.values(), *HOLDINGS.values(), *THEMES.values()] if path not in files]
    if missing:
        sys.exit(f"not in HEAD, no package built: {missing}")
    changed = changed_since(args.base)
    bundles, left_out = konvolute(files)
    folders = {
        "1-klawiter": {KLAWITER: HOLDINGS[KLAWITER]},
        "2-indizes": INDEXES,
        "3-bestaende": {pid: path for pid, path in HOLDINGS.items() if pid != KLAWITER},
        "4-korrespondenz-konvolute": {pid: path for pid, path in bundles.items() if path in changed},
        "5-themenseiten": {pid: path for pid, path in THEMES.items() if path in changed},
    }
    wrong = [path for objects in folders.values() for pid, path in objects.items() if not own_pid(pid, files[path])]
    local = [path for objects in folders.values() for path in objects.values() if b'"file:/' in files[path]]
    if wrong or local:
        sys.exit(f"no package built. Without their own PID: {wrong}. With a local image reference: {local}")

    package = {
        f"{folder}/{Path(path).name}": files[path] for folder, objects in folders.items() for path in objects.values()
    }
    query = szd_io.head_files(ROOT, "gams/query/", ".sparql")["gams/query/fulltext_search.sparql"]
    package["8-suchabfrage/fulltext_search.sparql"] = query
    package["7-website-texte/MISCELLANEOUS.xml"] = szd_io.head_files(ROOT, "webpage/")["webpage/MISCELLANEOUS.xml"]
    taken = [folder for folder in {name.split("/")[0] for name in package} if (args.out / folder).exists()]
    if taken:
        sys.exit(f"{args.out} already holds {sorted(taken)}, choose a new folder")
    for name, content in package.items():
        (args.out / name).parent.mkdir(parents=True, exist_ok=True)
        (args.out / name).write_bytes(content)
    sums = [f"{hashlib.sha256(content).hexdigest()}  {name}" for name, content in package.items()]
    (args.out / "SHA256SUMS").write_text("\n".join(sums) + "\n", encoding="utf-8", newline="\n")
    for folder, objects in folders.items():
        print(f"{folder}: {len(objects)} objects")
    print(f"data state {szd_io.head_commit(ROOT)}, left out without own PID: {[Path(path).name for path in left_out]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

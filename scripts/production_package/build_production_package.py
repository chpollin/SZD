#!/usr/bin/env python3
"""Build the thematic TEI folders for the ingest on GAMS production.

GAMS staging is out of use since December 2026 (operator decision), so the data goes from this
repository to production after local tests. The package holds what production does not have yet:

    1-klawiter               the bibliography, on its own because it goes online first
    2-indizes                all four indexes, before everything that refers to them
    3-bestaende              the catalogues except Klawiter
    4-korrespondenz-konvolute the Konvolute changed since --base
    5-themenseiten           the theme pages in THEMES
    7-website-texte          the news page, a datastream of context:szd
    8-suchabfrage            the full-text query that reads Klawiter too, for query:szd.fulltext

6-faksimiles comes from scripts/facsimile_repair_2026_12_28 and lies beside these folders.

The files come from HEAD. --base is the commit that took every Konvolut over from production byte for
byte (scripts/konvolute_import), so the difference to it is the difference to production. The run asks
no server. It stops on a data check that fails, on a file that does not name its own PID, on a graphic
that would make Cirilo look for a local image, and on an existing folder, because the operator may
already be ingesting from it.

Usage:
    python scripts/production_package/build_production_package.py --out <folder>

Regime: script pipeline, standard library only. Shares the lists of the staging package.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location(
    "build_staging_package", ROOT / "scripts" / "staging_package" / "build_staging_package.py"
)
staging = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(staging)

BASE = "e1b156fa"
KLAWITER = "o:szd.klawiter"
# Theme pages whose text differs from production, read from TEI_SOURCE on 2026-12-28.
THEMES = {
    "o:szd.thema.1": "data/Issue/MarieAntoinette/szd-thema1.xml",
    "o:szd.thema.4": "data/Issue/Autographen/szd-thema4.xml",
    "o:szd.thema.6": "data/Issue/Freud/szd-thema6.xml",
    "o:szd.thema.7": "data/Issue/Masereel-Aufsatz/szd-thema7-masareel.xml",
    "o:szd.thema.8": "data/Issue/Familienkorrespondenz/szd-thema8.xml",
}


def _changed_konvolute(base: str) -> set[str]:
    """Repository paths of the Konvolute that differ between base and HEAD, deleted ones left out."""
    run = subprocess.run(
        ["git", "-C", str(ROOT), "diff", "--name-only", "--diff-filter=d", base, "HEAD", "--", staging.KONVOLUT_DIR],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    return set(run.stdout.split("\n")) - {""}


def _names_pid(pid: str, content: bytes) -> bool:
    return staging.own_pid(pid.removeprefix("o:"), content.decode("utf-8"))


def main() -> int:
    staging.szd_io.console_utf8()
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--base", default=BASE, help="commit whose Konvolute equal production")
    args = parser.parse_args()
    if staging.inside_repository(args.out):
        sys.exit(f"{args.out} lies inside the repository")

    files = staging.szd_io.head_files(ROOT, "data/")
    if staging.check_data.summarise(staging.check_data.check(files)):
        sys.exit("data checks failed, no package built")
    changed = _changed_konvolute(args.base)
    (_, _, indexes), (_, _, holdings), (_, _, konvolute) = staging.package_groups(files)[0]
    folders = {
        "1-klawiter": {pid: path for pid, path, _ in holdings if pid == KLAWITER},
        "2-indizes": {pid: path for pid, path, _ in indexes},
        "3-bestaende": {pid: path for pid, path, _ in holdings if pid != KLAWITER},
        "4-korrespondenz-konvolute": {pid: path for pid, path, _ in konvolute if path in changed},
        "5-themenseiten": THEMES,
    }
    wrong = [path for objects in folders.values() for pid, path in objects.items() if not _names_pid(pid, files[path])]
    local = [path for objects in folders.values() for path in objects.values() if b'"file:/' in files[path]]
    if wrong or local:
        sys.exit(f"no package built. Without their own PID: {wrong}. With a local image reference: {local}")

    package = {
        f"{folder}/{Path(path).name}": files[path] for folder, objects in folders.items() for path in objects.values()
    }
    query = staging.szd_io.head_files(ROOT, "gams/query/", ".sparql")["gams/query/fulltext_search.sparql"]
    package["8-suchabfrage/fulltext_search.sparql"] = query
    package["7-website-texte/MISCELLANEOUS.xml"] = staging.szd_io.head_files(ROOT, "webpage/")[
        "webpage/MISCELLANEOUS.xml"
    ]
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
    left_out = [Path(path).name for path in staging.package_groups(files)[1]]
    print(f"data state {staging.szd_io.head_commit(ROOT)}, left out without own PID: {left_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

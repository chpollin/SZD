"""Checks for build_production_package.py against the committed data."""

from __future__ import annotations

import tomllib

import build_production_package as bpp
import pytest

# Production objects whose files name no PID of their own (knowledge/plan.md, Konvolute).
DEFECTIVE = {
    "szd.korrespondenzen.judischer-jugendverein",
    "szd.korrespondenzen.judischer-jugendverein-dusseldorf",
    "szd.korrespondenzen.rascher-und-cie",
}


def test_own_pid_across_line_breaks_and_not_by_prefix():
    assert bpp.own_pid("o:szd.x", b'<idno type="PID">\r\n   o:szd.x\r\n</idno>')
    assert not bpp.own_pid("o:szd.x", b'<idno type="PID">o:szd.x.y</idno>')


def test_only_the_known_defective_konvolute_are_left_out():
    files = bpp.szd_io.head_files(bpp.ROOT, bpp.KONVOLUT_DIR)
    found, left_out = bpp.konvolute(files)
    assert {path.rsplit("/", 1)[1][:-4] for path in left_out} == DEFECTIVE
    assert found and len(found) + len(left_out) == len(files)


def test_the_harness_excludes_the_same_defective_konvolute():
    config = tomllib.loads((bpp.ROOT / "local-test-build" / "gams-objects.toml").read_text(encoding="utf-8"))
    excluded = {pid for entry in config["objects"] for pid in entry.get("exclude", [])}
    assert excluded == {f"o:{stem}" for stem in DEFECTIVE}


def test_every_theme_page_is_listed():
    files = bpp.szd_io.head_files(bpp.ROOT, "data/Issue/")
    assert {path for path in files if path.rsplit("/", 1)[1].startswith("szd-thema")} == set(bpp.THEMES.values())


def test_changed_since_names_what_differs_from_the_base(monkeypatch):
    assert bpp.changed_since("HEAD") == set()
    # Between these two commits only the Klawiter file changed under data/.
    run = bpp.subprocess.run
    monkeypatch.setattr(
        bpp.subprocess, "run", lambda cmd, **kw: run(["bf56710d" if c == "HEAD" else c for c in cmd], **kw)
    )
    assert bpp.changed_since("cd6d950f") == {"data/Klawiter/SZDKLA.xml"}


def test_every_fixed_file_names_its_own_pid():
    files = bpp.szd_io.head_files(bpp.ROOT, "data/")
    fixed = {**bpp.INDEXES, **bpp.HOLDINGS, **bpp.THEMES}
    assert not [pid for pid, path in fixed.items() if not bpp.own_pid(pid, files[path])]


def test_out_inside_the_repository_is_refused(monkeypatch):
    monkeypatch.setattr("sys.argv", ["build", "--out", str(bpp.ROOT / "tmp-package"), "--base", "HEAD"])
    with pytest.raises(SystemExit, match="inside the repository"):
        bpp.main()

"""Checks for read_back.py with small files. None of them asks a server."""

from __future__ import annotations

import urllib.request

import pytest
import read_back as rb

RDF = """<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#" xmlns:s="urn:s:">
<rdf:Description rdf:about="urn:a"><s:who rdf:nodeID="{node}"/></rdf:Description>
<rdf:Description rdf:nodeID="{node}"><s:name>{name}</s:name></rdf:Description></rdf:RDF>"""


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    def refuse(*_args, **_kwargs):
        raise AssertionError("a test asked a server")

    monkeypatch.setattr(urllib.request, "urlopen", refuse)


def write(path, text):
    path.write_text(text, encoding="utf-8")
    return path


def test_blank_nodes_count_by_what_is_said_about_them(tmp_path):
    one = rb.statements(write(tmp_path / "1.xml", RDF.format(node="x", name="Zweig")))
    same = rb.statements(write(tmp_path / "2.xml", RDF.format(node="y", name="Zweig")))
    other = rb.statements(write(tmp_path / "3.xml", RDF.format(node="x", name="Zwieg")))
    assert one == same
    assert rb.compare_graphs(other, one)["missing"] == 2


def test_tei_ignores_layout_and_attribute_order_only(tmp_path):
    served = write(tmp_path / "1.xml", '<a x="1" y="2">\n  <b>Der  Zwang</b></a>')
    assert not rb.compare_tei(served, write(tmp_path / "2.xml", '<a y="2" x="1"><b>Der Zwang</b></a>'))
    assert rb.compare_tei(served, write(tmp_path / "3.xml", '<a y="2" x="1"><b>Der Zwank</b></a>'))
    assert rb.compare_tei(served, write(tmp_path / "4.xml", '<a y="2" x="1"><b>Der Zwang</b><b/></a>'))


def test_no_server_is_asked_without_the_switch(tmp_path):
    assert len(rb.saved("klawiter", tmp_path, may_fetch=False)) == 2


def test_a_saved_file_is_not_asked_for_again(tmp_path):
    for name in rb.SERVED["klawiter"]:
        write(tmp_path / name, "<a/>")
    assert not rb.saved("klawiter", tmp_path, may_fetch=True)

"""Rules of set_direction.py on records cut to their names."""

import sys
from pathlib import Path

import pytest
from lxml import etree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from set_direction import between_others, direction, process

ZWEIG = (
    '<persName ref="{}"><surname>Zweig</surname> <forename>Stefan</forename></persName>'
)
OTHER = '<persName ref="http://d-nb.info/gnd/118535781"><surname>Friedenthal</surname></persName>'
UNKNOWN = "<persName>Unbekannt/Unidentified</persName>"


def _corresp(sent: str, received: str) -> etree._Element:
    return etree.fromstring(
        '<correspDesc xmlns="http://www.tei-c.org/ns/1.0" type="toZweig">'
        f'<correspAction type="sent">{sent}</correspAction>'
        f'<correspAction type="received">{received}</correspAction></correspDesc>'
    )


@pytest.mark.parametrize(
    "ref",
    [
        "http://d-nb.info/gnd/118637479",
        "https://d-nb.info/gnd/118637479/",
        "#SZDPER.1560",
        "http://d-nb.info/gnd/118535781 http://d-nb.info/gnd/118637479",
    ],
)
def test_zweig_is_found_in_every_form_of_reference(ref):
    zweig = ZWEIG.format(ref)
    assert direction(_corresp(zweig, OTHER)) == "fromZweig"
    assert direction(_corresp(OTHER, zweig)) == "toZweig"
    assert not between_others(_corresp(zweig, OTHER))


def test_a_longer_index_number_is_someone_else():
    assert direction(_corresp(ZWEIG.format("#SZDPER.15601"), OTHER)) is None


def test_third_parties_need_an_identified_name_on_both_sides():
    assert between_others(_corresp(OTHER, OTHER))
    assert not between_others(_corresp(UNKNOWN, OTHER))
    assert not between_others(_corresp(OTHER, ""))


def test_zweig_named_without_number_is_no_third_party():
    assert not between_others(_corresp(ZWEIG.format(""), OTHER))
    assert not between_others(_corresp(ZWEIG.format(""), ZWEIG.format("")))


def test_only_the_start_tag_changes(tmp_path):
    head = (
        '<TEI xmlns="http://www.tei-c.org/ns/1.0">\r\n<biblFull xml:id="SZDKOR.a.1">'
        "<title>März</title>"
    )
    body = etree.tostring(
        _corresp(ZWEIG.format("#SZDPER.1560"), OTHER), encoding="unicode"
    )
    # In the files the namespace stands on the root alone.
    body = body.replace(' xmlns="http://www.tei-c.org/ns/1.0"', "")
    path = tmp_path / "a.xml"
    path.write_bytes(f"{head}{body}</biblFull></TEI>".encode())
    content, changes, open_cases = process(path, third_party=False)
    assert content == path.read_bytes().replace(b'type="toZweig"', b'type="fromZweig"')
    assert len(changes) == 1
    assert not open_cases

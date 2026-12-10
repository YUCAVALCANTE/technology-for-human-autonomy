"""Text that python-docx's Paragraph.text drops must reach the report, with a warning."""

import json
from html.parser import HTMLParser

from docx import Document
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

from lucid_docs import convert

W = nsdecls("w")
DATE = 'w:author="t" w:date="2026-01-01T00:00:00Z"'


def build(tmp_path, fill):
    source = tmp_path / "fidelity.docx"
    doc = Document()
    fill(doc)
    doc.save(source)
    output = convert(source, tmp_path / "report")
    data = json.loads(output.with_name("evidence.json").read_text(encoding="utf-8"))
    return data["units"][0], output.read_text(encoding="utf-8")


def texts(unit):
    return [block["text"] for block in unit["blocks"]]


def test_tracked_insertions_are_kept_and_deletions_dropped_with_warning(tmp_path):
    def fill(doc):
        p = doc.add_paragraph("Prazo de ")
        p._p.append(parse_xml(f'<w:ins {W} w:id="1" {DATE}><w:r><w:t>30 dias</w:t></w:r></w:ins>'))
        p._p.append(
            parse_xml(
                f'<w:del {W} w:id="2" {DATE}><w:r><w:delText>10 dias</w:delText></w:r></w:del>'
            )
        )

    unit, _ = build(tmp_path, fill)
    assert texts(unit) == ["Prazo de 30 dias"]
    assert any("alterações controladas" in w for w in unit["warnings"])


def test_fields_and_content_controls_keep_their_text(tmp_path):
    def fill(doc):
        p = doc.add_paragraph("Data: ")
        p._p.append(
            parse_xml(
                f'<w:fldSimple {W} w:instr="DATE"><w:r><w:t>9/12/2026</w:t></w:r></w:fldSimple>'
            )
        )
        p._p.append(
            parse_xml(
                f"<w:sdt {W}><w:sdtContent><w:r><w:t> · Maria</w:t></w:r></w:sdtContent></w:sdt>"
            )
        )

    unit, _ = build(tmp_path, fill)
    assert texts(unit) == ["Data: 9/12/2026 · Maria"]
    assert any("último valor calculado" in w for w in unit["warnings"])


def test_unfilled_content_control_placeholder_is_omitted(tmp_path):
    def fill(doc):
        p = doc.add_paragraph("Nome: ")
        p._p.append(
            parse_xml(
                f"<w:sdt {W}><w:sdtPr><w:showingPlcHdr/></w:sdtPr><w:sdtContent>"
                "<w:r><w:t>Clique aqui para inserir texto.</w:t></w:r></w:sdtContent></w:sdt>"
            )
        )

    unit, _ = build(tmp_path, fill)
    assert texts(unit) == ["Nome: "]
    assert any("não preenchido" in w for w in unit["warnings"])


def test_tabs_breaks_and_paragraph_properties(tmp_path):
    def fill(doc):
        p = doc.add_paragraph("A")
        run = p.add_run("B")
        run.add_tab()
        run.add_text("C")
        run.add_break()
        run.add_text("D")

    unit, _ = build(tmp_path, fill)
    assert texts(unit) == ["AB\tC\nD"]
    assert not unit["warnings"]


def test_title_style_is_a_heading(tmp_path):
    def fill(doc):
        doc.add_paragraph("Edital 12/2026", style="Title")
        doc.add_paragraph("Corpo.")

    unit, html = build(tmp_path, fill)
    assert unit["blocks"][0]["heading_level"] == 1
    assert 'href="#paragraph-1">Edital 12/2026</a>' in html


def test_lists_become_html_lists(tmp_path):
    def fill(doc):
        doc.add_paragraph("Documentos:")
        doc.add_paragraph("RG", style="List Bullet")
        doc.add_paragraph("CPF", style="List Bullet")
        doc.add_paragraph("Passo um", style="List Number")
        doc.add_paragraph("Passo dois", style="List Number")
        doc.add_paragraph("Fim.")

    unit, html = build(tmp_path, fill)
    kinds = [block["list_kind"] for block in unit["blocks"]]
    assert kinds == [None, "bullet", "bullet", "ordered", "ordered", None]
    assert unit["blocks"][1]["list_level"] == 0

    class Tags(HTMLParser):
        def __init__(self):
            super().__init__()
            self.seq = []

        def handle_starttag(self, tag, attrs):
            if tag in {"ul", "ol", "li"}:
                self.seq.append(tag)

    parsed = Tags()
    parsed.feed(html)
    # The index is a <ul> too; the document lists follow it.
    assert parsed.seq[-6:] == ["ul", "li", "li", "ol", "li", "li"]


def test_origin_links_are_short_with_descriptive_names(tmp_path):
    def fill(doc):
        doc.add_paragraph("Primeiro.")

    _, html = build(tmp_path, fill)
    assert 'aria-label="parágrafo 1 no original"' in html
    assert ">¶ 1</a>" in html
    assert 'title="word/document.xml:body/p[1]"' in html
    assert "Origem:" not in html

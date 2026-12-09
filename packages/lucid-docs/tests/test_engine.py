import hashlib
import json
import logging
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path

import pytest
from docx import Document
from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen.canvas import Canvas

from lucid_docs import DocumentError, convert


class HTML(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.links = []
        self.tags = []

    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if tag == "a":
            self.links.append(attrs["href"])


@pytest.fixture
def pdf(tmp_path):
    source = tmp_path / "reference.pdf"
    canvas = Canvas(str(source))
    canvas.drawString(50, 750, "Reference <script>alert(1)</script> & text")
    canvas.showPage()
    canvas.showPage()
    canvas.save()
    return source


@pytest.fixture
def docx(tmp_path):
    source = tmp_path / "reference.docx"
    doc = Document()
    doc.add_heading("Introdução", level=1)
    doc.add_paragraph("")
    doc.add_paragraph("Texto com acentuação & <script>exemplo</script>")
    doc.add_table(rows=1, cols=1).cell(0, 0).text = "Tabela sem cabeçalho"
    doc.add_heading("Conclusão", level=3)
    doc.save(source)
    return source


def report(source, tmp_path):
    original = source.read_bytes()
    output = convert(source, tmp_path / "report")
    data = json.loads(output.with_name("evidence.json").read_text(encoding="utf-8"))
    assert source.read_bytes() == original
    assert output.with_name(data["original"]).read_bytes() == original
    assert data["sha256"] == hashlib.sha256(original).hexdigest()
    html = output.read_text(encoding="utf-8")
    parsed = HTML()
    parsed.feed(html)
    assert len(parsed.ids) == len(set(parsed.ids))
    assert all(link[1:] in parsed.ids for link in parsed.links if link.startswith("#"))
    assert {"main", "nav", "h1", "h2"}.issubset(parsed.tags)
    assert "script" not in parsed.tags
    for unit in data["units"]:
        for block in unit["blocks"]:
            assert block["id"] in parsed.ids
            assert block["locator"]
    return data, html


def test_pdf_text_and_unextractable_page(pdf, tmp_path):
    data, html = report(pdf, tmp_path)
    assert len(data["units"]) == 2
    assert "Reference" in data["units"][0]["blocks"][0]["text"]
    assert data["units"][0]["blocks"][0]["page"] == 1
    assert data["units"][1]["warnings"]
    assert not data["units"][1]["blocks"]
    assert 'href="original.pdf#page=1"' in html
    assert "Página sem texto extraível" in html


def test_docx_paragraph_provenance_and_limits(docx, tmp_path):
    data, html = report(docx, tmp_path)
    blocks = data["units"][0]["blocks"]
    blocks = [block for block in blocks if block["table"] is None]
    assert [block["paragraph"] for block in blocks] == [1, 3, 4]
    assert blocks[1]["locator"] == "word/document.xml:body/p[3]"
    assert blocks[0]["heading_level"] == 1
    assert blocks[2]["heading_level"] == 3
    assert all(block["page"] is None for block in blocks)
    assert data["units"][0]["warnings"]
    assert "paginação estável" in html
    assert "&lt;script&gt;" in html


@pytest.mark.parametrize("extension", ["pdf", "docx", "txt"])
def test_invalid_inputs_leave_no_output(tmp_path, extension):
    source = tmp_path / f"bad.{extension}"
    source.write_bytes(b"PRIVATE DOCUMENT CONTENT")
    with pytest.raises(DocumentError) as error:
        convert(source, tmp_path / "report")
    assert "PRIVATE" not in str(error.value)
    assert not (tmp_path / "report").exists()


def test_no_overwrite_even_when_source_is_destination(docx, tmp_path):
    original = docx.read_bytes()
    with pytest.raises(DocumentError):
        convert(docx, docx)
    assert docx.read_bytes() == original
    destination = tmp_path / "existing"
    destination.mkdir()
    sentinel = destination / "index.html"
    sentinel.write_text("keep")
    with pytest.raises(DocumentError):
        convert(docx, destination)
    assert sentinel.read_text() == "keep"


def test_encrypted_pdf_is_explicit(pdf, tmp_path):
    writer = PdfWriter()
    writer.append(PdfReader(pdf))
    writer.encrypt("password")
    encrypted = tmp_path / "encrypted.pdf"
    writer.write(encrypted)
    with pytest.raises(DocumentError, match="criptografado"):
        convert(encrypted, tmp_path / "report")


def test_page_failure_keeps_other_pages(pdf, tmp_path, monkeypatch):
    from pypdf._page import PageObject

    real = PageObject.extract_text
    calls = 0

    def fail_one(self, *args, **kwargs):
        nonlocal calls
        calls += 1
        if calls == 1:
            raise ValueError("PRIVATE CONTENT")
        return real(self, *args, **kwargs)

    monkeypatch.setattr(PageObject, "extract_text", fail_one)
    data, html = report(pdf, tmp_path)
    assert len(data["units"]) == 2
    assert "Falha na extração" in html
    assert "PRIVATE" not in html


def test_image_only_pdf(tmp_path):
    from reportlab.lib.utils import ImageReader

    source = tmp_path / "image.pdf"
    canvas = Canvas(str(source))
    # Synthetic image, no personal or third-party documents.
    from PIL import Image

    canvas.drawImage(ImageReader(Image.new("RGB", (20, 20), "black")), 50, 700)
    canvas.save()
    data, _ = report(source, tmp_path)
    assert not data["units"][0]["blocks"]
    assert data["units"][0]["warnings"]


def test_cli(docx, tmp_path):
    result = subprocess.run(
        [sys.executable, "-m", "lucid_docs", str(docx), str(tmp_path / "cli")],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    assert (tmp_path / "cli" / "index.html").exists()
    result = subprocess.run(
        [sys.executable, "-m", "lucid_docs", str(docx), str(tmp_path / "cli")],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 2
    assert "Traceback" not in result.stderr


def test_output_failure_cleans_partial_report(docx, tmp_path, monkeypatch):
    original = Path.write_text

    def fail(self, *args, **kwargs):
        if self.name == "index.html":
            raise OSError("disk full")
        return original(self, *args, **kwargs)

    monkeypatch.setattr(Path, "write_text", fail)
    with pytest.raises(OSError):
        convert(docx, tmp_path / "report")
    assert not (tmp_path / "report").exists()
    assert not list(tmp_path.glob(".lucid-*"))


def test_library_diagnostics_do_not_leak_text(pdf, tmp_path, monkeypatch, caplog):
    from pypdf._page import PageObject

    logger = logging.getLogger("pypdf._reader")
    previous = logger.disabled

    def noisy_extract(self):
        logger.warning("PRIVATE CONTENT")
        return "Extracted text"

    monkeypatch.setattr(PageObject, "extract_text", noisy_extract)
    convert(pdf, tmp_path / "report")
    assert "PRIVATE" not in caplog.text
    assert logger.disabled == previous


def test_docx_table_with_header(tmp_path):
    from docx.oxml import OxmlElement

    source = tmp_path / "table.docx"
    doc = Document()
    table = doc.add_table(rows=3, cols=2)
    for row, values in enumerate([("Item", "Preço <b>"), ("Café", "R$ 5"), ("Pão", "R$ 1")]):
        for col, value in enumerate(values):
            table.cell(row, col).text = value
    header = table.rows[0]._tr.get_or_add_trPr()
    header.append(OxmlElement("w:tblHeader"))
    table.cell(2, 0).merge(table.cell(2, 1))
    doc.save(source)
    data, html = report(source, tmp_path)
    block = data["units"][0]["blocks"][0]
    assert block["locator"] == "word/document.xml:body/tbl[1]"
    assert block["header_rows"] == 1
    assert block["rows"][:2] == [["Item", "Preço <b>"], ["Café", "R$ 5"]]
    assert '<th scope="col">Item</th>' in html
    assert "<thead>" in html and "<tbody>" in html
    assert "Preço &lt;b&gt;" in html
    assert any("mescladas" in warning for warning in data["units"][0]["warnings"])
    assert not any("cabeçalho associado" in w for w in data["units"][0]["warnings"])


def test_docx_table_without_header_is_reported(docx, tmp_path):
    data, html = report(docx, tmp_path)
    tables = [block for block in data["units"][0]["blocks"] if block["table"]]
    assert tables[0]["rows"] == [["Tabela sem cabeçalho"]]
    assert "<th" not in html
    assert any("cabeçalho associado" in w for w in data["units"][0]["warnings"])


def test_size_limit_refuses_before_reading(pdf, tmp_path):
    with pytest.raises(DocumentError, match="excede"):
        convert(pdf, tmp_path / "report", max_megabytes=0.0001)
    assert not (tmp_path / "report").exists()


def test_page_limit(pdf, tmp_path):
    with pytest.raises(DocumentError, match="mais de 1 páginas"):
        convert(pdf, tmp_path / "report", max_pages=1)
    assert convert(pdf, tmp_path / "ok", max_pages=2).exists()


def test_docx_expanded_size_limit(tmp_path):
    import zipfile

    source = tmp_path / "bomb.docx"
    Document().save(source)
    with zipfile.ZipFile(source, "a", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("word/media/filler.bin", b"x" * 3_000_000)
    assert source.stat().st_size < 100_000
    with pytest.raises(DocumentError, match="descompactado"):
        convert(source, tmp_path / "report", max_megabytes=0.5)


def test_invalid_limits(pdf, tmp_path):
    with pytest.raises(DocumentError, match="positivos"):
        convert(pdf, tmp_path / "report", max_pages=0)


def test_cli_limit_flag(pdf, tmp_path):
    result = subprocess.run(
        [sys.executable, "-m", "lucid_docs", str(pdf), str(tmp_path / "cli"), "--max-pages", "1"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 2
    assert "PDF" in result.stderr

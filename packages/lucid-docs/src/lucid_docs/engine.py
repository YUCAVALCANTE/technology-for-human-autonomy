"""Extract from an immutable snapshot; publish a self-contained local report."""

from __future__ import annotations

import hashlib
import io
import json
import logging
import shutil
import sys
import tempfile
import warnings
from dataclasses import asdict, dataclass, field
from html import escape
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph
from pypdf import PdfReader


class DocumentError(ValueError):
    """An input cannot be processed (without exposing its contents)."""


@dataclass
class Block:
    id: str
    text: str
    locator: str
    page: int | None = None
    paragraph: int | None = None
    heading_level: int | None = None


@dataclass
class Unit:
    id: str
    label: str
    page: int | None = None
    blocks: list[Block] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


@dataclass
class Evidence:
    schema_version: str
    format: str
    sha256: str
    original: str
    units: list[Unit]
    warnings: list[str]


def _pdf(data: bytes) -> tuple[list[Unit], list[str]]:
    # pypdf warnings can contain document data. Keep diagnostics in our report.
    loggers = [
        logging.getLogger(name)
        for name in tuple(sys.modules)
        if name == "pypdf" or name.startswith("pypdf.")
    ]
    previous = [(logger, logger.disabled) for logger in loggers]
    for logger in loggers:
        logger.disabled = True
    try:
        reader = PdfReader(io.BytesIO(data), strict=True)
        if reader.is_encrypted:
            raise DocumentError("PDF criptografado não suportado; forneça uma cópia desbloqueada.")
        units = []
        for number, page in enumerate(reader.pages, 1):
            unit = Unit(f"page-{number}", f"Página {number}", page=number)
            try:
                text = page.extract_text() or ""
            except Exception:
                unit.warnings.append("Falha na extração desta página; consulte o original.")
            else:
                if not text.strip():
                    unit.warnings.append(
                        "Página sem texto extraível: pode estar vazia ou conter apenas imagens. "
                        "OCR não executado; consulte o original."
                    )
                else:
                    unit.blocks.append(
                        Block(f"page-{number}-text", text, f"pdf:page={number}", page=number)
                    )
            units.append(unit)
        return units, [
            "A ordem e o conteúdo extraídos podem divergir da apresentação visual. "
            "Imagens, tabelas, fórmulas e anotações não são reconstruídas."
        ]
    finally:
        for logger, disabled in previous:
            logger.disabled = disabled


def _docx(data: bytes) -> tuple[list[Unit], list[str]]:
    document = Document(io.BytesIO(data))
    unit = Unit("document", "Corpo do documento")
    paragraph_number = 0
    for child in document.element.body:
        if child.tag == qn("w:p"):
            paragraph_number += 1
            paragraph = Paragraph(child, document)
            # Paragraph.text includes hyperlink display text in python-docx >=1.2.
            text = paragraph.text
            locator = f"word/document.xml:body/p[{paragraph_number}]"
            heading = None
            style = paragraph.style
            if style is not None and style.name and style.name.startswith("Heading "):
                suffix = style.name.removeprefix("Heading ")
                if suffix.isdigit():
                    heading = min(max(int(suffix), 1), 9)
            if text.strip():
                unit.blocks.append(
                    Block(
                        f"paragraph-{paragraph_number}",
                        text,
                        locator,
                        paragraph=paragraph_number,
                        heading_level=heading,
                    )
                )
            if child.xpath(".//w:drawing | .//w:pict | .//w:object | .//m:oMath"):
                unit.warnings.append(
                    f"Parágrafo {paragraph_number}: objeto visual ou fórmula não extraído."
                )
        elif child.tag != qn("w:sectPr"):
            unit.warnings.append(
                "Elemento do corpo não extraído (por exemplo, tabela ou controle de conteúdo); "
                "consulte word/document.xml no original."
            )
    if not unit.blocks:
        unit.warnings.append("Nenhum parágrafo textual extraído; consulte o original.")
    return [unit], [
        "DOCX não tem paginação estável: a origem usa o índice do parágrafo no XML, "
        "incluindo parágrafos vazios. Cabeçalhos, rodapés, notas, comentários, revisões, "
        "listas, imagens e tabelas não são reconstruídos."
    ]


def _html(evidence: Evidence, language: str) -> str:
    e = escape
    parts = [
        "<!doctype html>",
        f'<html lang="{e(language, quote=True)}">',
        '<head><meta charset="utf-8"><meta name="viewport" content="width=device-width">',
        "<title>Lucid — alternativa textual</title>",
        "<style>body{font:1.1rem/1.6 system-ui;max-width:75ch;margin:auto;padding:1.5rem;"
        "color:#171717;background:#fff}a{color:#0645ad}a:focus-visible{outline:3px solid "
        "#111;outline-offset:3px}.text{white-space:pre-wrap;overflow-wrap:anywhere}</style>",
        '</head><body><a href="#content">Ir para o conteúdo</a>',
        "<header><h1>Alternativa textual do documento</h1>",
        "<p>Extração automática; confira as lacunas e compare com o original.</p>",
        f'<p><a href="{e(evidence.original)}">Abrir documento original preservado</a> · '
        '<a href="evidence.json">Evidências em JSON</a></p></header>',
        '<nav aria-label="Índice"><h2>Índice</h2><ul>',
    ]
    for unit in evidence.units:
        parts.append(f'<li><a href="#{unit.id}">{e(unit.label)}</a></li>')
        for block in unit.blocks:
            if block.heading_level:
                parts.append(f'<li><a href="#{block.id}">{e(block.text)}</a></li>')
    parts.extend(['</ul></nav><main id="content"><h2>Limites e avisos</h2><ul>'])
    parts.extend(f"<li>{e(warning)}</li>" for warning in evidence.warnings)
    parts.append("</ul>")
    for unit in evidence.units:
        parts.append(
            f'<section aria-labelledby="{unit.id}"><h2 id="{unit.id}">{e(unit.label)}</h2>'
        )
        for warning in unit.warnings:
            parts.append(f"<p><strong>Aviso:</strong> {e(warning)}</p>")
        for block in unit.blocks:
            # Keep the document outline valid even when source heading levels skip.
            tag = "h3" if block.heading_level else "p"
            parts.append(f'<{tag} class="text" id="{block.id}">{e(block.text)}</{tag}>')
            source = evidence.original
            label = f"Origem: parágrafo {block.paragraph} — {block.locator}"
            if block.page:
                source += f"#page={block.page}"
                label = f"Origem: página {block.page}"
            parts.append(f'<p><a href="{e(source)}">{e(label)}</a></p>')
        parts.append("</section>")
    parts.append("</main></body></html>")
    return "\n".join(parts)


def convert(source: str | Path, destination: str | Path, *, language: str = "pt-BR") -> Path:
    """Create a new report directory; never overwrite a source or existing output.

    Returns the path to index.html. The destination's parent must already exist.
    Files are extracted from the same bytes whose SHA-256 is recorded and copied.
    """
    source, destination = Path(source), Path(destination)
    kind = source.suffix.lower()
    if kind not in {".pdf", ".docx"}:
        raise DocumentError("Formato não suportado; use PDF ou DOCX.")
    if destination.exists():
        raise DocumentError("A pasta de saída já existe; escolha uma pasta nova.")
    if not destination.parent.is_dir():
        raise DocumentError("A pasta pai da saída precisa existir.")
    try:
        data = source.read_bytes()
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            units, notices = _pdf(data) if kind == ".pdf" else _docx(data)
    except DocumentError:
        raise
    except Exception:
        raise DocumentError(
            "Não foi possível ler o documento; verifique o formato e a integridade."
        ) from None
    evidence = Evidence(
        "1.0", kind[1:], hashlib.sha256(data).hexdigest(), f"original{kind}", units, notices
    )
    staging = Path(tempfile.mkdtemp(prefix=".lucid-", dir=destination.parent))
    claimed = False
    try:
        (staging / evidence.original).write_bytes(data)
        (staging / "evidence.json").write_text(
            json.dumps(asdict(evidence), ensure_ascii=False, indent=2), encoding="utf-8"
        )
        (staging / "index.html").write_text(_html(evidence, language), encoding="utf-8")
        # mkdir provides exclusive ownership even when another writer races us.
        destination.mkdir()
        claimed = True
        for file in staging.iterdir():
            shutil.move(str(file), str(destination / file.name))
    except Exception:
        if claimed:
            shutil.rmtree(destination)
        raise
    finally:
        shutil.rmtree(staging)
    return destination / "index.html"

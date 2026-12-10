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
import zipfile
from dataclasses import asdict, dataclass, field
from html import escape
from pathlib import Path
from typing import Any

from docx import Document
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph
from pypdf import PdfReader


class DocumentError(ValueError):
    """An input cannot be processed (without exposing its contents)."""


MAX_MEGABYTES = 50
MAX_PAGES = 1000
# A DOCX is a ZIP: limit the expanded size too, so a small archive cannot exhaust memory.
DOCX_EXPANSION = 4


@dataclass
class Block:
    id: str
    text: str
    locator: str
    page: int | None = None
    paragraph: int | None = None
    heading_level: int | None = None
    table: int | None = None
    rows: list[list[str]] | None = None
    header_rows: int = 0
    list_kind: str | None = None
    list_level: int | None = None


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


def _pdf(data: bytes, max_pages: int) -> tuple[list[Unit], list[str]]:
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
        if len(reader.pages) > max_pages:
            raise DocumentError(
                f"O PDF tem mais de {max_pages} páginas; aumente o limite se confiar no arquivo."
            )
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


def _table(element: Any, document: Any, number: int, unit: Unit) -> Block:
    rows: list[list[str]] = []
    header_rows = 0
    merged = nested = False
    flags: set[str] = set()
    for row_number, tr in enumerate(element.xpath("./w:tr"), 1):
        if row_number == header_rows + 1 and tr.xpath("./w:trPr/w:tblHeader"):
            marks = tr.xpath("./w:trPr/w:tblHeader/@w:val")
            if not marks or marks[0] not in {"0", "false", "off"}:
                header_rows += 1
        cells = []
        for tc in tr.xpath("./w:tc"):
            if tc.xpath("./w:tcPr/w:gridSpan | ./w:tcPr/w:vMerge | ./w:tcPr/w:hMerge"):
                merged = True
            if tc.xpath(".//w:tbl"):
                nested = True
            texts = [_paragraph_text(p) for p in tc.xpath("./w:p")]
            flags |= set().union(*(found for _, found in texts))
            cells.append("\n".join(text for text, _ in texts))
        rows.append(cells)
    if not header_rows:
        unit.warnings.append(
            f"Tabela {number}: nenhuma linha marcada como cabeçalho no Word "
            "(Repetir como linha de cabeçalho); as células não têm cabeçalho associado."
        )
    if merged:
        unit.warnings.append(
            f"Tabela {number}: células mescladas aparecem como células simples; "
            "confira a estrutura no original."
        )
    if nested:
        unit.warnings.append(f"Tabela {number}: tabelas aninhadas não extraídas.")
    if flags:
        unit.warnings.append(
            f"Tabela {number}: tem alterações controladas, campos ou controles não "
            "preenchidos; inserções aparecem aceitas, campos com o último valor calculado. "
            "Confira no original."
        )
    text = "\n".join("\t".join(cells) for cells in rows)
    return Block(
        f"table-{number}",
        text,
        f"word/document.xml:body/tbl[{number}]",
        table=number,
        rows=rows,
        header_rows=header_rows,
    )


# Subtrees whose text is not part of the visible, accepted document.
_SKIP = {
    qn("w:pPr"),
    qn("w:rPr"),
    qn("w:del"),
    qn("w:moveFrom"),
    qn("w:txbxContent"),
    qn("w:instrText"),
    qn("w:delInstrText"),
    "{http://schemas.openxmlformats.org/markup-compatibility/2006}Fallback",
}
_REVISIONS = {qn("w:ins"), qn("w:del"), qn("w:moveTo"), qn("w:moveFrom")}
_FIELDS = {qn("w:fldSimple"), qn("w:fldChar")}


def _paragraph_text(element: Any) -> tuple[str, set[str]]:
    """Visible text of a w:p with tracked changes accepted, plus what needs a warning.

    python-docx's Paragraph.text skips runs inside insertions, fields and inline
    content controls; reading every w:t in document order keeps them.
    """
    parts: list[str] = []
    flags: set[str] = set()

    def walk(node: Any) -> None:
        for child in node:
            tag = child.tag
            if tag in _REVISIONS:
                flags.add("revision")
            if tag in _FIELDS:
                flags.add("field")
            if tag in _SKIP:
                continue
            # Unknown elements are plain lxml nodes without the w: prefix map; use find.
            placeholder = f"{qn('w:sdtPr')}/{qn('w:showingPlcHdr')}"
            if tag == qn("w:sdt") and child.find(placeholder) is not None:
                flags.add("placeholder")
                continue
            if tag == qn("w:t"):
                parts.append(child.text or "")
            elif tag == qn("w:tab"):
                parts.append("\t")
            elif tag in (qn("w:br"), qn("w:cr")):
                parts.append("\n")
            elif tag == qn("w:noBreakHyphen"):
                parts.append("-")
            walk(child)

    walk(element)
    return "".join(parts), flags


def _numbering_format(document: Any, num_id: str, level: int) -> str | None:
    try:
        numbering = document.part.numbering_part.element
    except Exception:
        return None
    abstract = numbering.xpath(f'./w:num[@w:numId="{num_id}"]/w:abstractNumId/@w:val')
    if not abstract:
        return None
    formats = numbering.xpath(
        f'./w:abstractNum[@w:abstractNumId="{abstract[0]}"]/w:lvl[@w:ilvl="{level}"]'
        "/w:numFmt/@w:val"
    )
    return str(formats[0]) if formats else None


def _list_info(element: Any, style: Any, document: Any) -> tuple[str, int] | None:
    """Bullet or numbered list item, from the paragraph or its style chain."""
    num_ids = element.xpath("./w:pPr/w:numPr/w:numId/@w:val")
    levels = element.xpath("./w:pPr/w:numPr/w:ilvl/@w:val")
    current = style
    while not num_ids and current is not None:
        num_ids = current.element.xpath("./w:pPr/w:numPr/w:numId/@w:val")
        levels = levels or current.element.xpath("./w:pPr/w:numPr/w:ilvl/@w:val")
        current = current.base_style
    if not num_ids or num_ids[0] == "0":
        return None
    level = int(levels[0]) if levels and str(levels[0]).isdigit() else 0
    kind = _numbering_format(document, str(num_ids[0]), level)
    if kind == "none":
        return None
    return ("bullet" if kind == "bullet" else "ordered"), min(level, 8)


def _docx(data: bytes, max_bytes: int) -> tuple[list[Unit], list[str]]:
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        if sum(info.file_size for info in archive.infolist()) > max_bytes * DOCX_EXPANSION:
            raise DocumentError(
                "O DOCX descompactado excede o limite de tamanho; aumente o limite se confiar no "
                "arquivo."
            )
    document = Document(io.BytesIO(data))
    unit = Unit("document", "Corpo do documento")
    paragraph_number = 0
    table_number = 0
    for child in document.element.body:
        if child.tag == qn("w:p"):
            paragraph_number += 1
            paragraph = Paragraph(child, document)
            text, flags = _paragraph_text(child)
            locator = f"word/document.xml:body/p[{paragraph_number}]"
            heading = None
            style = paragraph.style
            if style is not None and style.name == "Title":
                heading = 1
            elif style is not None and style.name and style.name.startswith("Heading "):
                suffix = style.name.removeprefix("Heading ")
                if suffix.isdigit():
                    heading = min(max(int(suffix), 1), 9)
            listing = None if heading else _list_info(child, style, document)
            if text.strip():
                unit.blocks.append(
                    Block(
                        f"paragraph-{paragraph_number}",
                        text,
                        locator,
                        paragraph=paragraph_number,
                        heading_level=heading,
                        list_kind=listing[0] if listing else None,
                        list_level=listing[1] if listing else None,
                    )
                )
            if "revision" in flags:
                unit.warnings.append(
                    f"Parágrafo {paragraph_number}: tem alterações controladas; o texto mostra "
                    "as inserções como aceitas e omite as exclusões. Confira no original."
                )
            if "field" in flags:
                unit.warnings.append(
                    f"Parágrafo {paragraph_number}: tem campo (data, número ou referência); "
                    "o texto mostra o último valor calculado pelo Word."
                )
            if "placeholder" in flags:
                unit.warnings.append(
                    f"Parágrafo {paragraph_number}: controle de conteúdo não preenchido; "
                    "o texto de exemplo foi omitido."
                )
            if child.xpath(".//w:drawing | .//w:pict | .//w:object | .//m:oMath"):
                unit.warnings.append(
                    f"Parágrafo {paragraph_number}: objeto visual ou fórmula não extraído."
                )
        elif child.tag == qn("w:tbl"):
            table_number += 1
            unit.blocks.append(_table(child, document, table_number, unit))
        elif child.tag != qn("w:sectPr"):
            unit.warnings.append(
                "Elemento do corpo não extraído (por exemplo, controle de conteúdo); "
                "consulte word/document.xml no original."
            )
    if not unit.blocks:
        unit.warnings.append("Nenhum parágrafo textual extraído; consulte o original.")
    return [unit], [
        "DOCX não tem paginação estável: a origem usa o índice do parágrafo ou da tabela no "
        "XML, incluindo parágrafos vazios. Tabelas simples e listas são reconstruídas; "
        "alterações controladas aparecem aceitas e campos mostram o último valor calculado, "
        "sempre com aviso. Células mescladas, cabeçalhos, rodapés, notas, comentários e "
        "imagens não são reconstruídos; a numeração das listas recomeça em cada lista."
    ]


def _table_html(block: Block) -> list[str]:
    e = escape
    rows = block.rows or []
    parts = [f'<table id="{block.id}"><caption>Tabela {block.table}</caption>']
    for index, cells in enumerate(rows):
        header = index < block.header_rows
        if index == 0 and header:
            parts.append("<thead>")
        if index == block.header_rows:
            parts.append("<tbody>")
        cell = '<th scope="col">' if header else "<td>"
        end = "</th>" if header else "</td>"
        parts.append("<tr>" + "".join(f"{cell}{e(text)}{end}" for text in cells) + "</tr>")
        if header and index == block.header_rows - 1:
            parts.append("</thead>")
    if rows and block.header_rows < len(rows):
        parts.append("</tbody>")
    parts.append("</table>")
    return parts


def _html(evidence: Evidence, language: str) -> str:
    e = escape
    parts = [
        "<!doctype html>",
        f'<html lang="{e(language, quote=True)}">',
        '<head><meta charset="utf-8"><meta name="viewport" content="width=device-width">',
        "<title>Lucid — alternativa textual</title>",
        "<style>body{font:1.1rem/1.6 system-ui;max-width:75ch;margin:auto;padding:1.5rem;"
        "color:#171717;background:#fff}a{color:#0645ad}a:focus-visible{outline:3px solid "
        "#111;outline-offset:3px}.text,td,th{white-space:pre-wrap;overflow-wrap:anywhere}"
        "table{border-collapse:collapse;margin:1rem 0}caption{text-align:left;font-weight:600}"
        "td,th{border:1px solid #767676;padding:.3rem .5rem;text-align:left;vertical-align:top}"
        ".origem{font-size:.8em;color:#4a4a4a;white-space:nowrap}.fonte{margin-top:-.5rem}"
        "</style>",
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
        open_list: str | None = None
        for block in unit.blocks:
            kind = block.list_kind
            if open_list and kind != open_list:
                parts.append(f"</{'ul' if open_list == 'bullet' else 'ol'}>")
                open_list = None
            if kind and not open_list:
                parts.append(f"<{'ul' if kind == 'bullet' else 'ol'}>")
                open_list = kind
            # A short visible mark with a descriptive name: screen readers say
            # "parágrafo 3 no original" once, instead of a long locator per block.
            source = evidence.original
            if block.page:
                source += f"#page={block.page}"
                name, mark = f"página {block.page} no original", f"pág. {block.page}"
            elif block.table:
                name, mark = f"tabela {block.table} no original", f"tabela {block.table}"
            else:
                name, mark = f"parágrafo {block.paragraph} no original", f"¶ {block.paragraph}"
            link = (
                f'<a class="origem" href="{e(source)}" aria-label="{e(name, quote=True)}" '
                f'title="{e(block.locator, quote=True)}">{e(mark)}</a>'
            )
            if block.rows is not None:
                parts.extend(_table_html(block))
                parts.append(f'<p class="fonte">{link}</p>')
            elif block.heading_level:
                # Keep the document outline valid even when source heading levels skip.
                parts.append(f'<h3 class="text" id="{block.id}">{e(block.text)}</h3>')
                parts.append(f'<p class="fonte">{link}</p>')
            else:
                tag = "li" if kind else "p"
                indent = (
                    f' style="margin-left:{block.list_level * 1.5}em"' if block.list_level else ""
                )
                parts.append(
                    f'<{tag} class="text" id="{block.id}"{indent}>{e(block.text)} {link}</{tag}>'
                )
        if open_list:
            parts.append(f"</{'ul' if open_list == 'bullet' else 'ol'}>")
        parts.append("</section>")
    parts.append("</main></body></html>")
    return "\n".join(parts)


def convert(
    source: str | Path,
    destination: str | Path,
    *,
    language: str = "pt-BR",
    max_megabytes: float = MAX_MEGABYTES,
    max_pages: int = MAX_PAGES,
) -> Path:
    """Create a new report directory; never overwrite a source or existing output.

    Returns the path to index.html. The destination's parent must already exist.
    Files are extracted from the same bytes whose SHA-256 is recorded and copied.
    Inputs above max_megabytes (a DOCX also when expanded) or max_pages are refused
    before extraction, so an oversized or hostile file cannot exhaust the machine.
    """
    if max_megabytes <= 0 or max_pages <= 0:
        raise DocumentError("Os limites de tamanho e de páginas precisam ser positivos.")
    max_bytes = int(max_megabytes * 1024 * 1024)
    source, destination = Path(source), Path(destination)
    kind = source.suffix.lower()
    if kind not in {".pdf", ".docx"}:
        raise DocumentError("Formato não suportado; use PDF ou DOCX.")
    if destination.exists():
        raise DocumentError("A pasta de saída já existe; escolha uma pasta nova.")
    if not destination.parent.is_dir():
        raise DocumentError("A pasta pai da saída precisa existir.")
    try:
        if source.stat().st_size > max_bytes:
            raise DocumentError(
                f"O arquivo excede {max_megabytes:g} MB; aumente o limite se confiar nele."
            )
        data = source.read_bytes()
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            units, notices = _pdf(data, max_pages) if kind == ".pdf" else _docx(data, max_bytes)
    except DocumentError:
        raise
    except Exception:
        raise DocumentError(
            "Não foi possível ler o documento; verifique o formato e a integridade."
        ) from None
    evidence = Evidence(
        "1.2", kind[1:], hashlib.sha256(data).hexdigest(), f"original{kind}", units, notices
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

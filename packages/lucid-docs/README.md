# Lucid — Accessible Document Engine

**Turn PDF and DOCX files into navigable, screen-reader-friendly HTML, locally, without losing
where each piece of text came from and without hiding what could not be extracted.**

[Português](https://github.com/YUCAVALCANTE/technology-for-human-autonomy/blob/main/packages/lucid-docs/README.pt-BR.md)
· [Issue #2](https://github.com/YUCAVALCANTE/technology-for-human-autonomy/issues/2)
· [Accessibility review](https://github.com/YUCAVALCANTE/technology-for-human-autonomy/blob/main/packages/lucid-docs/ACCESSIBILITY.md)

> **Status: alpha (0.1.0a4).** Usable, tested on Linux, Windows and macOS, but the manual
> screen-reader review required for the stable 0.1.0 is still pending. The first alpha was
> published as `ode-lucid`; the package is now `lucid-docs`.

## Why

Public notices, contracts and forms often arrive as PDFs that a screen reader cannot follow, or
as Word files whose tables lose their structure. Lucid produces an accessible text alternative
and, for every block, a link back to the exact page, paragraph or table in the original, plus
explicit warnings for everything it could not represent. You always know what to double-check.

## Install and use

Python 3.11 or newer. Alpha versions are pre-releases, hence `--pre`:

```sh
python -m pip install --pre lucid-docs
lucid-docs document.pdf report
lucid-docs document.docx report-docx --lang en
```

Open `report/index.html` in a browser. Everything runs locally: no telemetry, no server, no
network requests. The CLI returns 0 on success (including when gaps were recorded) and 2 on
error, and never writes document text into diagnostic messages. Messages and the generated
page are currently in Portuguese; `--lang` sets the document language declared in the HTML.

```python
from lucid_docs import convert

index_html = convert("document.pdf", "report")
```

Each report folder holds `index.html`, `evidence.json` and a byte-for-byte copy of the input
(`original.pdf` or `original.docx`) identified by its SHA-256. Existing output is never
overwritten. The report contains the full text and the original: treat the whole folder as a
sensitive document.

## What it extracts

| Input | Result | Link back to the source |
| --- | --- | --- |
| Text PDF | One section per page, with the page text | `original.pdf#page=N` |
| Image-only or empty PDF page | A warning (no OCR in this version) | page number |
| DOCX paragraphs | Paragraphs, Word headings and the Title style, with a table of contents | `word/document.xml:body/p[N]` |
| DOCX lists | Bulleted and numbered lists become `<ul>` and `<ol>`, with their level | `word/document.xml:body/p[N]` |
| Tracked changes, fields, content controls | Text kept as Word shows it: insertions accepted, deletions dropped, fields with their last computed value; each case is flagged | `word/document.xml:body/p[N]` |
| DOCX tables | Real HTML tables; rows marked "Repeat as header row" in Word become `<th>` headers | `word/document.xml:body/tbl[N]` |

Lucid reports, instead of guessing: a table with no header row marked in Word, merged cells,
nested tables, images, formulas, tracked changes, fields, unfilled content controls (their
placeholder text is left out), body-level content controls and pages without extractable text
all produce warnings in the page and in `evidence.json`. Each block ends with a short link to its
source (`¶ 3`, `pág. 2`) whose accessible name says where it points, so a screen reader hears it
once per block without the full locator.

## Safety limits

Files are refused before extraction when they exceed `--max-mb` (default 50 MB; for DOCX the
expanded ZIP is limited to 4× that) or a PDF has more than `--max-pages` (default 1000) pages.
Raise the limits only for files you trust. There is no sandbox or time limit yet.

```python
convert("big.pdf", "report", max_megabytes=200, max_pages=5000)
```

## Evidence schema 1.2

Top-level keys: `schema_version`, `format`, `sha256`, `original`, `warnings`, `units`. Each unit
has `id`, `label`, `page`, `blocks` and `warnings`. Each block has `id`, `text`, `locator`,
`page`, `paragraph`, `heading_level`, `table`, `rows`, `header_rows`, `list_kind` (`bullet` or
`ordered`) and `list_level`; fields that do not apply are `null` (or `0` for `header_rows`). Table blocks carry the cell text in `rows` and a
tab-separated version in `text`. Numbering starts at 1. Version 1.1 added the table fields and
1.2 the list fields; earlier readers keep working.

## Limits

No OCR. Encrypted PDFs are refused. Headings are not inferred from PDF font sizes yet, and PDF
pages are one block each, without paragraph splitting. Complex layouts, multi-column reading
order, formulas, images, headers, footers, notes and comments are not reconstructed, and list
numbering restarts in each list; DOCX hyperlinks keep their visible text but not their targets. Lucid does not
remediate PDF/UA or certify WCAG conformance. The preserved original is the reference for
anything the extraction does not represent.

## Development

```sh
cd packages/lucid-docs
python -m pip install -e ".[dev]"
ruff check . && ruff format --check . && mypy src && pytest -q
python -m build && twine check --strict dist/*
```

Tests build synthetic documents only (no personal or third-party files). Alpha releases are
published to PyPI with Trusted Publishing when a `lucid-v<version>` tag is pushed; the tag must
match `pyproject.toml`. The stable 0.1.0 waits for the screen-reader review.

Apache-2.0 · Yury Cavalcante

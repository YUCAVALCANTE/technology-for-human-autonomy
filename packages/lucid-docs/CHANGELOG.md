# Changelog

## 0.1.0a4 — 2026-12-10

- Fixed: text inside tracked insertions, fields and inline content controls was silently dropped
  from DOCX paragraphs and table cells. It is now kept as Word shows it, with a warning.
- Unfilled content controls: placeholder text is left out, with a warning.
- The Title style counts as a heading and appears in the table of contents.
- Bulleted and numbered lists become `<ul>`/`<ol>`; evidence schema 1.2 adds `list_kind` and
  `list_level`.
- Source links are short (`¶ 3`, `pág. 2`) with descriptive accessible names, so screen readers
  no longer hear a long locator after every paragraph.

## 0.1.0a3 — 2026-12-09

- DOCX tables become HTML tables, with `<th>` headers for rows marked "Repeat as header row" in Word.
- Warnings for tables without a header row, merged cells and nested tables.
- Size and page limits (`--max-mb`, `--max-pages`; `max_megabytes`, `max_pages`), including the
  expanded size of DOCX archives.
- Evidence schema 1.1: block fields `table`, `rows` and `header_rows`.
- README in English (Portuguese in `README.pt-BR.md`), keywords, classifiers and project links.

## 0.1.0a2 — 2026-12-09

- Package renamed from `ode-lucid` to `lucid-docs` (import `lucid_docs`, command `lucid-docs`).

## 0.1.0a1 — 2026-12-09

- First alpha, published as `ode-lucid`: PDF and DOCX extraction, HTML with table of contents and
  source links, JSON evidence and a preserved original identified by SHA-256.

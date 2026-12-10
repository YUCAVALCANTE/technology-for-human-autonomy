# Lucid — Accessible Document Engine

[English](README.md) · Implementação inicial da [issue #2](https://github.com/YUCAVALCANTE/technology-for-human-autonomy/issues/2).
Versão **0.1.0a4**, ainda sem liberação estável: revisão com leitor de tela pendente.
No PyPI como `lucid-docs`; a primeira alpha (0.1.0a1) saiu com o nome `ode-lucid`, hoje
substituído. Pacote independente em `packages/lucid-docs` enquanto não ganha repositório próprio.
Estrutura `src`, setuptools, licença, verificações e build derivados de
[`ode-template`](https://github.com/YUCAVALCANTE/ode-template).

## Instalação e uso

Python 3.11 ou superior. A versão alpha está no PyPI como pré-release, por isso o `--pre`:

```sh
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .venv/Scripts/Activate.ps1
python -m pip install --pre lucid-docs
# ou, a partir de um clone deste repositório: python -m pip install ./packages/lucid-docs
lucid-docs documento.pdf relatorio
lucid-docs documento.docx relatorio-docx --lang pt-BR
```

A pasta de saída deve ser nova e sua pasta pai deve existir. Abra `relatorio/index.html`
no navegador. Tudo funciona localmente após instalar as dependências, sem telemetria,
servidor ou requisições externas. A CLI retorna 0 no sucesso (inclusive com lacunas
registradas) e 2 no erro. Não registra texto do documento em mensagens de diagnóstico.

```python
from lucid_docs import convert

html = convert("documento.pdf", "relatorio")
```

O relatório contém `index.html`, `evidence.json` e uma cópia byte a byte em
`original.pdf` ou `original.docx`. Nenhuma saída existente é sobrescrita. O arquivo
fonte é lido uma vez e seu SHA-256 identifica exatamente a cópia analisada.
O relatório contém o texto e o original: trate toda a pasta como documento sensível.

## Evidências v1.2

`schema_version`, `format`, `sha256`, `original`, `warnings` e `units` são as chaves
principais do JSON. Cada unidade tem `id`, `label`, `page`, `blocks` e `warnings`.
Cada bloco tem `id`, `text`, `locator`, `page`, `paragraph`, `heading_level`, `table`,
`rows`, `header_rows`, `list_kind` (`bullet` ou `ordered`) e `list_level`; campos não
aplicáveis são `null` (`header_rows` é `0`).
Números de páginas, parágrafos e tabelas começam em 1. A v1.1 acrescentou os campos de
tabela e a v1.2 os de lista; leitores anteriores continuam funcionando.

- PDF: uma unidade por página, mesmo quando não extraída. Um bloco contém o texto
  da página sem inventar uma separação em parágrafos. `pdf:page=2` e o link
  `original.pdf#page=2` recuperam a origem; o suporte ao fragmento depende do leitor.
- DOCX: uma unidade para o corpo e um bloco por parágrafo textual direto. O índice
  inclui parágrafos vazios, e `word/document.xml:body/p[3]` localiza o terceiro
  elemento `w:p` direto de `w:body`. DOCX é um ZIP: abra `word/document.xml` para
  conferir. O link abre o original; não promete saltar ao parágrafo no Word.
- Tabelas DOCX viram `<table>` com o texto das células em `rows`; `word/document.xml:body/tbl[1]`
  localiza a primeira tabela direta do corpo. Linhas marcadas no Word como "Repetir como
  linha de cabeçalho" viram cabeçalhos `<th>`. Tabela sem essa marcação, células mescladas
  e tabelas aninhadas geram aviso, em vez de o pacote adivinhar a estrutura.
- Listas com marcadores e numeradas viram `<ul>` e `<ol>`, com o nível; a numeração
  recomeça em cada lista.
- Alterações controladas aparecem aceitas (inserções mantidas, exclusões omitidas), campos
  mostram o último valor calculado e controles de conteúdo mantêm o texto preenchido; cada
  caso gera aviso. Texto de exemplo de controle não preenchido é omitido, com aviso.
- Cada bloco termina com um link curto para a origem (`¶ 3`, `pág. 2`), cujo nome acessível
  diz para onde aponta; o localizador completo fica no `title` e no JSON.
- O estilo Título e os estilos Heading são registrados em `heading_level`; HTML apresenta títulos
  extraídos como `h3` sob a seção `h2`, e inclui os títulos no índice.
- Ausência de texto não prova ausência de camada textual: pode ser uma página
  vazia, imagem ou codificação não suportada. O aviso preserva essa incerteza.

## Limites

Não executa OCR nesta versão. PDFs criptografados são recusados. Erro por página
gera aviso e permite continuar; documento corrompido que impede enumerar as páginas
gera erro sem relatório. Não deduz títulos a partir da aparência de PDFs.

Não reconstrói células mescladas, tabelas aninhadas, tabelas de PDF, fórmulas, imagens, ordem visual em múltiplas colunas,
listas ou diagramação. DOCX inclui o texto visível de hiperlinks, mas não preserva
seus destinos. Cabeçalhos, rodapés, notas, comentários e revisões não são extraídos.
Controles de conteúdo e outros elementos diretos do corpo recebem aviso; objetos em parágrafos
também. Os limites gerais aparecem sempre no HTML. A cópia original é a referência
para todo conteúdo que a extração não representa.

Não remedia PDF/UA nem certifica WCAG. Idioma padrão `pt-BR`, configurável com
`--lang`. HTML com landmarks, índice, link para pular navegação, foco visível e
texto escapado; o conteúdo original nunca é executado como HTML.
Arquivos acima de `--max-mb` (padrão 50 MB; no DOCX, o ZIP descompactado é limitado a
4 vezes isso) ou PDFs com mais de `--max-pages` (padrão 1000) são recusados antes da
extração; na API, `max_megabytes` e `max_pages`. Ainda não há sandbox nem limite de tempo:
aumente os limites só para arquivos confiáveis.

## Desenvolvimento e casos de referência

```sh
cd packages/lucid-docs
python -m pip install -e ".[dev]"
ruff check .
ruff format --check .
mypy src
pytest -q
python -m build
twine check --strict dist/*
```

Os testes geram documentos sintéticos: PDF textual com caracteres HTML, página
vazia, PDF só com imagem, PDF criptografado, DOCX com títulos, parágrafo vazio,
acentos e tabela. Cobrem origem, SHA-256, preservação do original, lacunas,
escape, links internos, CLI, entradas inválidas e falhas de escrita/extração.
Nenhum documento pessoal é incluído.

## Gate de liberação

A CI testa e produz wheel/sdist. Versões alpha (`0.1.0aN`) são publicadas no PyPI como
pré-release pelo workflow `publish-lucid.yml`, com Trusted Publishing, quando uma tag
`lucid-v<versão>` é enviada; a tag precisa coincidir com a versão do `pyproject.toml`.
A versão estável 0.1.0 e o encerramento da issue continuam aguardando a revisão
descrita em [ACCESSIBILITY.md](ACCESSIBILITY.md). Ao mover o pacote para um repositório próprio,
levar o fluxo para lá com TestPyPI e aprovação no ambiente PyPI.

# Technology for Human Autonomy

**Dez projetos open source para ampliar autonomia, compreensão, acesso a serviços e oportunidades.**

Cinco pacotes Python pequenos (ChartVoice, Lucid, TextClaro, DadoShield e LoteAlert) e cinco plataformas de pesquisa
aplicada (Civitas, Asclepius, Atlas Human, Prometheus e Athena). O objetivo não é competir em
complexidade tecnológica, e sim demonstrar utilidade concreta com rigor de engenharia: execução
local por padrão, nenhum dado pessoal em logs ou repositórios, acessibilidade testada com
pessoas e nenhuma decisão clínica, jurídica ou administrativa automatizada.

> **Status (09/12/2026):** propostas e documentação, com implementação inicial do
> [Lucid](packages/lucid-docs) em versão alpha, publicada no PyPI como `lucid-docs`. Nenhum
> sistema foi validado com usuários. As datas abaixo são metas de planejamento, revisadas mensalmente.

## Os projetos

| # | Projeto | Natureza | O que resolve | Repositório / distribuição | Ciclo até a v0.1 | Status |
|---|---|---|---|---|---|---|
| 01 | **ChartVoice** · Accessible Data Visualization | pacote | Gráficos e tabelas navegáveis por teclado e leitor de tela, com resumo estatístico exato | `chartvoice` | 05/04/2027 → 18/04/2027 (2 sem.) | especificado |
| 02 | **Lucid** · Accessible Document Engine | pacote | Audita PDFs e DOCX e gera HTML com origem e avisos de lacunas | [lucid-docs](packages/lucid-docs) · [PyPI](https://pypi.org/project/lucid-docs/) | 19/04/2027 → 02/05/2027 (2 sem.) | alpha; revisão com leitor de tela pendente |
| 03 | **TextClaro** · Plain Language Intelligence | pacote | Mede a complexidade de textos públicos e confere se a revisão preservou fatos e prazos | `textclaro` | 03/05/2027 → 09/05/2027 (1 sem.) | especificado |
| 04 | **DadoShield** · Privacy & Personal Data Protection | pacote | Detecta e reduz a exposição acidental de dados pessoais em arquivos e textos, localmente | `dadoshield` | 10/05/2027 → 16/05/2027 (1 sem.) | especificado |
| 05 | **LoteAlert** · Consumer Safety Intelligence | pacote | Cruza produto e lote com recalls e alertas oficiais, indicando a data de atualização | `lotealert` | 17/05/2027 → 30/05/2027 (2 sem.) | especificado |
| 06 | **Civitas** · Open Civic Rights Intelligence Engine | plataforma | Ajuda cidadãos a localizar direitos e serviços públicos com regras versionadas e revisadas | `project-civitas` | 31/05/2027 → 08/08/2027 (10 sem.) | especificado |
| 07 | **Asclepius** · Open Medication Access Intelligence | plataforma | Informação oficial sobre acesso a medicamentos: apresentações, programas e preços | `project-asclepius` | 09/08/2027 → 31/10/2027 (12 sem.) | especificado |
| 08 | **Atlas Human** · Skills & Career Transition Engine | plataforma | Caminhos de aprendizagem entre ocupações a partir de competências, com explicações | `project-atlas-human` | 01/11/2027 → 09/01/2028 (10 sem.) | especificado |
| 09 | **Prometheus** · Offline Knowledge Infrastructure | plataforma | Conhecimento e exercícios num servidor local que funciona sem internet | `project-prometheus` | 10/01/2028 → 30/04/2028 (16 sem.) | especificado |
| 10 | **Athena** · Open Professional Assistive Intelligence | plataforma | Assistente local para profissionais com deficiência analisarem dados com autonomia | `project-athena` | 01/05/2028 → 23/07/2028 (12 sem.) | especificado |

Os pacotes começam logo depois do [Open Data Engineering Toolkit](https://github.com/YUCAVALCANTE/open-data-engineering-toolkit)
(que termina em 04/04/2027) e levam **1 ou 2 semanas** cada: 1 para TextClaro e DadoShield, 2 para os que
dependem de teste com leitor de tela, extração de documentos ou acesso a fontes oficiais. As
plataformas mantêm as durações do documento fundador (10 a 16 semanas), em sequência, até
23/07/2028. Detalhes, entregas e critérios em [ROADMAP.md](ROADMAP.md).

## Princípios

- **Autonomia local.** O pacote roda na máquina de quem usa; servidor só quando a tarefa exigir,
  e nunca para guardar documentos pessoais.
- **Privacidade por padrão.** Nenhuma telemetria sem consentimento; identificadores e documentos
  nunca em logs, exemplos ou Git.
- **Acessibilidade medida.** HTML semântico, teclado, contraste e teste manual com leitor de tela;
  WCAG 2.2 é referência, não certificado automático.
- **Orientação, não decisão.** Saúde, direitos e trabalho exigem fontes oficiais, data de
  referência, estados de incerteza e revisão de especialistas antes de qualquer piloto.
- **Impacto observado.** Tarefas concluídas sem ajuda, compreensão e erros críticos, medidos com
  participantes; downloads não são impacto.

Governança, indicadores e riscos em [GOVERNANCA.md](GOVERNANCA.md).

## Relação com as outras linhas

Esta é a terceira linha do portfólio, ao lado dos projetos de pesquisa
([Daedalus](https://github.com/YUCAVALCANTE/project-daedalus), [Veritas](https://github.com/YUCAVALCANTE/project-veritas),
[Horizon](https://github.com/YUCAVALCANTE/project-horizon), [Argus](https://github.com/YUCAVALCANTE/project-argus), [Gaia](https://github.com/YUCAVALCANTE/project-gaia)) e do
[Open Data Engineering Toolkit](https://github.com/YUCAVALCANTE/open-data-engineering-toolkit). Integrações são opcionais:
DadoShield pode usar o [`ode-alfa`](https://github.com/YUCAVALCANTE/ode-alfa) para CPF e CNPJ; ChartVoice e Lucid podem servir à Athena;
TextClaro pode apoiar a Civitas. Cada projeto funciona e é testado sozinho. Os pacotes partem do
[`ode-template`](https://github.com/YUCAVALCANTE/ode-template) e seguem o mesmo fluxo de publicação do Alfa.

## Documentos

- [ROADMAP.md](ROADMAP.md): calendário, escopo da v0.1, entregas e critérios de liberação.
- [GOVERNANCA.md](GOVERNANCA.md): impacto, riscos transversais e integrações.
- [research/proposta](research/proposta): documento fundador (v0.1, 05/12/2026).
- [research/infraestrutura](research/infraestrutura): guia de infraestrutura dos 25 projetos.

Licença: Apache-2.0 nos pacotes (dados e modelos mantêm as suas). Autor:
[Yury Cavalcante](https://yucavalcante.com).

---

*English:* ten open-source projects that expand autonomy, understanding and access to services:
five small Python packages (accessible charts, accessible documents, plain language, personal
data exposure, consumer safety) and five applied-research platforms (civic rights, medication
access, career transitions, offline knowledge, assistive data analysis). Local-first,
privacy-preserving, tested with people, and never a substitute for clinical, legal or
administrative decisions. Status: proposals, with an initial Lucid alpha implementation;
screen-reader review and user validation remain pending.

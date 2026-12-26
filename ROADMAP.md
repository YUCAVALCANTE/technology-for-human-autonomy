# Roadmap

Calendário revisado em 06/12/2026. Os cinco pacotes levam **1 ou 2 semanas** cada e começam logo
depois do Open Data Engineering Toolkit; as cinco plataformas mantêm as durações do documento
fundador (10 a 16 semanas), em sequência. O marco de cada projeto está em
[Milestones](../../milestones), com uma issue por projeto; o andamento aparece também no board
[Roadmap 2026–2031](https://github.com/users/YUCAVALCANTE/projects/2).

## Capacidade

A partir de junho de 2027 as plataformas desta linha correm em paralelo aos projetos de pesquisa
(Veritas, Horizon, Argus e Gaia, seis meses cada). Isso pede mais do que as 8 a 12 horas semanais
supostas no documento fundador, ou colaboradores. Se a fila de manutenção crescer, o número de
projetos ativos diminui; projetos de saúde, direitos e trabalho não avançam para piloto sem
revisão externa. Os gates prevalecem sobre o calendário.

## Ciclo de um pacote

Semana 1: contrato, fontes, núcleo e testes. Semana 2 (quando houver): interface, testes manuais
de acessibilidade, dados reais, documentação e wheel. O build, a CI e a publicação vêm prontos do
[`ode-template`](https://github.com/YUCAVALCANTE/ode-template). O PyPI de produção só recebe
versão aprovada no gate.

## Projetos

### 01 · ChartVoice — Accessible Data Visualization

**Natureza:** pacote · **Ciclo:** 05/04/2027 a 18/04/2027 (2 semanas) · **Repositório:** `chartvoice`

**Pergunta:** Como permitir que uma pessoa explore dados e gráficos sem depender exclusivamente da visão?

**Escopo da v0.1:** DataFrame de uma dimensão categórica ou temporal e uma medida numérica; resumo de totais, média, extremos, variações e dados ausentes; tabela HTML semântica navegável; exportação de relatório local.

| Período | Entrega |
|---|---|
| Semana 1 | Contrato de dados, cálculo, casos-limite, primeira saída HTML. |
| Semana 2 | Navegação, testes automatizados e manuais, documentação e wheel. |

**Critério de liberação:** Todos os casos de referência passam; a tabela pode ser lida e navegada por teclado; problemas detectados por usuários são registrados antes de alegar acessibilidade.

**Depois da v0.1:** Gráficos múltiplos, filtros acessíveis, integração com Plotly e JupyterLab, sonificação opcional, suporte a diferentes agregações e comparação entre séries.

### 02 · Lucid — Accessible Document Engine

**Natureza:** pacote · **Ciclo:** 19/04/2027 a 02/05/2027 (2 semanas) · **Distribuição:** `lucid-docs`

**Pergunta:** Como transformar documentos inacessíveis em alternativas consultáveis sem perder informação?

**Escopo da v0.1:** Auditar PDFs com texto e DOCX simples; extrair páginas e parágrafos, detectar ausência de camada textual e oferecer HTML com índice, títulos e links à página de origem. OCR apenas opcional, sem prometer reconstrução de tabelas complexas.

| Período | Entrega |
|---|---|
| Semana 1 | Inspeção e extração de PDFs textuais e DOCX; esquema de evidências. |
| Semana 2 | Exportação HTML, casos de referência, documentação de limites e instalação. |

**Critério de liberação:** Origem de cada bloco recuperável; aviso de página não extraída; original preservado; revisão de HTML em leitor de tela.

**Implementação (09/12/2026):** alpha independente em [packages/lucid-docs](packages/lucid-docs),
com CLI/API, extração PDF/DOCX, HTML, evidências JSON, testes e build. A revisão manual
com leitor de tela está [pendente](packages/lucid-docs/ACCESSIBILITY.md). Alpha no PyPI como
`lucid-docs` (pré-release); a versão estável aguarda essa revisão.

**Depois da v0.1:** OCR local, extração de tabelas e fórmulas, revisão de alt text, remediação PDF/UA e integração com leitores de tela.

### 03 · TextClaro — Plain Language Intelligence

**Natureza:** pacote · **Ciclo:** 03/05/2027 a 09/05/2027 (1 semana) · **Repositório:** `textclaro`

**Pergunta:** Como reduzir a complexidade de um texto sem alterar obrigações, valores e significado?

**Escopo da v0.1:** Métricas básicas de tamanho de frases e palavras, detecção de jargões por glossário, extração de datas, valores, negações e termos obrigatórios; relatório de revisão e comparação de duas versões.

| Período | Entrega |
|---|---|
| Semana 1 | Segmentação, métricas, glossário e extração de fatos. |
| Semana 2 | Comparador, testes com documentos reais, CLI e documentação. |

**Critério de liberação:** Resultados reproduzíveis e trechos localizáveis; discrepâncias de datas e valores sinalizadas; nenhuma alegação de equivalência jurídica automática.

**Depois da v0.1:** Sugestões via modelo local, análise sintática, leitura orientada a público, glossários setoriais, avaliação humana de compreensão.

### 04 · DadoShield — Privacy & Personal Data Protection

**Natureza:** pacote · **Ciclo:** 10/05/2027 a 16/05/2027 (1 semana) · **Repositório:** `dadoshield`

**Pergunta:** Como detectar e reduzir exposição acidental de dados pessoais antes de compartilhar arquivos?

**Escopo da v0.1:** Varredura local de CSV e texto para CPF, CNPJ, e-mail e telefone; classificação de candidatos, mascaramento configurável, relatório sem reproduzir valores sensíveis e exportação para novo arquivo.

| Período | Entrega |
|---|---|
| Semana 1 | Detectores, políticas e corpus de testes controlados. |
| Semana 2 | Exportação, relatórios seguros, revisão de privacidade e wheel. |

**Critério de liberação:** Sem valores brutos no relatório por padrão; fonte não alterada; limitações de detecção explícitas; testes de escape e falso positivo publicados.

**Depois da v0.1:** XLSX, Parquet, reconhecimento de entidades, pseudonimização com chave gerenciada, análise de quase-identificadores, inspeção de metadados e integração CI.

### 05 · LoteAlert — Consumer Safety Intelligence

**Natureza:** pacote · **Ciclo:** 17/05/2027 a 30/05/2027 (2 semanas) · **Repositório:** `lotealert`

**Pergunta:** Como cruzar identificação e lote de um produto com alertas sanitários oficiais?

**Escopo da v0.1:** Importar uma coleção real de alertas obtida de fonte oficial e com permissão de uso; busca por nome, fabricante e lote, mostrar correspondência exata ou potencial, data e link oficial; exportar índice local.

| Período | Entrega |
|---|---|
| Semana 1 | Verificar forma de acesso e construir snapshot com esquema e referências. |
| Semana 2 | Busca, estados de resultado, CLI, testes reais e documentação; se a fonte impedir ingestão, entregar importador manual documentado. |

**Critério de liberação:** Cada resultado remete a fonte oficial; lote desconhecido não aparece como correspondência exata; data e cobertura visíveis.

**Depois da v0.1:** Atualizações programadas, adaptadores a outras fontes, OCR de embalagens, busca por código de barras quando existir vínculo comprovado.

### 06 · Civitas — Open Civic Rights Intelligence Engine

**Natureza:** plataforma · **Ciclo:** 31/05/2027 a 08/08/2027 (10 semanas) · **Repositório:** `project-civitas`

**Pergunta:** Como ajudar cidadãos a localizar direitos e serviços e entender requisitos vigentes, sem decisões administrativas automatizadas?

**Escopo da v0.1:** Cinco serviços de uma área e jurisdição delimitadas; perguntas mínimas, estados atende/não atende/indeterminado como triagem de requisitos publicados, lista de documentos, links e data da regra. Revisão especializada antes de orientação pública.

| Período | Entrega |
|---|---|
| Semana 1 | Selecionar serviços e montar catálogo de normas com critérios e especialistas. |
| Semana 2 | Modelar primeira regra e sua suíte de testes; demonstrar fluxo local. |
| S3–S4 (14/06/2027 a 27/06/2027) | Regras e vigência |
| S5–S6 (28/06/2027 a 11/07/2027) | Interface |
| S7–S8 (12/07/2027 a 25/07/2027) | Cinco serviços |
| S9–S10 (26/07/2027 a 08/08/2027) | Revisão |

**Condição para piloto:** Especialistas revisam regras e jurisdição.

**Critério de liberação:** Cinco serviços revisados, fontes e vigência acessíveis, situações desconhecidas explicitadas; publicação pública apenas após revisão.

**Depois da v0.1:** Mais municípios e áreas, grafo normativo, integração com TextClaro/Lucid, revisão colaborativa e alertas de mudança normativa.

### 07 · Asclepius — Open Medication Access Intelligence

**Natureza:** plataforma · **Ciclo:** 09/08/2027 a 31/10/2027 (12 semanas) · **Repositório:** `project-asclepius`

**Pergunta:** Como facilitar o acesso à informação oficial sobre medicamentos já prescritos e caminhos administrativos de obtenção?

**Escopo da v0.1:** Catálogo de apresentações de um recorte delimitado, busca por princípio ativo/nome, informação de programas oficiais, documentos e links; lista de farmácias participantes quando disponível; sem alegação de disponibilidade em estoque.

| Período | Entrega |
|---|---|
| Semana 1 | Selecionar recorte e catalogar tabelas oficiais; definir identidade de apresentação. |
| Semana 2 | Importador inicial, busca exata e testes de correspondência. |
| S3–S4 (23/08/2027 a 05/09/2027) | Identidade |
| S5–S6 (06/09/2027 a 19/09/2027) | Programas |
| S7–S8 (20/09/2027 a 03/10/2027) | Preços e fontes |
| S9–S10 (04/10/2027 a 17/10/2027) | Interface |
| S11–S12 (18/10/2027 a 31/10/2027) | Revisão |

**Condição para piloto:** Farmacêutico valida apresentações e limites.

**Critério de liberação:** Revisão farmacêutica e administrativa de resultados antes de piloto; nenhuma confusão entre apresentações, estoque e cobertura; links oficiais visíveis.

**Depois da v0.1:** Listas municipais, interoperabilidade de códigos, histórico, atualização monitorada, interface acessível e integração com Civitas.

### 08 · Atlas Human — Skills & Career Transition Engine

**Natureza:** plataforma · **Ciclo:** 01/11/2027 a 09/01/2028 (10 semanas) · **Repositório:** `project-atlas-human`

**Pergunta:** Como encontrar trajetórias de aprendizagem e transição profissional com base em competências transferíveis?

**Escopo da v0.1:** Recorte de ocupações de dados/tecnologia, catálogo de competências, correspondência a perfil informado voluntariamente, comparação de lacunas e caminhos candidatos; não estimar chance individual de contratação.

| Período | Entrega |
|---|---|
| Semana 1 | Recorte de ocupações e catálogo de competências. |
| Semana 2 | Matching por termos e primeiro grafo com explicações. |
| S3–S4 (15/11/2027 a 28/11/2027) | Taxonomia |
| S5–S6 (29/11/2027 a 12/12/2027) | Caminhos |
| S7–S8 (13/12/2027 a 26/12/2027) | Interface |
| S9–S10 (27/12/2027 a 09/01/2028) | Validação |

**Condição para piloto:** Revisão de caminhos e vieses.

**Critério de liberação:** Caminhos justificáveis por fonte; competências podem ser corrigidas; revisão de vieses e utilidade antes de piloto.

**Depois da v0.1:** Mais setores, alinhamento internacional ESCO, agregados RAIS/CAGED, recursos educacionais abertos, avaliação de vieses e grafos temporais.

### 09 · Prometheus — Offline Knowledge Infrastructure

**Natureza:** plataforma · **Ciclo:** 10/01/2028 a 30/04/2028 (16 semanas) · **Repositório:** `project-prometheus`

**Pergunta:** Como disponibilizar conhecimento e apoio educacional localmente onde a conectividade é limitada?

**Escopo da v0.1:** Servidor local em notebook, catálogo pequeno de materiais abertos, pesquisa textual offline, exercícios com gabarito licenciado e atualização manual por pacote verificável. LLM não é requisito para funcionar.

| Período | Entrega |
|---|---|
| Semana 1 | Definir hardware alvo e conteúdo licenciado, manifesto e catálogo. |
| Semana 2 | Busca offline e interface local mínima. |
| S3–S6 (24/01/2028 a 20/02/2028) | Conteúdo e busca |
| S7–S10 (21/02/2028 a 19/03/2028) | Exercícios |
| S11–S12 (20/03/2028 a 02/04/2028) | Instalação |
| S13–S16 (03/04/2028 a 30/04/2028) | Testes offline e piloto |

**Condição para piloto:** Consentimento, proteção de estudantes e licenças.

**Critério de liberação:** Funciona sem internet depois de provisionado; restauração comprovada; fontes e licenças verificáveis; piloto escolar exige autorização e salvaguardas.

**Depois da v0.1:** RAG offline, modelos quantizados, roteamento por recursos, progressão de exercícios, sincronização incremental e piloto em ambiente educacional.

### 10 · Athena — Open Professional Assistive Intelligence

**Natureza:** plataforma · **Ciclo:** 01/05/2028 a 23/07/2028 (12 semanas) · **Repositório:** `project-athena`

**Pergunta:** Como aumentar a autonomia de profissionais com deficiência visual no trabalho com dados, código e documentos?

**Escopo da v0.1:** Extensão ou painel de JupyterLab para DataFrames, estatísticas, gráficos simples e erros; somente leitura por padrão, atalhos acessíveis e saída textual. ChartVoice/Lucid opcionais, sem dependência obrigatória de seus lançamentos.

| Período | Entrega |
|---|---|
| Semana 1 | Mapear tarefas e barreiras com usuários; esquema de resultados e API local. |
| Semana 2 | Primeiro painel com tabela e resumo de DataFrame; prova de navegação. |
| S3–S4 (15/05/2028 a 28/05/2028) | Adaptador |
| S5–S6 (29/05/2028 a 11/06/2028) | Comandos |
| S7–S8 (12/06/2028 a 25/06/2028) | Testes de leitor |
| S9–S10 (26/06/2028 a 09/07/2028) | Revisão de usuários |
| S11–S12 (10/07/2028 a 23/07/2028) | Pacote |

**Condição para piloto:** Testes participativos e ausência de ações não autorizadas.

**Critério de liberação:** Tarefas delimitadas concluídas com teclado/leitor de tela e cálculos corretos; revisão com usuários antes de ampliar integrações.

**Depois da v0.1:** Adaptadores Excel, VS Code, SQL e documentos; integração Power BI somente via interfaces autorizadas; voz, RAG/MCP e execução local de modelo com confirmação de ações.

## Fora do calendário

Datas não incluem feriados, férias nem a manutenção das releases já publicadas. Custos de
especialistas, equipamentos, testes com participantes e hospedagem não foram cotados.

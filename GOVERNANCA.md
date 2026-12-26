# Impacto, segurança e governança

Impacto social precisa ser observado, não inferido de downloads. Antes de cada piloto, documentar público, tarefa, barreira inicial, métrica e limite. Comparar com ferramenta existente ou procedimento habitual; registrar resultados negativos. Incluir participantes diversos de forma voluntária e acessível, com consentimento e remuneração quando viável.

| Dimensão | Indicador | Evidência |
|---|---|---|
| Autonomia | Tarefas concluídas sem ajuda | Teste participativo |
| Compreensão | Respostas corretas a perguntas | Comparação antes/depois |
| Eficiência | Tempo para concluir tarefa | Medições repetidas |
| Confiabilidade | Erros críticos e falsos negativos | Conjunto de referência |
| Adoção | Instalações e contribuições | PyPI/GitHub, sem confundir com impacto |
| Equidade | Diferenças de desempenho entre necessidades | Amostras consentidas e agregadas |

## Riscos transversais

Privacidade: minimizar dados e evitar informações pessoais em logs, exemplos e Git. Segurança: revisão de dependências, proteção de credenciais e atualização de versões. Acessibilidade: HTML semântico, teclado, contraste, alternativas textuais e teste manual; WCAG 2.2 é referência, não certificado automático. Saúde e direitos: nunca substituir decisões clínicas, administrativas ou jurídicas. Dados: respeitar licenças, políticas de acesso e proveniência. IA: separar resultados determinísticos de inferências e permitir abstenção. Sustentabilidade: manter poucas releases ativas e documentar fim de suporte.

## Integrações opcionais

ChartVoice e Lucid podem integrar Athena; TextClaro pode apoiar Civitas; DadoShield pode usar Alfa e proteger documentos; LoteAlert e Asclepius compartilham padrões de proveniência, sem misturar decisões de saúde. Cada pacote deve operar e ser testado independentemente. APIs documentadas permitem substituição e evitam dependência obrigatória entre projetos.

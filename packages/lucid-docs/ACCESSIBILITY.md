# Revisão manual de acessibilidade

Status: **pendente**, não executada nesta implementação. Testes estruturais não
substituem a revisão com leitor de tela exigida pela issue #2.

Registrar data, sistema, navegador, leitor de tela e versões; identificar o arquivo
por SHA-256. Usar apenas exemplos sintéticos ou autorizados.

1. Converter PDF textual de duas páginas (uma sem texto), PDF de imagem e DOCX
   com títulos, parágrafos vazios e tabela.
2. Abrir o HTML e navegar só por teclado. Confirmar foco visível, link de pular
   para conteúdo e ausência de armadilhas.
3. Com NVDA/Firefox, NVDA/Chrome ou VoiceOver/Safari, percorrer landmarks, títulos,
   índice e links. Confirmar idioma, ordem e nomes compreensíveis.
4. Ler o conteúdo e os avisos. Confirmar que a página sem texto é anunciada e
   que a tabela omitida não aparenta ter sido extraída.
5. Acionar cada link de origem, conferir página PDF e parágrafo DOCX. Registrar
   quando o visualizador ignora o fragmento de página.
6. Conferir zoom a 200% e largura de 320px, leitura sem cortes e foco perceptível.
7. Registrar dificuldades, correções e repetição do teste antes da release.

## Registro

| Data | Ambiente e versões | SHA-256 do caso | Resultado / problemas | Revisor |
|---|---|---|---|---|
| — | — | — | Pendente | — |

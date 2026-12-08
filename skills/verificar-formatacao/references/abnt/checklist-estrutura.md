> **ABNT profile only.** Use this file only when the selected profile is ABNT (`../../../../shared/perfis/abnt.md`). Content is kept in Portuguese on purpose.

# Checklist de estrutura e página (NBR 14724, 6024, 6027, 6028)

Confira na ordem. Marque cada item como conforme (✅), não conforme (❌) ou não se aplica (—).

## 1. Ordem e presença dos elementos

### Pré-textuais (nesta ordem)
- [ ] Capa (obrigatória): nome da instituição, autor, título, subtítulo se houver, local e ano.
- [ ] Folha de rosto (obrigatória): dados da capa, natureza do trabalho, objetivo, nome do orientador, local e ano. Confira se traz a natureza do trabalho e o nome da instituição.
- [ ] Verso da folha de rosto com a ficha catalográfica, elaborada pela biblioteca (obrigatória para TCC em muitas instituições; confirme no manual).
- [ ] Folha de aprovação (obrigatória): com a banca e as datas, conforme o manual.
- [ ] Dedicatória, agradecimentos e epígrafe (opcionais). Se existirem, na ordem indicada.
- [ ] Resumo em língua vernácula (obrigatório): ver item 2.
- [ ] Abstract (obrigatório, em inglês, ou outra língua exigida pelo manual): ver item 2.
- [ ] Listas de ilustrações, tabelas, abreviaturas e siglas, símbolos, quando houver: na ordem em que aparecem no texto.
- [ ] Sumário (obrigatório): ver item 4.

### Textuais
- [ ] Introdução, desenvolvimento e conclusão, com numeração progressiva (item 5).

### Pós-textuais (nesta ordem)
- [ ] Referências (obrigatórias).
- [ ] Glossário, apêndices e anexos, quando houver, nesta ordem. Apêndices vêm antes dos anexos.
- [ ] Índice, quando houver.

## 2. Resumo e abstract
- [ ] Resumo em parágrafo único.
- [ ] Extensão entre 150 e 500 palavras (NBR 6028:2021; confirme a edição vigente na pesquisa). Conte as palavras do resumo e informe a contagem.
- [ ] Palavras-chave logo abaixo do resumo, separadas por ponto e vírgula e finalizadas por ponto (NBR 6028:2021). Exemplo: "Educação ambiental; ensino de biologia; formação docente." Palavras-chave separadas só por ponto são não conformidade.
- [ ] Recuo de parágrafo no resumo: a NBR 6028 não exige. Não aponte como erro. Se o recuo do resumo for diferente do restante do texto, sugira padronizar.
- [ ] Abstract com a mesma estrutura e as keywords em inglês.
- [ ] Título "RESUMO" e "ABSTRACT" centralizados, no mesmo estilo dos demais títulos sem indicativo numérico.

## 3. Papel, margens, fonte e espaçamento
- [ ] Papel A4 (21 x 29,7 cm). Confira em `papel_cm`.
- [ ] Margem superior 3 cm e esquerda 3 cm; inferior 2 cm e direita 2 cm. Confira em `margens_cm`.
- [ ] Fonte do texto corrido com tamanho 12, na mesma família em todo o documento. Times New Roman ou Arial são as recomendações usuais. Confira `tamanho_pt` e `fonte`.
- [ ] Citações longas, notas de rodapé, legendas, fontes de ilustrações e tabelas, natureza do trabalho na folha de rosto e ficha catalográfica em tamanho menor (usualmente 10). Confira por `estilo` e `tamanho_pt`.
- [ ] Espaçamento entre linhas de 1,5 no texto corrido.
- [ ] Espaçamento simples em: citações longas, notas de rodapé, legendas, referências, ficha catalográfica, natureza do trabalho, títulos com mais de uma linha e tabelas.
- [ ] Recuo de 1,25 cm na primeira linha do texto corrido: é prática usual e costuma estar no manual, mas a NBR 14724 não fixa esse valor. Não aponte como erro de norma. Se o recuo for ausente ou diferente entre parágrafos, sugira padronizar conforme o manual. Confira `recuo_1a_linha_cm`.
- [ ] Alinhamento justificado ou à esquerda, sem mistura dos dois no texto corrido.

## 4. Paginação e sumário
- [ ] As folhas são contadas a partir da folha de rosto, mas não exibem número nos elementos pré-textuais.
- [ ] A numeração é exibida a partir da primeira folha da introdução, em algarismos arábicos, no canto superior direito. Confira `cabecalho_numero_pagina` ou `rodape_numero_pagina` e a `numeracao_inicia_em`.
- [ ] Os elementos pré-textuais não exibem número de página. Se houver numeração neles, aponte como não conformidade.
- [ ] Sumário gerado pelo Word: o JSON deve mostrar `sumario.campo_toc` true, com instrução `TOC \o`. Sem esse campo, o sumário é manual (não conforme). Ausência de estilos de título é indício, não prova: confirme o campo.
- [ ] Títulos do sumário conferem com os títulos do corpo, item a item (`sumario.titulos_sem_entrada` e `entradas_sem_titulo`).
- [ ] Páginas do sumário conferem com as páginas do PDF (`paginas.json`). Os números do sumário são cache: a divergência é não conformidade só depois da conferência no PDF. Se houver número impresso diferente do físico, informe as duas formas.
- [ ] Os títulos das seções no sumário seguem a mesma numeração e grafia do corpo do texto.

## 5. Numeração progressiva e títulos (NBR 6024)
- [ ] Seções numeradas em algarismos arábicos, com numeração progressiva: 1, 1.1, 1.1.1.
- [ ] Sem ponto após o indicativo numérico da seção (ex.: "1 INTRODUÇÃO", não "1. INTRODUÇÃO").
- [ ] Títulos primários (seções de nível 1) em caixa alta, com o mesmo estilo em todo o documento. Confira `estilos_usados` e `negrito`.
- [ ] Títulos primários começam em folha nova. Esta é a exigência usual; confirme no manual, que pode diferir.
- [ ] Títulos de nível 2 e 3 com tratamento consistente entre si (ex.: negrito, minúsculas, com ou sem caixa alta), sem mistura de estilos.
- [ ] Títulos sem indicativo numérico (resumo, sumário, referências, listas) não recebem número.

## 6. Consistência geral
- [ ] Mesmo estilo para títulos, corpo de texto, citações e legendas em todo o documento. Agrupe os parágrafos por `estilo` e confira os valores. Exceções isoladas são não conformidades.
- [ ] Nenhuma formatação manual sobrescrevendo o estilo (fonte ou tamanho diferente sem motivo aparente).
- [ ] Quebras de página feitas por quebra de página ou de seção, não por linhas vazias.

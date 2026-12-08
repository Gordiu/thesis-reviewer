> **ABNT profile only.** Use this file only when the selected profile is ABNT (`../../../../shared/perfis/abnt.md`). Content is kept in Portuguese on purpose.

# Checklist de referências

Duas fases. A fase local cobre todas as referências e não usa a web. A fase web cobre uma amostra, e o relatório declara a cobertura.

## A. Fase local (todas as referências)

Rode `verificar_citacoes.py` (ver SKILL.md, passo 3). A saída traz formato, ordem, duplicatas, anos e casamento com o corpo. Confirme cada alerta lendo a entrada: o script é triagem, não veredicto.

1. **Campos presentes:** autoria, título, local, editora e ano. Para documento online: "Disponível em:" e "Acesso em:" (data no formato dia mês abreviado ano). Para DOI, use o DOI no lugar da URL, conforme a versão vigente da NBR 6023.
2. **Ano:** deve ser o de publicação da edição citada. Se o documento não tem data de publicação, registre a data de acesso e não invente o ano.
3. **Ordem alfabética:** pelo sobrenome do primeiro autor (ou pela entidade, sem artigo inicial). Obras do mesmo autor: do ano mais antigo para o mais recente. Use os números de entrada do script para apontar a posição correta.
4. **Duplicatas:** a mesma obra aparece duas vezes, com ou sem pequenas diferenças de grafia. Verifique DOI e título.
5. **Casamento com o corpo:** toda referência deve ser citada ao menos uma vez, e toda citação deve ter referência. O script casa por sobrenome sem acento, sem caixa e sem sufixo (Júnior, Filho, Neto), e trata "et al." e anos com letra (2020a). Ele não resolve sigla de entidade. Sigla citada no texto sem correspondência na lista vira pendência: confira se a sigla aparece na referência ou no texto.
6. **Negrito, itálico, espaçamento e alinhamento:** o texto extraído por `pdftotext` não mostra essas marcas. Não marque erro com base nisso. Marque "conferir visualmente" e, se for relevante, renderize a página: `pdftoppm -f N -l N -r 110 -png ARQUIVO.pdf /tmp/tcc/<nome>/pag`. Depois abra a imagem.

## B. Formato por tipo de documento (NBR 6023 vigente)

Use a versão vigente registrada em `normas-vigentes.md` como critério. Estes modelos são o ponto de partida.

- **Livro:** SOBRENOME, Nome. Título: subtítulo. Edição (a partir da 2ª). Local: Editora, ano.
- **Capítulo de livro:** SOBRENOME, Nome. Título do capítulo. In: SOBRENOME, Nome (org.). Título do livro. Local: Editora, ano. p. x-y.
- **Artigo de periódico:** SOBRENOME, Nome. Título do artigo. Nome do periódico, local, v. x, n. y, p. x-y, ano. DOI ou URL.
- **Trabalho acadêmico (TCC, dissertação, tese):** SOBRENOME, Nome. Título: subtítulo. Ano. Tipo (grau) – Instituição, local, ano.
- **Relatório técnico ou texto para discussão (Ipea, Banco Central, órgãos públicos):** ENTIDADE. Título. Local: editora ou instituição, ano. (Série, número, v.) Inclua o número da série quando a publicação tiver: "Texto para Discussão, n. 2268". Sem o número, a referência fica incompleta.
- **Base de dados e série estatística (IBGE, SIDRA, Banco Central/SGS, DATASUS, INEP etc.):** ENTIDADE. Nome da base ou série, código ou tabela quando houver. Versão ou data de atualização. Disponível em: URL. Acesso em: data.
- **Documento online ou site institucional:** AUTOR ou ENTIDADE. Título. Disponível em: URL. Acesso em: data. Inclua a data de publicação quando houver.
- **Notícia de agência ou portal:** AUTOR (se houver) ou nome da agência. Título da notícia. Nome do veículo, data de publicação. Disponível em: URL. Acesso em: data.
- **Legislação:** JURISDIÇÃO. Título da norma (número, data e ementa). Local: diário oficial, ano. Disponível em: URL. Acesso em: data.
- **Jurisprudência:** TRIBUNAL. Tipo e número do julgado, relator (quando houver). Ementa ou identificação do acórdão. Data do julgamento. Disponível em: URL. Acesso em: data.
- **Norma técnica:** ENTIDADE. NBR número: título. Local: editora, ano.
- **Software ou documentação técnica:** ENTIDADE ou AUTOR. Nome do produto: versão. Local: editora, ano. Disponível em: URL. Acesso em: data.
- **Anais de evento:** AUTOR. Título do trabalho. In: NOME DO EVENTO, número, ano, local. Anais [...]. Local: Editora, ano. p. x-y.

## C. Qualidade e atualidade da fonte

Sinalize com o motivo. Vale para qualquer área.

- **Blog, fórum, rede social, Wikipedia, resumo gerado por IA e página de conteúdo comercial:** problema em trabalho acadêmico. Sugira fonte primária ou revisada por pares, ou a própria base de dados.
- **Fonte com mais de 10 anos em relação ao ano de entrega do trabalho:** alerta, salvo obra clássica ou fundacional da área. Justifique a exceção quando aceitá-la.
- **Fonte secundária usada no lugar da primária:** sinalize quando a primária estiver disponível.
- **Documentação técnica e sites institucionais:** aceitáveis quando citam versão e data de acesso. Sinalize quando faltarem.
- **Proporção de fontes:** verifique se predominam artigos revisados por pares, livros acadêmicos, bases oficiais e legislação, conforme o tipo do trabalho (ver SKILL.md, passo 1). Avise se a proporção estiver fraca para o tipo.
- **Referência com sinais de fabricação:** autor ou DOI que não aparece em nenhuma busca, título que não existe, dados que não batem com a fonte. Marque como alerta grave e peça confirmação ao autor.

## D. Fase web por amostra

**Tamanho da amostra:** cubra todas as suspeitas da fase local e complete até o maior valor entre 10 referências e 30% do total. Exemplo: com 31 referências e 3 suspeitas, o mínimo é 10. Se as suspeitas passarem desse número, verifique todas.

**Ordem de escolha do complemento:** primeiro referências com DOI; depois artigos de periódico; depois bases de dados e legislação; depois livros e demais.

**Procedimento por referência (até 2 WebSearch e 1 WebFetch):**
1. Se houver DOI, use WebFetch em `https://doi.org/<DOI>` e peça título, autores, ano e periódico. Não use a API da Crossref nem a busca bibliográfica da Crossref: o acesso pelo Bash é bloqueado e a busca devolve resultados sem relação.
2. Sem DOI, faça WebSearch com o título exato entre aspas. Se não houver correspondência, faça uma segunda busca com autor, ano e parte do título.
3. Para livro ou relatório, prefira o catálogo da editora ou da instituição, abrindo a página com WebFetch.
4. Para base de dados ou série, confirme que a URL e a série existem e que o nome da base confere.
5. Compare título, autores, ano e local com a referência. Registre a URL que comprova.

**Status por referência:**
- VERIFICADA: existe e os dados conferem. Registre a URL.
- DADO DIVERGENTE: existe, mas um campo não confere. Registre o campo e o valor correto, com a URL.
- NÃO VERIFICADO: sem correspondência em 2 buscas, ou fonte não acessível. Escreva o motivo. Não classifique como inexistente.

**Relato obrigatório:** "Verificadas na web: X de N referências (P%). Suspeitas incluídas: S. Critério: [o que foi amostrado]." Sem essa linha, o relatório não está completo.

## E. Fora deste checklist

Dado ou afirmação sem fonte, paráfrase sem citação e trecho copiado ficam com `verificar-integridade`. Esta skill trata do formato e do casamento de referências.

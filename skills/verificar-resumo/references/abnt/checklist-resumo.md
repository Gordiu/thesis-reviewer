> **ABNT profile only.** Use this file only when the selected profile is ABNT (`../../../../shared/perfis/abnt.md`). Content is kept in Portuguese on purpose.

# Checklist do resumo, abstract e palavras-chave

Aplique a cada item, com página ou seção. Os critérios de forma e contagem vêm da tabela de `normas-vigentes.md`. Se um ponto não estiver confirmado pela tabela, registre-o como sugestão ou como "VERSÃO NÃO CONFIRMADA". A regra vale para qualquer área do conhecimento.

## A. Conteúdo mínimo

- [ ] Traz o objetivo do trabalho.
- [ ] Traz o método ou a abordagem.
- [ ] Traz os resultados principais.
- [ ] Traz a conclusão ou contribuição.
- [ ] Cada item ausente é apontado com a seção do TCC onde ele existe, se existir.
- [ ] A exigência depende do tipo de resumo (item B). Num resumo indicativo, que só apresenta o que o trabalho aborda, a ausência de resultados e conclusão não é falha. Num resumo informativo, é.

## B. Forma

- [ ] **Tipo:** informativo ou indicativo. A NBR 6028 distingue os dois. Diga qual é o do trabalho e aponte falhas conforme o tipo.
- [ ] **Parágrafo único:** se a tabela de normas confirmar a regra, aplique. Se não confirmar, registre como recomendação.
- [ ] **Título:** "Resumo" e "Abstract" com a grafia que o manual exige. Sem manual enviado, registre "manual não enviado".
- [ ] **Aspecto visual (conferir visualmente):** título em negrito, espaçamento, recuo e tamanho da fonte. O texto extraído não mostra essas marcas. Renderize a página com `pdftoppm -f N -l N -r 110 -png ARQUIVO.pdf /tmp/tcc/<nome>/pag` e confira a imagem. Sem renderizar, marque "conferir visualmente", sem concluir erro.

## C. Voz e tempo verbal

- [ ] Voz segue a regra confirmada pela tabela. Se a fonte não tratar do tema, registre como sugestão, não como erro.
- [ ] Tempo verbal coerente dentro do resumo: ações já feitas no mesmo tempo, conclusões no mesmo tempo.
- [ ] Pronomes em primeira pessoa só são erro se a tabela ou o manual exigirem impessoalidade.

## D. Contagem de palavras

Extraia o texto sem `-layout`, para juntar as linhas, e recorte o resumo:

```
pdftotext ARQUIVO.pdf /tmp/tcc/<nome>/tcc-raw.txt
sed -n '/^ *resumo *$/I,/^ *palavras-chave/Ip' /tmp/tcc/<nome>/tcc-raw.txt | sed '1d;$d' | sed -e ':a' -e '/-$/{N;s/-\n//;ba}' | wc -w
```

- [ ] A contagem exclui o título e a linha de palavras-chave. Confirme que o recorte começou e terminou no lugar certo, abrindo o trecho.
- [ ] Registre o método: o que foi incluído e o que foi excluído. Diga que o número é aproximado (números e siglas podem contar como palavras).
- [ ] Compare com o limite ou a faixa confirmados pela tabela. Se a norma não fixar limite, registre "não fixado pela norma" e use o manual, se houver. Não invente limite.

## E. Palavras-chave

- [ ] **Quantidade:** se a tabela confirmar um número, compare. Se a norma não fixar número, registre "não fixado pela norma". Use o manual da instituição, se houver; sem manual, só sugira.
- [ ] **Separador e formato** (vírgula, ponto e vírgula, ponto final, inicial maiúscula): aplique o que a tabela confirmar. Se não confirmado, registre como "VERSÃO NÃO CONFIRMADA".
- [ ] **Coerência:** os termos correspondem ao conteúdo do trabalho.
- [ ] **Vocabulário controlado:** se o manual ou a biblioteca da instituição indicar tesauro ou lista de descritores, use-o como critério. Se não indicarem, diga isso.
- [ ] Sem repetição literal do título inteiro.

## F. Abstract e keywords

- [ ] Existe abstract, com a mesma estrutura e as mesmas informações do resumo, na mesma ordem.
- [ ] Existem keywords, com a mesma quantidade das palavras-chave em português.
- [ ] Inglês correto: termos técnicos como a área usa em inglês. Corrija falsos cognatos (por exemplo "actually" no lugar de "atualmente", "pretend" no lugar de "pretender", "eventually" no lugar de "eventualmente", "assist" no lugar de "assistir" quando o sentido é "ajudar").
- [ ] Tradução fiel: nenhuma afirmação existe em um idioma e não no outro. Liste cada divergência.

## G. Coerência com o TCC

- [ ] Cada objetivo, método e resultado do resumo aparece no corpo, com página ou seção.
- [ ] Números do resumo batem com os números da seção de resultados.
- [ ] Nenhuma promessa do resumo fica sem respaldo no corpo.

## H. Relato

Para cada item não conforme, informe: local (página ou seção), o problema, a evidência no TCC e a correção sugerida. Correção pontual de até uma frase pode ser sugerida. Reescrever o parágrafo só com pedido.

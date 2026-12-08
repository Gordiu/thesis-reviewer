> **ABNT profile only.** Use this file only when the selected profile is ABNT (`../../../../shared/perfis/abnt.md`). Content is kept in Portuguese on purpose.

# Checklist de citações

Aplique ao corpo do texto, com a página de cada citação. Use a versão vigente da NBR 10520 registrada em `normas-vigentes.md`. Se a versão vigente mudou em relação à do ano de entrega, marque o item como "mudou na versão AAAA".

## A. Correspondência nos dois sentidos

Use a saída de `verificar_citacoes.py` como ponto de partida e confirme cada item lendo o trecho.

1. **Citação sem referência (órfã):** para cada citação do corpo, confirme que existe entrada correspondente na lista. Antes de marcar erro, verifique se a citação usa sigla (por exemplo "(SIGLA, ano)") e se a sigla aparece na referência ou no texto. O script tenta o casamento por sigla ou nome só para as órfãs, e lista cada um em "CASADAS POR SIGLA OU NOME" com a origem (lista de referências, texto do TCC, iniciais ou lista embutida): confirme o vínculo. Órfãs que restam são de entidade sem referência (ex.: país citado como autor sem entrada).
2. **Referência não citada:** para cada entrada, confirme que ela aparece ao menos uma vez no corpo, inclusive com sigla ou nome completo. Liste as que não aparecem.
3. Confira também notas de rodapé, legendas de figuras e tabelas e citações em apêndices. O script lê o corpo e os apêndices. Em PDF e DOCX ele também lê as notas de rodapé (relatório "nota de rodapé N"); no .txt elas não são lidas. Marcas de nota no corpo não entram como citação autor-data.
4. **Citação numérica:** se o trabalho usar sistema numérico, confira a sequência e a correspondência com a lista numerada. O script reconhece [n], [n-m], (n) e sobrescritos (no PDF e no DOCX), casa com a lista numerada e aponta: número sem referência, referência nunca citada, e primeira aparição fora de ordem. Em PDF, marca de nota com o mesmo número da nota na mesma página aparece como "possível marcador de nota": confira se é citação ou nota. Se o script avisar que o trabalho mistura autor-data e numérico, confirme com a instituição qual sistema vale.

## B. Autor e ano

- O sobrenome e o ano da citação devem bater com a entrada da lista.
- Com mais de uma obra do mesmo autor no mesmo ano, deve haver distinção por letra (2020a, 2020b) tanto na citação quanto na lista.
- Com três ou mais autores, use a forma prevista na versão vigente da NBR 10520 (geralmente "et al.").
- Citação com "apud" deve ter a referência da obra consultada. Confira se o autor original aparece como citado.
- Ano "??" ou "s.d." (sem data) no texto: registre. Se a referência tem data, a citação deve ter o ano.

## C. Formato NBR 10520 vigente

- **Autor-data entre parênteses:** (SOBRENOME, ano) ou (SOBRENOME, ano, p. x). Múltiplas citações são separadas por ponto e vírgula, na ordem definida pela versão vigente.
- **Citação direta curta (até três linhas):** incorporada ao texto, entre aspas, com a página obrigatória.
- **Citação direta longa (mais de três linhas):** recuo de 4 cm da margem esquerda, fonte menor que a do texto, espaçamento simples, sem aspas, separada do texto por linha em branco. A página é obrigatória. O texto extraído não mostra recuo nem tamanho da fonte: marque "conferir visualmente" e renderize a página se for relevante.
- **Citação indireta (paráfrase):** sem aspas. Confirme na versão vigente se a página é obrigatória ou recomendada.
- **Maiúsculas no sobrenome:** confira a regra da versão vigente para citação entre parênteses e fora deles.
- **Página:** "p. 23" ou "p. 23-25". Citação direta sem página é erro.

## D. Relato

Para cada problema de citação, informe: página (física e, se diferente, impressa), trecho ou citação, o problema e a correção pronta para colar no texto.

## E. Fora do escopo desta skill

Paráfrase sem fonte, trecho copiado, afirmação técnica sem referência e dado sem fonte são problemas de integridade. Não os marque aqui. Se encontrar algum durante a leitura, encaminhe a `verificar-integridade` com a página.

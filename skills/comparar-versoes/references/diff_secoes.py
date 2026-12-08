#!/usr/bin/env python3
"""Compara duas versões de um TCC seção a seção, ignorando diferenças só de espaço.

Uso (copie o script para a pasta de trabalho e rode com -I):
    python3 -I diff_secoes.py versao_antiga.ext versao_nova.ext > diferencas.md

Entradas aceitas:
- PDF extraído com `pdftotext -layout arquivo.pdf saida.txt`. Páginas são separadas
  por form feed; as evidências saem como "p. N".
- DOCX extraído com `pandoc --quiet arquivo.docx -t markdown --wrap=none -o saida.md`.
  Os títulos de Word viram linhas com "#", mesmo com numeração automática; as
  evidências saem como "seção X, §N" (N = número do parágrafo dentro da seção).

Títulos reconhecidos:
- linhas com "#" (markdown);
- linhas numeradas, como "1 INTRODUÇÃO" ou "2.1 Trabalhos relacionados" (sem ponto
  depois do número, para não confundir com item de lista);
- numeração romana: "I. INTRODUÇÃO", "IX. Bibliografía:";
- "Chapter 1", "Capítulo 1", "Kapitel 1", "Chapitre 1", "Capitolo 1" (e "Chapter One");
- títulos não numerados comuns, com ou sem acento, em qualquer caixa, em pt, en, es,
  fr, de e it: Introduction/Introducción/Einleitung/Introduzione; Methods/Methodology/
  Metodología/Méthodologie/Methodik/Metodologia; Results/Resultados/Résultats/Ergebnisse;
  Discussion/Discusión/Discussion/Diskussion; Conclusion(s)/Conclusiones/Fazit/
  Schlussfolgerungen/Conclusioni; References/Bibliography/Referencias/Bibliographie/
  Literaturverzeichnis/Riferimenti; Abstract/Resumen/Résumé/Zusammenfassung/Riassunto;
  Acknowledgements/Agradecimientos/Remerciements/Danksagung/Ringraziamenti; Appendix/
  Apéndice/Anexo/Annexe/Anhang/Appendice; contents/índices (Contents, Índice,
  Sumário, Inhaltsverzeichnis, Table des matières, Indice, Sommario) etc.

Se alguma versão tiver menos de 3 seções reconhecidas, o script avisa e compara o
documento inteiro, parágrafo a parágrafo.
"""
import difflib
import re
import sys
import unicodedata

TITULOS_FIXOS = {
    # pt
    "resumo", "abstract", "sumario", "indice", "lista de figuras", "lista de tabelas",
    "introducao", "fundamentacao teorica", "referencial teorico", "revisao de literatura",
    "revisao bibliografica", "metodologia", "procedimentos metodologicos", "metodo",
    "materiais e metodos", "desenvolvimento", "analise", "resultados",
    "resultados e discussao", "discussao", "consideracoes", "consideracoes finais",
    "consideracoes finais e conclusao", "conclusao", "conclusoes", "referencias",
    "referencias bibliograficas", "agradecimentos", "glossario",
    "apendice", "anexo", "anexos", "apendices", "lista de abreviaturas e siglas",
    # en
    "introduction", "background", "literature review", "related work", "theoretical framework",
    "methods", "methodology", "materials and methods", "data and methods", "experimental setup",
    "results", "findings", "results and discussion", "discussion", "conclusion", "conclusions",
    "concluding remarks", "summary", "limitations", "future work", "acknowledgements",
    "acknowledgments", "references", "bibliography", "works cited", "appendix", "appendices",
    "table of contents", "contents", "list of figures", "list of tables",
    # es
    "introduccion", "marco teorico", "revision de la literatura", "metodologia",
    "metodos", "material y metodos", "resultados y discusion", "discusion", "conclusiones",
    "bibliografia", "referencias bibliograficas", "agradecimientos", "anexo", "apendice",
    "indice de figuras", "indice de tablas", "lista de cuadros", "resumen", "contenido",
    # fr
    "introduction", "cadre theorique", "revue de la litterature", "methodes", "methodologie",
    "resultats", "discussion", "conclusion", "bibliographie", "remerciements", "resume",
    "annexe", "annexes", "table des matieres", "sommaire", "liste des figures", "liste des tableaux",
    # de
    "einleitung", "theoretischer hintergrund", "forschungsstand", "methodik", "methoden",
    "ergebnisse", "diskussion", "fazit", "schlussfolgerungen", "schluss", "zusammenfassung",
    "literaturverzeichnis", "literatur", "danksagung", "anhang", "anhange", "inhaltsverzeichnis",
    "abbildungsverzeichnis", "tabellenverzeichnis",
    # it
    "introduzione", "quadro teorico", "metodi", "risultati", "conclusioni", "riferimenti",
    "riferimenti bibliografici", "riassunto", "ringraziamenti", "appendice", "indice",
    "sommario", "elenco delle figure", "elenco delle tabelle",
}
# Capítulo/Chapter/Kapitel/Chapitre/Capitolo + número (ou número romano, ou "One")
RE_CAPITULO = re.compile(
    r"(?i)^(?:chapter|cap[ií]tulo|kapitel|chapitre|capitolo|cap\.)\s+"
    r"(?:\d{1,2}|[IVXLC]{1,6}|one|two|three|four|five|six|seven|eight|nine|ten)\b.*$")
RE_ROMANO = re.compile(r"^[IVXLC]{1,6}\.\s+([A-ZÀ-Ú].*)$")
RE_MD_TITULO = re.compile(r"^#{1,6}\s+(.+?)\s*#*$")
RE_NUMERADO = re.compile(r"^\d+(?:\.\d+)*\s+([A-ZÀ-Ú].*)$")
RE_MARCA = re.compile(r"[*_\\]")
RE_PONTILHADO = re.compile(r"(?:\.\s*){4,}\d*\s*$|(?:\.\s*){2,}\d{1,4}\s*$")
RE_VAZIA = re.compile(r"(?i)\s,|\(\s*\)|\b(?:segundo|conforme|para|por|em|de|já)\s*,")
MIN_SECOES = 3


def chave(titulo):
    """Chave estável: sem marcas, numeração (arábica ou romana), acento, pontuação final, em minúsculas."""
    t = RE_MARCA.sub("", titulo)
    t = re.sub(r"^#+\s*", "", t)
    t = re.sub(r"^\d+(?:\.\d+)*\s+", "", t)
    t = re.sub(r"^[IVXLC]{1,6}\.\s+", "", t)
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode()
    return re.sub(r"\s+", " ", t).strip().lower().rstrip(".:")


def detectar_titulo(linha):
    """Devolve o texto do título se a linha for título de seção; senão None."""
    if RE_PONTILHADO.search(linha):  # linha de sumário: "1.1 Título . . . . 15"
        return None
    m = RE_MD_TITULO.match(linha)
    if m:
        return m.group(1)
    if len(linha) <= 90:
        m = RE_NUMERADO.match(linha)
        if m and not linha.endswith((".", ";", ",")) and not re.search(r"\s\d{1,3}$", linha):
            return linha
        k = chave(linha)
        if len(linha) <= 60 and (k in TITULOS_FIXOS or
                                 (re.match(r"(apendice|anexo)\b", k) and len(k) <= 40)):
            return linha
        if RE_CAPITULO.match(linha) and not linha.endswith((",", ";", ".")):
            return linha
        # "I. Introducción: El Problema", "IX. Bibliografía:": numeração romana + título curto
        if RE_ROMANO.match(linha) and len(linha) <= 110 and not linha.endswith((",", ";", ".")):
            return linha
    return None


def comparavel(texto):
    """Forma usada na comparação: sem marcas de markdown e com espaços normalizados."""
    return " ".join(RE_MARCA.sub("", texto).split())


def ler(caminho):
    """Devolve (secoes, ordem, tem_paginas).

    secoes: {chave: {"titulo": str, "pars": [(pagina, n, texto), ...]}}
    """
    secoes, ordem, buf = {}, [], []
    estado = {"chave": None, "n": 0}
    pagina = 1

    def abrir(titulo_bruto):
        base = chave(titulo_bruto) or "(sem titulo)"
        k, i = base, 2
        while k in secoes:
            k = f"{base} ({i})"
            i += 1
        secoes[k] = {"titulo": " ".join(RE_MARCA.sub("", titulo_bruto).split()), "pars": []}
        ordem.append(k)
        estado["chave"], estado["n"] = k, 0

    def fechar():
        if not buf:
            return
        if estado["chave"] is None:
            abrir("(antes da primeira seção)")
        estado["n"] += 1
        texto = " ".join(t for _, t in buf)
        secoes[estado["chave"]]["pars"].append((buf[0][0], estado["n"], texto))
        buf.clear()

    with open(caminho, encoding="utf-8", errors="replace") as f:
        for bruta in f:
            pagina += bruta.count("\f")
            linha = " ".join(bruta.replace("\f", " ").split())
            if not linha:
                fechar()
                continue
            titulo = detectar_titulo(linha)
            if titulo is not None:
                fechar()
                abrir(titulo)
                continue
            buf.append((pagina, linha))
    fechar()
    return secoes, ordem, pagina > 1


ANTES = "(antes da primeira secao)"


def reais(ordem):
    return [k for k in ordem if k != ANTES]


def unica_secao(secoes):
    """Junta todo o documento numa seção só (modo de reserva)."""
    pars, n = [], 0
    for k, s in secoes.items():
        for pag, _, texto in s["pars"]:
            n += 1
            pars.append((pag, n, texto))
    return {"doc": {"titulo": "documento inteiro", "pars": pars}}, ["doc"]


def localizacao(par, secao, tem_paginas):
    pag, n, _ = par
    if tem_paginas:
        return f"p. {pag}"
    return f"seção {secao['titulo']}, §{n}"


def trechos_mudados(a, b, ctx=6):
    """Palavras que mudaram entre dois parágrafos, com contexto curto."""
    wa, wb = a.split(), b.split()
    saida = []
    sm = difflib.SequenceMatcher(None, wa, wb, autojunk=False)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            continue
        antes = " ".join(wa[i1:i2])
        depois = " ".join(wb[j1:j2])
        esq = " ".join(wa[max(0, i1 - ctx):i1])
        dir_ = " ".join(wa[i2:i2 + ctx])
        partes = [p for p in (
            f"[-{antes}-]" if antes else "",
            f"{{+{depois}+}}" if depois else "",
        ) if p]
        saida.append(f"…{esq} {' '.join(partes)} {dir_}…".replace("  ", " "))
    return saida


def diferencas_secao(sec_a, sec_b, tem_a, tem_b):
    pa = [comparavel(t) for _, _, t in sec_a["pars"]]
    pb = [comparavel(t) for _, _, t in sec_b["pars"]]
    linhas = []
    sm = difflib.SequenceMatcher(None, pa, pb, autojunk=False)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            continue
        pares = min(i2 - i1, j2 - j1)
        for k in range(pares):
            ia, jb = i1 + k, j1 + k
            loc_a = localizacao(sec_a["pars"][ia], sec_a, tem_a)
            loc_b = localizacao(sec_b["pars"][jb], sec_b, tem_b)
            mudancas = trechos_mudados(pa[ia], pb[jb])
            linhas.append(f"- {loc_a} → {loc_b}: " + " | ".join(mudancas[:12]))
        for ia in range(i1 + pares, i2):
            loc = localizacao(sec_a["pars"][ia], sec_a, tem_a)
            linhas.append(f"- {loc} (removido): {pa[ia][:400]}")
        for jb in range(j1 + pares, j2):
            loc = localizacao(sec_b["pars"][jb], sec_b, tem_b)
            linhas.append(f"+ {loc} (incluído): {pb[jb][:400]}")
    return linhas


def citacoes_vazias(secoes, tem_paginas, nome):
    achados = []
    for k in secoes:
        s = secoes[k]
        for par in s["pars"]:
            m = RE_VAZIA.search(par[2])
            if m:
                trecho = par[2][max(0, m.start() - 40):m.end() + 40]
                achados.append(f"- {nome} {localizacao(par, s, tem_paginas)}: \"…{trecho}…\"")
    return achados


def presentes(secoes):
    chaves = " ".join(secoes.keys())
    return {
        "resumo/abstract": any(w in chaves for w in ("resumo", "abstract")),
        "sumário": any(w in chaves for w in ("sumario", "indice")),
        "referências": "referencias" in chaves,
    }


def main(antiga, nova):
    sa, oa, tp_a = ler(antiga)
    sb, ob, tp_b = ler(nova)
    modo = "seções"
    if len(reais(oa)) < MIN_SECOES or len(reais(ob)) < MIN_SECOES:
        modo = "parágrafos (reserva)"
        sa, oa = unica_secao(sa)
        sb, ob = unica_secao(sb)
        print(f"AVISO: menos de {MIN_SECOES} seções reconhecidas em uma das versões. "
              "Comparação feita por parágrafo, no documento inteiro.\n")
    print(f"# Diferenças entre versões (modo: {modo})\n")
    for nome, arq, s, o, tp in (("Antiga", antiga, sa, oa, tp_a), ("Nova", nova, sb, ob, tp_b)):
        formato = "com páginas (cite p. N)" if tp else "sem páginas (cite seção e §N)"
        print(f"- {nome}: {arq} · {len(reais(o))} seções · {formato}")
    print()

    print("## Seções reconhecidas (confira contra o sumário)\n")
    print("| Versão | Seção | Parágrafos |\n|---|---|---|")
    for nome, s, o in (("antiga", sa, oa), ("nova", sb, ob)):
        for k in o:
            print(f"| {nome} | {s[k]['titulo']} | {len(s[k]['pars'])} |")
    print()

    print("## Partes presentes\n")
    pa_, pb_ = presentes(sa), presentes(sb)
    for parte in pa_:
        print(f"- {parte}: antiga {'sim' if pa_[parte] else 'não'} · nova {'sim' if pb_[parte] else 'não'}")
    print()

    vazias = citacoes_vazias(sa, tp_a, "antiga") + citacoes_vazias(sb, tp_b, "nova")
    print("## Possíveis citações vazias (revisar à mão)\n")
    print("\n".join(vazias[:40]) if vazias else "- Nenhuma encontrada.")
    print()

    chaves = oa + [k for k in ob if k not in sa]
    print("## Diferenças por seção\n")
    sem_diferenca = 0
    for k in chaves:
        if k not in sb:
            print(f"### {sa[k]['titulo']}\n\nSeção só na versão antiga (removida; "
                  f"{len(sa[k]['pars'])} parágrafos). Confirme se é grafia diferente.\n")
            continue
        if k not in sa:
            print(f"### {sb[k]['titulo']}\n\nSeção só na versão nova (adicionada; "
                  f"{len(sb[k]['pars'])} parágrafos). Confirme se é grafia diferente.\n")
            continue
        linhas = diferencas_secao(sa[k], sb[k], tp_a, tp_b)
        if not linhas:
            sem_diferenca += 1
            continue
        print(f"### {sb[k]['titulo']}\n")
        print("\n".join(linhas) + "\n")
    print(f"Seções sem diferenças: {sem_diferenca}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])

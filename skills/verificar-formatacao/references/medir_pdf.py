"""Mede a formatação de um PDF de TCC (margens, fontes, espaçamento, recuos, paginação e títulos).

Uso (a partir da pasta de trabalho, com uma cópia deste arquivo nela):
    python3 -I medir_pdf.py ARQUIVO.pdf [PASTA_DE_SAIDA]

Gera, se PASTA_DE_SAIDA for dada:
    medicoes_pdf.json   cada medida com valor, unidade, tolerância, confiança e explicação

Idiomas: legendas (Figura, Figure, Figura, Abbildung, Tabla, Tabelle, Tableau, Quadro, Gráfico, Fonte, Source,
Quelle...), sumários e listas (Sumário, Índice, Contents, Inhaltsverzeichnis, Table des matières, Sommario, List of
Figures, Lista de..., Abbildungsverzeichnis...), referências (Referências, References, Bibliografía, Literaturverzeichnis,
Bibliographie, Riferimenti...), títulos numerados em romano (I., II.) e "Capítulo/Chapter/Kapitel/Chapitre N".
Papel: A4, Letter, A5, Legal ou outro; medidas também em polegadas (in) além de cm.

Sempre imprime um resumo legível. O PDF guarda a aparência da página, não a intenção do autor
(estilos). Medidas feitas aqui são aproximações; o DOCX continua preferível.

Níveis de confiança de cada medida:
    "exata"    lida do próprio arquivo (tamanho da página, nome e tamanho da fonte, números impressos)
    "±1 mm"    posição lida no texto (margens esquerda e superior, recuos, posição do número de página)
    "estimada" depende de suposições (margem inferior, margem direita sem justificação, espaçamento)
"""
import json
import os
import re
import statistics
import sys
from collections import Counter

try:
    import pdfplumber
except ImportError:
    sys.exit("ERRO: pdfplumber ausente. Rode com o Python que já o tem instalado, usando python3 -I.")

CM = 72 / 2.54                 # pontos por centímetro
A4 = (595.3, 841.9)            # pontos
TOL_A4 = 2.0                   # pontos de tolerância para reconhecer o papel
PAPEIS_PT = {"A4": (595.3, 841.9), "Letter": (612.0, 792.0), "A5": (419.5, 595.3), "Legal": (612.0, 1008.0)}
ASCENDENTE = 0.905             # ascendente aproximado de Arial/Liberation Sans (fração do corpo)
DESCENDENTE = 0.212            # descendente aproximado de Arial/Liberation Sans
TOLERANCIA_MM = "±1 mm"

RE_NUM_PAG = re.compile(r"^[\-–—\s]*\d{1,4}[\-–—\s]*$")
RE_LEGENDA = re.compile(r"^(Figura|Figure|Fig\.|Tabela|Table|Tabla|Tabelle|Tableau|Tabella|Gráfico|Gráfica|Grafico"
                        r"|Quadro|Cuadro|Fonte|Fuente|Source|Quelle|Imagem|Imagen|Bild|Abbildung|Immagine"
                        r"|Esquema|Diagrama)\b", re.I)
RE_SUMARIO = re.compile(r"^(SUMÁRIO|SUMARIO|ÍNDICE|INDICE|CONTENTS|TABLE OF CONTENTS|INHALTSVERZEICHNIS"
                        r"|TABLE DES MATIÈRES|TABLE DES MATIERES|SOMMARIO|ÍNDICE GENERAL|LIST OF FIGURES|LIST OF TABLES"
                        r"|LISTA DE (FIGURAS|TABELAS|TABLAS|QUADROS|ILUSTRAÇÕES)|LISTE DES (FIGURES|TABLEAUX)"
                        r"|ABBILDUNGSVERZEICHNIS|TABELLENVERZEICHNIS|INDICE DE (FIGURAS|TABLAS))\s*$", re.I)
RE_PONTILHADO = re.compile(r"(\.\s?){5,}")
RE_NUMERADO = re.compile(r"^(\d{1,2}(?:\.\d{1,2})*)\.?\s+[A-ZÀ-Ý]")
# numeração romana ("I. INTRODUÇÃO", "IV. Métodos") e de capítulo ("Capítulo 1", "Chapter 2", "Kapitel 3")
RE_ROMANO = re.compile(r"^([IVXLC]{1,6})\.\s+[A-ZÀ-Ý]")
RE_CAPITULO = re.compile(r"^(Cap[ií]tulo|Chapter|Kapitel|Chapitre|Capitolo|Cap\.)\s+(\d{1,2}|[IVXLC]{1,6})\b", re.I)
RE_CAIXA_ALTA = re.compile(r"^(?=.*[A-ZÀ-Ý]{3})[A-ZÀ-Ý0-9][A-ZÀ-Ý0-9 ,.\-–:ªº/]{3,}$")
RE_REFERENCIAS = re.compile(r"^(REFER[ÊE]NCIAS|REFERENCIAS|REFERENCES|BIBLIOGRAF[ÍI]A|BIBLIOGRAPHY"
                            r"|LITERATURVERZEICHNIS|BIBLIOGRAPHIE|RIFERIMENTI|LITERATUUR|WORKS CITED"
                            r"|LITERATURA CITADA)\b", re.I)
RE_NEGRITO = re.compile(r"Bold|Negrito|Black|Heavy|Semibold|Demi", re.I)
RE_PREFIXO_SUBCONJUNTO = re.compile(r"^[A-Z]{6}\+")
SUBSTITUTAS = {
    "LiberationSans": "Arial (substituta no PDF: Liberation Sans, mesmas métricas)",
    "LiberationSerif": "Times New Roman (substituta no PDF: Liberation Serif)",
    "Carlito": "Calibri (substituta no PDF: Carlito)",
}


def cm(pontos):
    return None if pontos is None else round(pontos / CM, 2)


def pol_de_pt(pontos):
    """Pontos -> polegadas (1 in = 72 pt)."""
    return None if pontos is None else round(pontos / 72, 2)


def pol_de_cm(valor):
    return None if valor is None else round(valor / 2.54, 2)


def mediana(valores):
    return statistics.median(valores) if valores else None


def moda(valores, passo):
    """Valor mais frequente, agrupado em faixas de 'passo' pontos."""
    if not valores:
        return None
    contagem = Counter(round(round(v / passo) * passo, 4) for v in valores)
    return contagem.most_common(1)[0][0]


def nome_fonte(nome):
    return RE_PREFIXO_SUBCONJUNTO.sub("", nome or "")


def familia(nome):
    base = re.split(r"[-,]", nome)[0]
    return SUBSTITUTAS.get(base, base)


def texto_da_linha(seg):
    """Texto do segmento. Alguns PDFs não gravam o espaço entre palavras: insere um quando o vão entre
    os glifos é maior que o normal de kerning (0,2 do tamanho da fonte)."""
    partes, anterior = [], None
    for c in seg:
        if anterior is not None and c["text"].strip() and anterior["text"].strip() \
                and c["x0"] - anterior["x1"] > 0.2 * max(c["size"], anterior["size"]) \
                and not partes[-1].endswith(" "):
            partes.append(" ")
        partes.append(c["text"])
        anterior = c
    return "".join(partes).strip()


def monta_linha(seg, altura, num):
    nao_brancos = [c for c in seg if c["text"].strip()]
    if not nao_brancos:
        return None
    contagem = Counter()
    for c in nao_brancos:
        nome = nome_fonte(c["fontname"])
        contagem[(nome, round(c["size"], 1), bool(RE_NEGRITO.search(nome)))] += 1
    (fonte, tam, negrito), _ = contagem.most_common(1)[0]
    return {
        "pagina": num,
        "texto": texto_da_linha(seg),
        "base": altura - nao_brancos[0]["matrix"][5],   # distância do topo até a linha de base
        "x0": min(c["x0"] for c in nao_brancos),
        "x1": max(c["x1"] for c in nao_brancos),
        "tam": tam,
        "fonte": fonte,
        "negrito": negrito,
        "n": len(nao_brancos),
        "tipo": None,
    }


def extrai_linhas(page, num):
    """Agrupa os caracteres em linhas pela linha de base, separando trechos muito afastados."""
    altura = page.height
    chars = [c for c in page.chars if c.get("size", 0) > 0]
    chars.sort(key=lambda c: (-c["matrix"][5], c["x0"]))
    grupos = []
    for c in chars:
        y = c["matrix"][5]
        if grupos and abs(grupos[-1][0] - y) <= 0.6:
            grupos[-1][1].append(c)
        else:
            grupos.append([y, [c]])
    linhas = []
    for _, cs in grupos:
        cs.sort(key=lambda c: c["x0"])
        segmentos, atual = [], [cs[0]]
        for anterior, c in zip(cs, cs[1:]):
            tam = max(anterior["size"], c["size"])
            if c["x0"] - anterior["x1"] > 3 * tam and c["text"].strip():
                segmentos.append(atual)
                atual = [c]
            else:
                atual.append(c)
        segmentos.append(atual)
        for seg in segmentos:
            linha = monta_linha(seg, altura, num)
            if linha:
                linhas.append(linha)
    return linhas


def tamanho_do_corpo(paginas):
    """Tamanho com mais caracteres entre 8 e 14 pt (o corpo do texto)."""
    contagem = Counter()
    for pag in paginas:
        for l in pag["linhas"]:
            if 8 <= l["tam"] <= 14:
                contagem[l["tam"]] += l["n"]
    return contagem.most_common(1)[0][0] if contagem else 12.0


def classifica(paginas, corpo, margem_esq, altura):
    """Atribui a cada linha um tipo: cabecalho, rodape, legenda, citacao, nota, titulo, corpo, referencias."""
    zona_topo = 3.1 * CM
    zona_base = altura - 2.4 * CM
    repetidas = Counter()
    for pag in paginas:
        vistos = set()
        for l in pag["linhas"]:
            if l["base"] < zona_topo or l["base"] > zona_base:
                chave = re.sub(r"\d+", "#", l["texto"].lower())
                if chave not in vistos:
                    repetidas[chave] += 1
                    vistos.add(chave)
    limite_repeticao = max(3, 0.25 * len(paginas))

    for pag in paginas:
        for l in pag["linhas"]:
            t, tam = l["texto"], l["tam"]
            recuo = l["x0"] - margem_esq
            repete = repetidas[re.sub(r"\d+", "#", t.lower())] >= limite_repeticao
            if l["base"] < zona_topo and (RE_NUM_PAG.match(t) or repete):
                l["tipo"] = "cabecalho"
            elif l["base"] > zona_base and (RE_NUM_PAG.match(t) or repete):
                l["tipo"] = "rodape"
            elif RE_LEGENDA.match(t) and tam <= corpo + 0.5 and len(t) <= 300:
                l["tipo"] = "legenda"
            elif 2.5 * CM <= recuo <= 8 * CM and tam <= corpo + 0.5 and not l["negrito"]:
                l["tipo"] = "candidata_citacao"
            elif tam < corpo - 0.5:
                l["tipo"] = "nota"
            elif eh_titulo(l, corpo, recuo):
                l["tipo"] = "titulo"
            else:
                l["tipo"] = "corpo"


def em_tabela(l, regras):
    """Linha entre duas réguas horizontais que cobrem a sua largura: está dentro de uma tabela."""
    cobre = [(t) for t, x0, x1 in regras if x0 <= l["x0"] + 2 and x1 >= l["x1"] - 2]
    return any(t < l["base"] for t in cobre) and any(t > l["base"] for t in cobre)


def confirma_citacoes(paginas):
    """Bloco de citação longa: duas ou mais linhas seguidas, no mesmo recuo, que chegam perto da margem direita,
    e fora de tabelas. As demais linhas recuadas viram 'tabela'."""
    limite_direita = A4[0] - 2 * CM - 1.2 * CM
    for pag in paginas:
        for l in pag["linhas"]:
            if l["tipo"] == "candidata_citacao" and em_tabela(l, pag["regras"]):
                l["tipo"] = "tabela"
        ls = sorted((l for l in pag["linhas"] if l["tipo"] == "candidata_citacao"), key=lambda x: x["base"])
        grupos, atual = [], []
        for l in ls:
            if atual and l["base"] - atual[-1]["base"] <= 1.9 * l["tam"] and abs(l["x0"] - atual[-1]["x0"]) < 1.5:
                atual.append(l)
            else:
                if atual:
                    grupos.append(atual)
                atual = [l]
        if atual:
            grupos.append(atual)
        for g in grupos:
            ok = len(g) >= 2 and max(x["x1"] for x in g) >= limite_direita
            for x in g:
                x["tipo"] = "citacao" if ok else "tabela"
        for l in pag["linhas"]:
            if l["tipo"] == "candidata_citacao":
                l["tipo"] = "tabela"


def eh_titulo(l, corpo, recuo):
    t = l["texto"]
    if len(t) > 160 or len(t) < 4:
        return False
    if l["tam"] > corpo + 0.5:
        return True
    if l["negrito"]:
        return True
    if RE_NUMERADO.match(t) and len(t) <= 120 and recuo < 1.5 * CM:
        return True
    if RE_CAPITULO.match(t) and len(t) <= 120 and recuo < 1.5 * CM:
        return True
    if RE_ROMANO.match(t) and len(t) <= 120 and recuo < 1.5 * CM and not t.endswith("."):
        return True
    return bool(RE_CAIXA_ALTA.match(t) and len(t) <= 120)


def nivel_do_titulo(texto):
    m = RE_NUMERADO.match(texto)
    if m:
        return m.group(1).count(".") + 1
    if RE_CAPITULO.match(texto) or RE_ROMANO.match(texto):
        return 1
    return 1 if RE_CAIXA_ALTA.match(texto) else 2


def marca_secoes(paginas):
    """Linhas do bloco REFERÊNCIAS viram 'referencias'. Título primário (exceto REFERÊNCIAS) encerra o bloco."""
    secao = "corpo"
    for pag in paginas:
        if pag["sumario"]:
            continue
        for l in sorted(pag["linhas"], key=lambda x: x["base"]):
            t = l["texto"]
            if l["tipo"] == "titulo":
                if RE_REFERENCIAS.match(t):
                    secao = "referencias"
                elif secao == "referencias" and not (
                        RE_NUMERADO.match(t) or (RE_CAIXA_ALTA.match(t) and not t.endswith((".", ",")))):
                    l["tipo"] = "referencias"
                elif nivel_do_titulo(t) == 1 and len(t) <= 60:
                    secao = "corpo"
            elif l["tipo"] == "corpo" and secao == "referencias":
                l["tipo"] = "referencias"


def classe_espacamento(razao):
    """Razão = distância entre linhas de base ÷ tamanho da fonte.

    Simples ≈ 1,15 (faixa 1,08–1,30); 1,5 ≈ 1,7 (1,45–1,90); duplo ≈ 2,3 (1,95–2,60). A faixa do duplo
    começa em 1,95 porque alguns motores (Word, LibreOffice com fonte de métricas próprias) fixam o duplo
    em 2 × a altura da fonte, e não em 2,3 ×.
    """
    if razao is None:
        return "não medido"
    if 1.08 <= razao <= 1.30:
        return "simples"
    if 1.45 <= razao <= 1.90:
        return "1,5"
    if 1.95 <= razao <= 2.60:
        return "duplo"
    return "indeterminado"


def espacamento_do_tipo(usadas, tipo):
    razoes, deltas = [], []
    for pag in usadas:
        ls = sorted((l for l in pag["linhas"] if l["tipo"] == tipo), key=lambda x: x["base"])
        for a, b in zip(ls, ls[1:]):
            d = b["base"] - a["base"]
            if abs(a["tam"] - b["tam"]) < 0.3 and 0.8 * a["tam"] < d < 2.6 * a["tam"]:
                razoes.append(d / a["tam"])
                deltas.append(d)
    if len(razoes) < 5:
        return {"pares_medidos": len(razoes), "razao": None, "classe": "não medido"}
    contagem = Counter(round(round(r / 0.05) * 0.05, 2) for r in razoes)
    faixa = contagem.most_common(1)[0][0]
    escolhidos = [r for r in razoes if abs(r - faixa) <= 0.05]
    razao = round(statistics.median(escolhidos), 2)
    pts = round(statistics.median(d for d, r in zip(deltas, razoes) if abs(r - faixa) <= 0.05), 1)
    return {"pares_medidos": len(razoes), "razao": razao, "distancia_pt": pts,
            "classe": classe_espacamento(razao), "consistencia": round(len(escolhidos) / len(razoes), 2)}


def recuo_primeira_linha(paginas, esq):
    """Recuo típico da primeira linha de parágrafo: mediana das linhas da faixa mais frequente."""
    recuos = [(l["x0"] - esq) / CM for pag in paginas for l in pag["linhas"]
              if l["tipo"] == "corpo" and 0.3 <= (l["x0"] - esq) / CM < 2.5]
    if len(recuos) < 3:
        return None
    faixa = moda(recuos, 0.05)
    return round(statistics.median(r for r in recuos if abs(r - faixa) <= 0.05), 2)


def dominante(linhas):
    """Fonte, tamanho e negrito que mais aparecem (por caracteres) nas linhas dadas."""
    contagem = Counter()
    for l in linhas:
        contagem[(l["fonte"], l["tam"], l["negrito"])] += l["n"]
    if not contagem:
        return None
    total = sum(contagem.values())
    (fonte, tam, negrito), n = contagem.most_common(1)[0]
    return {"nome_pdf": fonte, "familia": familia(fonte), "tamanho_pt": tam,
            "negrito": negrito, "parcela_dos_caracteres": round(n / total, 2)}


def analisa(caminho):
    with pdfplumber.open(caminho) as pdf:
        paginas = []
        for i, page in enumerate(pdf.pages, 1):
            regras = [(l["top"], l["x0"], l["x1"]) for l in page.lines if abs(l["top"] - l["bottom"]) < 0.5]
            paginas.append({"n": i, "w": page.width, "h": page.height,
                            "linhas": extrai_linhas(page, i), "regras": regras})
        n_paginas = len(pdf.pages)
        largura, altura = pdf.pages[0].width, pdf.pages[0].height

    for pag in paginas:
        pag["sumario"] = any(RE_SUMARIO.match(l["texto"]) for l in pag["linhas"]) or \
            sum(1 for l in pag["linhas"] if RE_PONTILHADO.search(l["texto"])) >= 5

    corpo = tamanho_do_corpo(paginas)
    # Margem esquerda provisória: moda dos inícios de linhas longas no tamanho do corpo
    provisoria = [l["x0"] for pag in paginas for l in pag["linhas"]
                  if abs(l["tam"] - corpo) <= 0.5 and l["n"] >= 15]
    esq_provisoria = moda(provisoria, 0.5) or 85.0
    classifica(paginas, corpo, esq_provisoria, altura)
    confirma_citacoes(paginas)
    marca_secoes(paginas)

    # Páginas de texto corrido
    usadas, excluidas = [], []
    for pag in paginas:
        tipos = Counter(l["tipo"] for l in pag["linhas"])
        if pag["sumario"]:
            excluidas.append({"pagina": pag["n"], "motivo": "sumário"})
            continue
        if tipos["corpo"] + tipos["referencias"] + tipos["citacao"] + tipos["titulo"] < 8:
            excluidas.append({"pagina": pag["n"], "motivo": "pouco texto (capa, folha de rosto, figura ou em branco)"})
            continue
        corpo_linhas = sorted((l for l in pag["linhas"]
                               if l["tipo"] in ("titulo", "corpo", "referencias", "citacao")),
                              key=lambda x: x["base"])
        if corpo_linhas[0]["tipo"] == "titulo":
            excluidas.append({"pagina": pag["n"], "motivo": "começa com título (topo não é margem de texto)"})
            continue
        usadas.append(pag)

    tipos_texto = ("corpo", "referencias")
    usadas_sem_titulo = usadas
    avisos = []
    if not usadas:
        avisos.append("Nenhuma página de texto corrido encontrada: margens não medidas.")
        usadas_sem_titulo = paginas
    # Conjunto amplo (inclui páginas que começam com título): para fontes, espaçamento, recuos e títulos
    texto_pags = [p for p in paginas if not p["sumario"] and
                  sum(1 for l in p["linhas"] if l["tipo"] in ("corpo", "referencias")) >= 8]
    ids_texto = {p["n"] for p in texto_pags}

    # Margens esquerda e direita, por página e por paridade (ímpar e par), para detectar margens espelhadas
    esq_por_pag, dir_por_pag = [], []
    for pag in usadas_sem_titulo:
        ls = [l for l in pag["linhas"] if l["tipo"] in tipos_texto]
        if not ls:
            continue
        esq_pag = moda([l["x0"] for l in ls], 0.5)
        if esq_pag is not None:
            esq_por_pag.append((pag["n"], esq_pag))
    esq = mediana([v for _, v in esq_por_pag]) or esq_provisoria

    # Margem superior: topo da primeira linha de texto (linha de base menos o ascendente)
    topos = []
    for pag in usadas_sem_titulo:
        # primeira linha de texto da página, de qualquer tipo (legenda ou título no topo também contam)
        cand = [l for l in pag["linhas"] if l["tipo"] in ("corpo", "referencias", "citacao", "titulo", "legenda")]
        if cand:
            l0 = min(cand, key=lambda x: x["base"])
            topos.append(l0["base"] - ASCENDENTE * l0["tam"])
    sup = mediana(topos)

    # Margem direita: borda das linhas intermediárias de parágrafos justificados (alinhadas entre si)
    justificadas_por_pag, com_intermediarias, justificadas = [], 0, 0
    ragged_por_pag = []
    esq_da_pagina = dict(esq_por_pag)
    for pag in usadas_sem_titulo:
        ls = sorted((l for l in pag["linhas"] if l["tipo"] in tipos_texto), key=lambda x: x["base"])
        if not ls:
            continue
        # sem justificação, a linha mais longa da página encosta na margem (com uma palavra de folga)
        ragged_por_pag.append((pag["n"], max(l["x1"] for l in ls)))
        esq_local = esq_da_pagina.get(pag["n"], esq)
        inter = []
        for a_, b_ in zip(ls, ls[1:]):
            if a_["tam"] == b_["tam"] and 0 < b_["base"] - a_["base"] <= 1.9 * a_["tam"] \
                    and abs(b_["x0"] - esq_local) < 1.5:
                inter.append(a_["x1"])
        if len(inter) >= 5:
            com_intermediarias += 1
            med = statistics.median(inter)
            if sum(1 for x in inter if abs(x - med) <= 1.5) / len(inter) >= 0.7:
                justificadas += 1
                justificadas_por_pag.append((pag["n"], med))
    justificado = com_intermediarias > 0 and justificadas >= 0.5 * com_intermediarias
    dir_por_pag = justificadas_por_pag if justificado else ragged_por_pag
    direita = mediana([v for _, v in dir_por_pag])

    def por_paridade(pares):
        out = {}
        for nome, resto in (("impares", 1), ("pares", 0)):
            vals = [v for n, v in pares if n % 2 == resto]
            out[nome] = mediana(vals)
        return out

    esq_paridade = por_paridade(esq_por_pag)
    dir_paridade = por_paridade(dir_por_pag)
    def diferem(par):
        return par["impares"] is not None and par["pares"] is not None and abs(par["impares"] - par["pares"]) > 1.0
    espelhadas = diferem(esq_paridade) or diferem(dir_paridade)
    if espelhadas:
        avisos.append("Margens diferentes em páginas ímpares e pares (margens espelhadas). "
                      "Valores por paridade em 'margens_por_paridade'.")

    # Margem inferior: menor distância entre a última linha de texto e a borda (páginas mais cheias)
    inferiores = []
    for pag in usadas_sem_titulo:
        cand = [l for l in pag["linhas"] if l["tipo"] in ("corpo", "referencias", "citacao", "titulo", "legenda")]
        if cand:
            ult = max(cand, key=lambda x: x["base"])
            inferiores.append(altura - (ult["base"] + DESCENDENTE * ult["tam"]))
    inf = margem_inferior_robusta(inferiores)

    # Recuos
    recuo_1a = recuo_primeira_linha(texto_pags, esq)
    cit = [l for pag in texto_pags for l in pag["linhas"] if l["tipo"] == "citacao"]
    recuo_cit = mediana([(l["x0"] - esq) / CM for l in cit]) if len(cit) >= 3 else None

    # Fontes por tipo de bloco
    por_tipo = {t: [l for pag in texto_pags for l in pag["linhas"] if l["tipo"] == t] for t in
                ("corpo", "referencias", "citacao", "nota", "legenda", "titulo")}
    fontes = {
        "corpo": dominante(por_tipo["corpo"] + por_tipo["referencias"]),
        "citacao_longa": dominante(por_tipo["citacao"]),
        "notas": dominante(por_tipo["nota"]),
        "legendas": dominante(por_tipo["legenda"]),
    }

    # Espaçamento
    espac = {t: espacamento_do_tipo(texto_pags, t) for t in ("corpo", "citacao", "referencias")}

    # Títulos
    # Fim de cada página: distância entre a última linha de texto e a margem inferior medida
    fim_pagina = {}
    for pag in paginas:
        cand = [l for l in pag["linhas"] if l["tipo"] in ("corpo", "referencias", "citacao", "titulo",
                                                          "legenda", "nota")]
        if cand:
            ult = max(cand, key=lambda x: x["base"])
            fim_pagina[pag["n"]] = (altura - (ult["base"] + DESCENDENTE * ult["tam"])) - (inf or 0)
    titulos = []
    primeira_texto = min(ids_texto) if ids_texto else 1
    for pag in paginas:
        if pag["sumario"] or pag["n"] < primeira_texto:
            continue
        ordenadas = sorted(pag["linhas"], key=lambda x: x["base"])
        primeira = next((l for l in ordenadas if l["tipo"] in ("titulo", "corpo", "referencias",
                                                              "citacao", "legenda")), None)
        for idx, l in enumerate(ordenadas):
            # Segunda linha de um título que ocupa duas linhas: não conta como outro título
            anterior = ordenadas[idx - 1] if idx else None
            if anterior is not None and anterior["tipo"] == "titulo" and l["tipo"] == "titulo" \
                    and l["base"] - anterior["base"] <= 1.9 * l["tam"]:
                continue
            if l["tipo"] == "titulo" and not RE_PONTILHADO.search(l["texto"]):
                inicia = primeira is l
                # Título no topo: 'fluxo natural' se a página anterior estava cheia; senão a causa
                # (quebra manual ou regra de manter com o parágrafo seguinte) não é determinada pelo PDF.
                tipo_inicio = None
                if inicia:
                    sobra = fim_pagina.get(pag["n"] - 1)
                    if sobra is not None and sobra < 2 * 1.72 * l["tam"]:
                        tipo_inicio = "fluxo natural (página anterior cheia)"
                    else:
                        tipo_inicio = "causa não determinada (quebra manual ou regra de manter com o seguinte)"
                titulos.append({
                    "pagina": pag["n"],
                    "texto": l["texto"][:90],
                    "nivel": nivel_do_titulo(l["texto"]),
                    "tamanho_pt": l["tam"],
                    "negrito": l["negrito"],
                    "fonte": familia(l["fonte"]),
                    "inicia_pagina": inicia,
                    "inicio_tipo": tipo_inicio,
                    "distancia_topo_cm": None if sup is None else
                    round((l["base"] - ASCENDENTE * l["tam"] - sup) / CM, 2),
                })
    primarios = [t for t in titulos if t["nivel"] == 1]
    iniciam = [t for t in primarios if t["inicia_pagina"]]
    quebras_prov = [t for t in primarios if t["inicio_tipo"] and t["inicio_tipo"].startswith("causa")]

    # Paginação
    numeros = []
    for pag in paginas:
        for l in pag["linhas"]:
            if l["tipo"] in ("cabecalho", "rodape") and RE_NUM_PAG.match(l["texto"]):
                chave = "impares" if pag["n"] % 2 else "pares"
                dref = dir_paridade.get(chave) or direita or 0
                eref = esq_paridade.get(chave) or esq
                if l["x1"] >= dref - 1.0 * CM:
                    alinhamento = "direita"
                elif l["x0"] <= eref + 1.0 * CM:
                    alinhamento = "esquerda"
                else:
                    alinhamento = "centro"
                posicao = ("superior" if l["tipo"] == "cabecalho" else "inferior") + " " + alinhamento
                numeros.append({"pagina_fisica": pag["n"], "numero_impresso": int(re.findall(r"\d+", l["texto"])[0]),
                                "posicao": posicao, "tamanho_pt": l["tam"]})
                break
    numeros.sort(key=lambda x: x["pagina_fisica"])
    # Mantém só os números que seguem o deslocamento da maioria (descarta anos de capa, datas etc.)
    desloc = Counter(n["numero_impresso"] - n["pagina_fisica"] for n in numeros)
    principal = desloc.most_common(1)[0][0] if desloc else 0
    descartados = [n for n in numeros if n["numero_impresso"] - n["pagina_fisica"] != principal]
    numeros = [n for n in numeros if n["numero_impresso"] - n["pagina_fisica"] == principal]
    quebras = []
    for a, b in zip(numeros, numeros[1:]):
        if b["numero_impresso"] - a["numero_impresso"] != b["pagina_fisica"] - a["pagina_fisica"]:
            quebras.append({"entre_fisicas": [a["pagina_fisica"], b["pagina_fisica"]],
                            "impressos": [a["numero_impresso"], b["numero_impresso"]]})
    deslocamentos = sorted({n["numero_impresso"] - n["pagina_fisica"] for n in numeros})
    sem_numero = [p["n"] for p in usadas if p["n"] > (numeros[0]["pagina_fisica"] if numeros else 10 ** 6)
                  and p["n"] not in {x["pagina_fisica"] for x in numeros}]

    tamanhos_ok = all(v is not None for v in (esq, sup, direita, inf))
    altura_cm, largura_cm = cm(altura), cm(largura)
    nome_papel = next((n for n, (w, h) in PAPEIS_PT.items()
                       if abs(largura - w) <= TOL_A4 and abs(altura - h) <= TOL_A4), "outro")
    res = {
        "arquivo": os.path.basename(caminho),
        "paginas_total": n_paginas,
        "paginas_de_texto_usadas": [p["n"] for p in usadas],
        "paginas_excluidas": excluidas,
        "tamanho_corpo_detectado_pt": corpo,
        "papel": {"valor": nome_papel,
                  "largura_cm": largura_cm, "altura_cm": altura_cm,
                  "largura_pol": pol_de_pt(largura), "altura_pol": pol_de_pt(altura),
                  "tolerancia": "exata", "confianca": "exata",
                  "explicacao": "Tamanho da página gravado no PDF, comparado com A4, Letter, A5 e Legal."},
        "margens": {
            "superior": {"valor": cm(sup - 0) if sup is not None else None, "unidade": "cm",
                         "tolerancia": TOLERANCIA_MM, "confianca": TOLERANCIA_MM,
                         "explicacao": "Topo da primeira linha de texto de página corrida, menos o ascendente da fonte. "
                                       "Ascendente aproximado (0,905 do corpo), por isso ±1 mm."},
            "esquerda": {"valor": cm(esq), "unidade": "cm", "tolerancia": TOLERANCIA_MM,
                         "confianca": TOLERANCIA_MM,
                         "explicacao": "Coluna onde começa a maioria das linhas de texto corrido, em páginas sem título. "
                                       "A posição x0 do texto é exata; ±1 mm pela folga do glifo."},
            "direita": {"valor": cm(W_menos(largura, direita)) if direita is not None else None, "unidade": "cm",
                        "tolerancia": TOLERANCIA_MM if justificado else "sem garantia",
                        "confianca": TOLERANCIA_MM if justificado else "estimada",
                        "explicacao": (
                            "Borda direita das linhas intermediárias de parágrafos justificados (alinhadas entre si)."
                            if justificado else
                            "Texto sem justificação: o maior x1 de cada página (linha mais longa) aproxima a margem; "
                            "a margem real é no máximo esse valor. Estimada.")},
            "inferior": {"valor": cm(inf), "unidade": "cm", "tolerancia": "sem garantia",
                         "confianca": "estimada",
                         "explicacao": "Distância da última linha de texto à borda (percentil 25 das páginas de texto). A página pode "
                                       "não encher, e a última linha pode ficar até uma entrelinha acima da margem "
                                       "(" + (f"≈ {round(espac['corpo']['distancia_pt'] / CM, 2)} cm nesta medição"
                                              if espac['corpo'].get('distancia_pt') else "entrelinha não medida")
                                       + "). Por isso o valor é um limite superior da margem real."},
        },
        "fontes": fontes,
        "espacamento": {t: {**v, "confianca": "estimada",
                            "explicacao": "Razão = distância entre linhas de base consecutivas ÷ tamanho da fonte. "
                                          "Classes: simples ≈ 1,15–1,2; 1,5 ≈ 1,7–1,8 (1,5 × 1,15); duplo ≈ 2,3."}
                        for t, v in espac.items()},
        "recuos": {
            "primeira_linha_cm": {"valor": recuo_1a, "unidade": "cm",
                                  "tolerancia": TOLERANCIA_MM, "confianca": TOLERANCIA_MM,
                                  "explicacao": "Moda dos recuos positivos de linhas de corpo, em relação à margem esquerda. "
                                                "Só conta linhas no recuo típico de parágrafo (0,3 a 2,5 cm)."},
            "citacao_longa_cm": {"valor": cm(recuo_cit * CM) if recuo_cit is not None else None, "unidade": "cm",
                                 "tolerancia": TOLERANCIA_MM, "confianca": TOLERANCIA_MM,
                                 "explicacao": "Mediana do recuo das linhas em bloco de citação (recuo ≥ 2,5 cm)."
                                 if recuo_cit is not None else "Nenhum bloco de citação recuada encontrado."},
        },
        "paginacao": {
            "numeros_encontrados": len(numeros),
            "numeros_descartados_fora_da_sequencia": [n["pagina_fisica"] for n in descartados],
            "primeira_pagina_com_numero": numeros[0] if numeros else None,
            "posicao_mais_comum": Counter(n["posicao"] for n in numeros).most_common(1)[0][0] if numeros else None,
            "posicao_por_paridade": {
                "impares": dict(Counter(n["posicao"] for n in numeros if n["pagina_fisica"] % 2)),
                "pares": dict(Counter(n["posicao"] for n in numeros if not n["pagina_fisica"] % 2))},
            "deslocamento_impresso_menos_fisico": deslocamentos,
            "quebras_de_sequencia": quebras,
            "paginas_de_texto_sem_numero": sem_numero,
            "confianca": "exata",
            "explicacao": "Número lido do texto da página (exata). A posição é ±1 mm.",
        },
        "margens_por_paridade": {
            "espelhadas": espelhadas,
            "esquerda_cm": {k: cm(v) for k, v in esq_paridade.items()},
            "direita_cm": {k: cm(largura - v) if v is not None else None for k, v in dir_paridade.items()},
            "explicacao": "Margens medidas separadamente em páginas ímpares e pares. Se diferem mais de 1 mm, "
                          "o documento usa margens espelhadas.",
        },
        "titulos": {
            "lista": titulos,
            "primarios_total": len(primarios),
            "primarios_iniciam_pagina": len(iniciam),
            "primarios_com_causa_nao_determinada": [t["texto"] for t in quebras_prov],
            "primarios_nao_iniciam_pagina": [t["texto"] for t in primarios if not t["inicia_pagina"]],
            "confianca": "exata",
            "explicacao": "Negrito e tamanho lidos do PDF (exata). 'Começa a página' = o título é a primeira linha de "
                          "texto (±1 mm). O PDF não mostra se a quebra é manual: 'fluxo natural' só quando a "
                          "página anterior estava cheia; nos demais casos a causa não é determinada.",
        },
        "avisos": avisos,
        "explicacao_confianca": [
            "Papel: exata (tamanho gravado no PDF).",
            "Margem superior e esquerda: ±1 mm (posição do texto; ascendente da fonte aproximado).",
            "Margem direita: ±1 mm se o texto é justificado (bordas alinhadas); senão estimada.",
            "Margem inferior: estimada (a última linha pode não chegar à margem).",
            "Fontes: exata quanto ao tamanho e ao nome gravado. O nome pode ser a fonte substituta "
            "(Liberation Sans no lugar de Arial), com as mesmas métricas.",
            "Espaçamento: estimada, porque a razão depende do motor que gerou o PDF.",
            "Recuos e posição do número: ±1 mm. Sequência de números: exata.",
            "O PDF guarda a aparência da página, não a intenção do autor (estilos). DOCX continua preferível.",
        ],
    }
    if justificado is False and direita is not None and (largura - direita) < 2 * CM:
        avisos.append("Margem direita medida abaixo de 2 cm sem justificação: verifique se há linhas que passam da margem.")
    if not tamanhos_ok:
        avisos.append("Alguma margem não pôde ser medida (poucas páginas de texto).")
    if espelhadas:
        for chave in ("esquerda", "direita"):
            res["margens"][chave]["explicacao"] = ("Margens espelhadas: o valor acima é a mediana das páginas. "
                                                   "Os valores por paridade estão em 'margens_por_paridade'.")
    for chave_margem in res["margens"]:
        res["margens"][chave_margem]["valor_pol"] = pol_de_cm(res["margens"][chave_margem]["valor"])
    res["_resumo_de_medidas"] = {"justificado": justificado,
                                 "paginas_justificadas": justificadas,
                                 "paginas_com_amostra": com_intermediarias}
    return res


def margem_inferior_robusta(distancias):
    """Menor distância da última linha ao pé que é compartilhada por ao menos 3 páginas (ou 10%).

    O mínimo puro é derrubado por uma figura ou legenda no pé de uma página; a média sobe com páginas
    que não enchem. Uma distância repetida em várias páginas é a margem, com a folga de uma entrelinha.
    """
    if not distancias:
        return None
    minimo_paginas = max(3, 0.1 * len(distancias))
    for v in sorted(distancias):
        if sum(1 for x in distancias if v <= x <= v + 0.3 * CM) >= minimo_paginas:
            return v
    return min(distancias)


def p90(valores):
    ordenados = sorted(valores)
    return ordenados[int(0.9 * (len(ordenados) - 1))] if ordenados else None


def W_menos(largura, direita):
    """Distância da borda direita da página até a borda direita do texto, em pontos."""
    return largura - direita


def fmt(valor):
    if valor is None:
        return "não medido"
    if isinstance(valor, float):
        return f"{valor:.2f}".replace(".", ",")
    return str(valor)


def resumo(r):
    linhas = []
    linhas.append("MEDIÇÃO DO PDF (APROXIMADA)")
    linhas.append("O PDF guarda a aparência da página, não a intenção do autor (estilos). "
                  "Para conferir estilos, o DOCX continua preferível.")
    linhas.append(f"Arquivo: {r['arquivo']} | páginas: {r['paginas_total']} | "
                  f"páginas de texto usadas: {len(r['paginas_de_texto_usadas'])}")
    p = r["papel"]
    linhas.append(f"\nPAPEL: {p['valor']} ({fmt(p['largura_cm'])} x {fmt(p['altura_cm'])} cm) "
                  f"[{p['confianca']}]")
    linhas.append(f"  em polegadas: {fmt(p['largura_pol'])} x {fmt(p['altura_pol'])} in")
    linhas.append("\nMARGENS (cm; entre parênteses, em polegadas)")
    for nome, m in r["margens"].items():
        linhas.append(f"  {nome:<10} {fmt(m['valor']):>7} ({fmt(pol_de_cm(m['valor']))} in)   "
                      f"tolerância: {m['tolerancia']:<13} confiança: {m['confianca']}")
    mp = r["margens_por_paridade"]
    if mp["espelhadas"]:
        linhas.append(f"  MARGENS ESPELHADAS: páginas ímpares esquerda {fmt(mp['esquerda_cm']['impares'])} / direita "
                      f"{fmt(mp['direita_cm']['impares'])}; páginas pares esquerda {fmt(mp['esquerda_cm']['pares'])} / "
                      f"direita {fmt(mp['direita_cm']['pares'])} cm")
    else:
        linhas.append("  Direita: " + r["margens"]["direita"]["explicacao"])
    linhas.append("\nFONTES")
    for nome, f in r["fontes"].items():
        if f is None:
            linhas.append(f"  {nome:<14} não encontrada")
            continue
        neg = "negrito" if f["negrito"] else "regular"
        linhas.append(f"  {nome:<14} {f['familia']} {fmt(f['tamanho_pt'])} pt, {neg} "
                      f"({int(f['parcela_dos_caracteres'] * 100)}% dos caracteres) [exata]")
    linhas.append("\nESPAÇAMENTO ENTRE LINHAS (razão = distância da linha de base ÷ fonte) [estimada]")
    for nome, e in r["espacamento"].items():
        if e["razao"] is None:
            linhas.append(f"  {nome:<12} não medido ({e['pares_medidos']} pares)")
        else:
            linhas.append(f"  {nome:<12} razão {fmt(e['razao'])} -> {e['classe']} "
                          f"({e['pares_medidos']} pares, {e.get('distancia_pt', '?')} pt)")
    linhas.append("\nRECUOS (cm)")
    linhas.append(f"  1ª linha de parágrafo  {fmt(r['recuos']['primeira_linha_cm']['valor'])}   "
                  f"tolerância: {TOLERANCIA_MM}  confiança: {TOLERANCIA_MM}")
    linhas.append(f"  citação longa          {fmt(r['recuos']['citacao_longa_cm']['valor'])}   "
                  f"tolerância: {TOLERANCIA_MM}  confiança: {TOLERANCIA_MM}")
    pg = r["paginacao"]
    linhas.append("\nPAGINAÇÃO")
    if pg["primeira_pagina_com_numero"]:
        pr = pg["primeira_pagina_com_numero"]
        linhas.append(f"  primeira página numerada: física {pr['pagina_fisica']}, impressa {pr['numero_impresso']}, "
                      f"posição: {pr['posicao']} [exata; posição ±1 mm]")
        linhas.append(f"  deslocamento impresso − físico: {pg['deslocamento_impresso_menos_fisico']}")
        linhas.append(f"  quebras de sequência: {pg['quebras_de_sequencia'] or 'nenhuma'}")
        linhas.append(f"  páginas de texto sem número: {pg['paginas_de_texto_sem_numero'] or 'nenhuma'}")
    else:
        linhas.append("  nenhum número de página encontrado")
    tt = r["titulos"]
    linhas.append("\nTÍTULOS")
    linhas.append(f"  primários (nível 1): {tt['primarios_total']}, dos quais {tt['primarios_iniciam_pagina']} "
                  f"começam em nova página")
    if tt["primarios_com_causa_nao_determinada"]:
        linhas.append("  começam a página com causa não determinada (quebra manual ou manter com o seguinte): "
                      + "; ".join(x[:40] for x in tt["primarios_com_causa_nao_determinada"][:6]))
    if tt["primarios_nao_iniciam_pagina"]:
        linhas.append("  não começam em página nova: " + "; ".join(x[:50] for x in tt["primarios_nao_iniciam_pagina"][:6]))
    linhas.append("\nEXPLICAÇÃO DA CONFIANÇA")
    for item in r["explicacao_confianca"]:
        linhas.append("  - " + item)
    if r["avisos"]:
        linhas.append("\nAVISOS")
        for a in r["avisos"]:
            linhas.append("  - " + a)
    return "\n".join(linhas)


def main(caminho, pasta):
    r = analisa(caminho)
    texto = resumo(r)
    print(texto)
    if pasta:
        os.makedirs(pasta, exist_ok=True)
        with open(os.path.join(pasta, "medicoes_pdf.json"), "w", encoding="utf-8") as f:
            json.dump(r, f, ensure_ascii=False, indent=2)
        print(f"\nJSON: {os.path.join(pasta, 'medicoes_pdf.json')}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Uso: python3 -I medir_pdf.py ARQUIVO.pdf [PASTA_DE_SAIDA]")
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)

"""Extrai texto, formatação, tabelas, notas, campos e sumário de um DOCX.

Uso (a partir da pasta de trabalho, com uma cópia deste arquivo nela):
    python3 -I extrair_docx.py ARQUIVO.docx PASTA_DE_SAIDA [--pdf]

Gera em PASTA_DE_SAIDA:
    formato.json   formatação por seção e parágrafo, tabelas, notas, campos e sumário
    tcc.txt        texto na ordem do documento, com tabelas e notas ao final
    tcc.pdf        (com --pdf) conversão via LibreOffice, para conferir páginas
    paginas.json   (com --pdf) página física de cada título e legenda, e número impresso candidato

Idiomas: títulos de sumário e de listas (Sumário, Índice, Contents, Table of Contents,
Inhaltsverzeichnis, Table des matières, Sommario, List of Figures/Tables, Lista de..., Abbildungsverzeichnis
etc.); legendas (Figure, Figura, Abbildung, Fig., Table, Tabla, Tabelle, Tableau, Gráfico, Quadro); estilos
"TOC N" e "Heading N" localizados (Sumário 1, Índice 1, Inhaltsverzeichnis 1, Título 1, Überschrift 1 etc.).
Papel: A4, Letter ou outro, com dimensões e margens também em polegadas (in).

Valores de campo (SEQ de legendas, TOC do sumário, PAGEREF) são o resultado guardado no arquivo.
O Word só os atualiza ao abrir o documento ou ao mandar atualizar. Por isso eles são marcados
como "cache, conferir no PDF".
"""
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata
import zipfile

try:
    from docx import Document
    from docx.oxml.ns import qn
    from docx.table import Table
    from docx.text.paragraph import Paragraph
    from lxml import etree
except ImportError as erro:
    sys.exit(
        f"ERRO: dependência ausente ({erro.name}). Instale com 'pip install python-docx lxml' "
        "no mesmo Python usado com -I."
    )

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
PARSER_SEGURO = etree.XMLParser(resolve_entities=False, no_network=True)
CACHE = "cache, conferir no PDF"


# Títulos de sumário e de listas (comparados sem acento e em minúsculas)
PALAVRAS_SUMARIO = ("sumario", "indice", "table of contents", "contents", "inhaltsverzeichnis",
                    "table des matieres", "sommario", "tabla de contenido", "indice general")
PALAVRAS_LISTA = ("lista de", "list of", "liste des", "elenco delle", "elenco dei", "abbildungsverzeichnis",
                  "tabellenverzeichnis", "indice de figuras", "indice de tablas", "tabla de figuras")
# Legendas: "Figura 1", "Table 2.", "Abbildung 3:", "Quadro 4"
RE_LEGENDA = re.compile(r"^(figure|figura|fig\.|abbildung|table|tabla|tabelle|tableau|tabela|quadro|cuadro"
                        r"|gr[aá]fico|gr[aá]fica|grafico)\s*\d", re.I)
# Estilos localizados: "TOC 1", "Sumário 1", "Índice 1", "Inhaltsverzeichnis 1", "Table des matières 1"
RE_ESTILO_TOC = re.compile(r"^(toc|sum[aá]rio|[ií]ndice|inhaltsverzeichnis|table des mati[eè]res|sommario"
                           r"|tabla de contenido)\s*\d+$", re.I)
# Estilos de título: "Heading 1", "Título 1", "Überschrift 1", "Titre 1", "Titolo 1"
RE_ESTILO_TITULO = re.compile(r"^(heading|t[ií]tulo|[üu]berschrift|titre|titolo|encabezado)\s*(\d)$", re.I)
PAPEIS = {"A4": (21.0, 29.7), "Letter": (21.59, 27.94)}


def sem_acento(texto):
    return "".join(c for c in unicodedata.normalize("NFKD", texto) if not unicodedata.combining(c)).lower()


def papel(largura, altura):
    """A4, Letter ou outro, pelas dimensões da página (tolerância de 2 mm)."""
    if largura is None or altura is None:
        return "desconhecido"
    lado = sorted((round(largura.cm, 2), round(altura.cm, 2)))
    for nome, (a, b) in PAPEIS.items():
        if abs(lado[0] - a) <= 0.2 and abs(lado[1] - b) <= 0.2:
            return nome
    return "outro"


def pol(length):
    return None if length is None else round(length.inches, 2)


def wq(tag):
    return "{%s}%s" % (W, tag)


def cm(length):
    return None if length is None else round(length.cm, 2)


def pt(value):
    if value is None:
        return None
    if isinstance(value, float):
        return round(value, 2)
    return round(value.pt, 1)


def herda(obj_fmt, attr, estilo):
    """Valor direto do parágrafo ou, se vazio, o herdado pela cadeia de estilos."""
    valor = getattr(obj_fmt, attr)
    while valor is None and estilo is not None:
        valor = getattr(estilo.paragraph_format, attr)
        estilo = estilo.base_style
    return valor


def atributo_run(run, attr, estilo):
    valor = getattr(run.font, attr)
    while valor is None and estilo is not None:
        valor = getattr(estilo.font, attr)
        estilo = estilo.base_style
    return valor


def formatos_do_paragrafo(p):
    """Formatação dominante (por caracteres) e se há mais de um formato no parágrafo."""
    contagem = {}
    for r in p.runs:
        if not r.text.strip():
            continue
        chave = (
            str(atributo_run(r, "name", p.style)),
            pt(atributo_run(r, "size", p.style)),
            bool(atributo_run(r, "bold", p.style)),
        )
        contagem[chave] = contagem.get(chave, 0) + len(r.text)
    if not contagem:
        return {"fonte": None, "tamanho_pt": None, "negrito": None, "fontes_mistas": False}
    dominante = max(contagem, key=contagem.get)
    trechos = [c for c in contagem if contagem[c] >= 4]
    return {
        "fonte": dominante[0],
        "tamanho_pt": dominante[1],
        "negrito": dominante[2],
        "fontes_mistas": len(trechos) > 1,
    }


def nome_estilo(p):
    estilo = p.style
    return estilo.name if estilo is not None else None


def campos_do_documento(body):
    """Percorre o corpo em ordem e devolve os campos (instrução + resultado guardado)."""
    paragrafos = list(body.iter(wq("p")))
    indice = {id(el): i for i, el in enumerate(paragrafos)}
    campos, pilha, par_atual = [], [], None
    eventos = body.iter(wq("p"), wq("fldChar"), wq("instrText"), wq("t"), wq("fldSimple"))
    for ev in eventos:
        tag = etree.QName(ev).localname
        if tag == "p":
            par_atual = indice.get(id(ev))
        elif tag == "fldSimple":
            resultado = "".join(t.text or "" for t in ev.iter(wq("t")))
            campos.append({"instr": ev.get(wq("instr")) or "", "resultado": resultado,
                           "paragrafo": par_atual, "simples": True})
        elif tag == "fldChar":
            tipo = ev.get(wq("fldCharType"))
            if tipo == "begin":
                pilha.append({"instr": "", "resultado": "", "em": "instr", "paragrafo": par_atual})
            elif tipo == "separate" and pilha:
                pilha[-1]["em"] = "res"
            elif tipo == "end" and pilha:
                campo = pilha.pop()
                campos.append({"instr": campo["instr"].strip(), "resultado": campo["resultado"],
                               "paragrafo": campo["paragrafo"], "simples": False})
        elif tag == "instrText" and pilha:
            pilha[-1]["instr"] += ev.text or ""
        elif tag == "t" and pilha and pilha[-1]["em"] == "res":
            pilha[-1]["resultado"] += ev.text or ""
    return campos


def bordas_da_tabela(tbl):
    borda = tbl._tbl.tblPr.find(wq("tblBorders")) if tbl._tbl.tblPr is not None else None
    if borda is None:
        return {"definidas": False}
    resultado = {"definidas": True}
    for lado in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = borda.find(wq(lado))
        resultado[lado] = None if el is None else el.get(wq("val"))
    return resultado


def paragrafo_info(p, origem):
    estilo = p.style
    fmt = formatos_do_paragrafo(p)
    return {
        "origem": origem,
        "estilo": nome_estilo(p),
        "texto": p.text[:120],
        "fonte": fmt["fonte"],
        "tamanho_pt": fmt["tamanho_pt"],
        "negrito": fmt["negrito"],
        "fontes_mistas": fmt["fontes_mistas"],
        "espac_linhas": pt(herda(p.paragraph_format, "line_spacing", estilo)),
        "espac_antes_pt": pt(herda(p.paragraph_format, "space_before", estilo)),
        "espac_depois_pt": pt(herda(p.paragraph_format, "space_after", estilo)),
        "recuo_1a_linha_cm": cm(herda(p.paragraph_format, "first_line_indent", estilo)),
        "recuo_esq_cm": cm(herda(p.paragraph_format, "left_indent", estilo)),
        "alinhamento": str(herda(p.paragraph_format, "alignment", estilo)),
        "quebra_antes": p.paragraph_format.page_break_before,
        "legenda_por_texto": bool(RE_LEGENDA.match(p.text.strip())),
    }


def paragrafos_da_tabela(tbl, doc, numero, linhas_saida, paragrafos, tabelas_info):
    """Lê as células (inclusive tabelas aninhadas) e acumula parágrafos e texto."""
    info = {"tabela": numero, "linhas": [], "bordas": bordas_da_tabela(tbl)}
    for r_i, linha in enumerate(tbl.rows):
        celulas = []
        for c in linha.cells:
            textos = []
            for p in c.paragraphs:
                if p.text.strip():
                    textos.append(p.text.strip())
                    paragrafos.append(paragrafo_info(p, f"tabela {numero}, linha {r_i + 1}"))
            for sub in c.tables:
                sub_info = paragrafos_da_tabela(sub, doc, f"{numero}.sub", [], paragrafos, tabelas_info)
                textos.append("[tabela aninhada]")
            celulas.append(" / ".join(textos))
        info["linhas"].append(celulas)
        linhas_saida.append(" | ".join(celulas))
    tabelas_info.append(info)
    return info


def notas_de_rodape(caminho):
    """Lê word/footnotes.xml. Ignora os separadores, que não são notas."""
    notas = []
    with zipfile.ZipFile(caminho) as z:
        if "word/footnotes.xml" not in z.namelist():
            return notas
        raiz = etree.fromstring(z.read("word/footnotes.xml"), PARSER_SEGURO)
    for nota in raiz.iter(wq("footnote")):
        if nota.get(wq("type")) in ("separator", "continuationSeparator"):
            continue
        texto = " ".join("".join(t.text or "" for t in p.iter(wq("t"))) for p in nota.iter(wq("p")))
        notas.append({"id": nota.get(wq("id")), "texto": texto.strip()[:300]})
    return notas


def normaliza(texto):
    return re.sub(r"\s+", " ", re.sub(r"[.…\t]+\s*\d*\s*$", "", texto)).strip().lower()


def analisa_sumario(paragrafos, campos):
    """Compara o sumário (estilos 'toc N') com os títulos (estilos 'heading N')."""
    toc_campo = [c for c in campos if c["instr"].upper().startswith("TOC")]
    entradas = [p for p in paragrafos if RE_ESTILO_TOC.match((p["estilo"] or "").strip())]
    titulos = []
    for p in paragrafos:
        m = RE_ESTILO_TITULO.match((p["estilo"] or "").strip())
        if m:
            titulos.append((int(m.group(2)), p["texto"]))
    resultado = {
        "campo_toc": bool(toc_campo),
        "instrucao": toc_campo[0]["instr"] if toc_campo else None,
        "entradas": len(entradas),
        "titulos_com_estilo_de_titulo": len(titulos),
        "aviso": None,
    }
    if not toc_campo and not entradas:
        resultado["aviso"] = "Sumário não encontrado como campo TOC nem com estilos 'toc N'. Pode estar digitado à mão."
        return resultado
    if not toc_campo:
        resultado["aviso"] = "Estilos 'toc N' presentes, mas sem campo TOC. Sumário pode ser manual."
    if toc_campo and "\\o" not in toc_campo[0]["instr"]:
        resultado["aviso"] = "Campo TOC sem '\\o': o sumário não é gerado a partir dos títulos."
    textos_toc = {normaliza(p["texto"]) for p in entradas}
    textos_tit = {normaliza(t) for _, t in titulos}
    resultado["titulos_sem_entrada"] = sorted(t for t in textos_tit if t and t not in textos_toc)[:20]
    resultado["entradas_sem_titulo"] = sorted(t for t in textos_toc if t and t not in textos_tit)[:20]
    return resultado


def converte_pdf(caminho, pasta, paginas_saida, titulos):
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        return None, "soffice não encontrado; instale o LibreOffice para conferir páginas."
    try:
        subprocess.run([soffice, "--headless", "--convert-to", "pdf", "--outdir", pasta, caminho],
                       check=True, timeout=240, capture_output=True)
    except (subprocess.SubprocessError, OSError) as erro:
        return None, f"falha na conversão para PDF: {erro}"
    pdf = os.path.join(pasta, os.path.splitext(os.path.basename(caminho))[0] + ".pdf")
    if not os.path.exists(pdf):
        return None, "PDF não foi gerado."
    final = os.path.join(pasta, "tcc.pdf")
    os.replace(pdf, final)
    try:
        bruto = subprocess.run(["pdftotext", "-layout", final, "-"], check=True,
                               capture_output=True, timeout=120).stdout.decode("utf-8", "replace")
    except (subprocess.SubprocessError, OSError) as erro:
        return final, f"PDF gerado, mas pdftotext falhou: {erro}"
    paginas = bruto.split("\f")
    def eh_lista(pagina):
        # sumário e listas: título (em qualquer idioma) ou muitas linhas terminadas em número de página
        linhas = [l.strip() for l in pagina.splitlines() if l.strip()]
        cab = sem_acento(" ".join(linhas[:3]))
        if any(w in cab for w in PALAVRAS_SUMARIO + PALAVRAS_LISTA):
            return True
        finais = sum(1 for l in linhas if re.search(r"(\.{3,}|\s{3,})\s*\d{1,3}$", l))
        return len(linhas) > 4 and finais / len(linhas) > 0.4
    listas = {n for n, p in enumerate(paginas, 1) if eh_lista(p)}
    def achar(trecho):
        alvo = normaliza(trecho)[:60]
        for n, pagina in enumerate(paginas, 1):
            if n in listas:
                continue
            linhas = [normaliza(l) for l in pagina.splitlines() if l.strip()]
            if alvo and any(l.startswith(alvo[:40]) for l in linhas):
                return n
        for n, pagina in enumerate(paginas, 1):
            if n not in listas and alvo and alvo in re.sub(r"\s+", " ", pagina).lower():
                return n
        return None
    total = len(paginas)
    def numero_impresso(pagina):
        linhas = [l.strip() for l in pagina.splitlines() if l.strip()]
        for linha in linhas[:3] + list(reversed(linhas[-3:])):
            m = re.fullmatch(r"(\d{1,3})", linha) or re.search(r"\s{5,}(\d{1,3})$", linha)
            if m and 0 < int(m.group(1)) <= total + 5:
                return int(m.group(1))
        return None
    info = {
        "total_paginas_pdf": len([p for p in paginas if p.strip()]),
        "aviso": "LibreOffice pode repaginar em relação ao Word. Confira as páginas no PDF.",
        "numero_impresso_candidato": {str(n): numero_impresso(p) for n, p in enumerate(paginas, 1)
                                      if numero_impresso(p) is not None},
        "titulos": {},
    }
    for texto in titulos:
        info["titulos"][texto[:80]] = achar(texto)
    with open(paginas_saida, "w", encoding="utf-8") as f:
        json.dump(info, f, ensure_ascii=False, indent=2)
    return final, None


def main(caminho, pasta, com_pdf):
    os.makedirs(pasta, exist_ok=True)
    doc = Document(caminho)
    dados = {"arquivo": os.path.basename(caminho), "secoes": [], "estilos_usados": {},
             "paragrafos": [], "tabelas": [], "notas_rodape": [], "campos": [],
             "sumario": {}, "avisos": []}

    for i, s in enumerate(doc.sections):
        pgnum = s._sectPr.find(qn("w:pgNumType"))
        dados["secoes"].append({
            "secao": i + 1,
            "papel": papel(s.page_width, s.page_height),
            "papel_cm": [cm(s.page_width), cm(s.page_height)],
            "papel_pol": [pol(s.page_width), pol(s.page_height)],
            "margens_cm": {"sup": cm(s.top_margin), "inf": cm(s.bottom_margin),
                           "esq": cm(s.left_margin), "dir": cm(s.right_margin)},
            "margens_pol": {"sup": pol(s.top_margin), "inf": pol(s.bottom_margin),
                            "esq": pol(s.left_margin), "dir": pol(s.right_margin)},
            "cabecalho_numero_pagina": "PAGE" in s.header._element.xml if not s.header.is_linked_to_previous else "herda",
            "rodape_numero_pagina": "PAGE" in s.footer._element.xml if not s.footer.is_linked_to_previous else "herda",
            "numeracao_inicia_em": pgnum.get(qn("w:start")) if pgnum is not None else None,
        })

    texto_linhas = []
    tabela_n = 0
    for child in doc.element.body.iterchildren():
        if child.tag == wq("p"):
            p = Paragraph(child, doc)
            info = paragrafo_info(p, "corpo")
            dados["paragrafos"].append(info)
            texto_linhas.append(p.text)
        elif child.tag == wq("tbl"):
            tabela_n += 1
            tbl = Table(child, doc)
            linhas = []
            paragrafos_da_tabela(tbl, doc, tabela_n, linhas, dados["paragrafos"], dados["tabelas"])
            texto_linhas.extend(linhas)

    for info in dados["paragrafos"]:
        nome = info["estilo"]
        dados["estilos_usados"][nome] = dados["estilos_usados"].get(nome, 0) + 1

    dados["notas_rodape"] = notas_de_rodape(caminho)
    dados["campos"] = [
        {**c, "cache": CACHE} for c in coleta_campos_com_paragrafo(doc)
    ]
    dados["sumario"] = analisa_sumario(dados["paragrafos"], dados["campos"])

    # Títulos e legendas para conferência de página no PDF
    titulos_pdf = [
        p["texto"] for p in dados["paragrafos"]
        if (RE_ESTILO_TITULO.match((p["estilo"] or "").strip())
            or re.match(r"^(caption|legenda)", (p["estilo"] or "").lower())
            or p.get("legenda_por_texto")) and p["texto"].strip()
    ]

    # Avisos de conferência
    corpo = [p for p in dados["paragrafos"] if p["origem"] == "corpo"]
    if not dados["notas_rodape"]:
        dados["avisos"].append("Notas de rodapé reais (footnotes.xml): nenhuma.")
    estilo_nota = [p for p in corpo if "footnote" in (p["estilo"] or "").lower()
                   or "rodap" in (p["estilo"] or "").lower()]
    if estilo_nota:
        dados["avisos"].append(
            f"{len(estilo_nota)} parágrafo(s) do corpo com estilo de nota de rodapé: possível nota digitada no corpo, "
            "não nota real. Conferir."
        )
    if dados["campos"]:
        dados["avisos"].append(f"{len(dados['campos'])} campo(s) com resultado guardado: {CACHE}.")
    for sec in dados["secoes"]:
        if sec["papel"] not in ("A4", "Letter"):
            dados["avisos"].append(f"Seção {sec['secao']}: papel {sec['papel']} "
                                   f"({sec['papel_cm'][0]} x {sec['papel_cm'][1]} cm). Confirme o papel exigido.")
    mistos = [p for p in dados["paragrafos"] if p["fontes_mistas"]]
    if mistos:
        dados["avisos"].append(f"{len(mistos)} parágrafo(s) com mais de um formato de fonte: ver campo fontes_mistas.")
    for t in dados["tabelas"]:
        b = t["bordas"]
        if b.get("definidas") and b.get("insideV") not in (None, "none", "nil"):
            dados["avisos"].append(f"Tabela {t['tabela']}: traços verticais internos (insideV={b['insideV']}). "
                                   "Padrão IBGE não os usa.")
    if dados["sumario"].get("aviso"):
        dados["avisos"].append(dados["sumario"]["aviso"])

    with open(os.path.join(pasta, "formato.json"), "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)
    with open(os.path.join(pasta, "tcc.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(texto_linhas))
        if dados["notas_rodape"]:
            f.write("\n\n[NOTAS DE RODAPÉ]\n" + "\n".join(n["texto"] for n in dados["notas_rodape"]))

    if com_pdf:
        final, aviso = converte_pdf(caminho, pasta, os.path.join(pasta, "paginas.json"), titulos_pdf)
        if aviso:
            dados["avisos"].append(aviso)
            print("AVISO:", aviso)
        if final:
            print("PDF:", final)

    print("Papel: " + ", ".join(f"seção {x['secao']} {x['papel']} ({x['papel_cm'][0]} x {x['papel_cm'][1]} cm; "
                                  f"{x['papel_pol'][0]} x {x['papel_pol'][1]} in)" for x in dados["secoes"]))
    print(f"Secoes: {len(dados['secoes'])} | Paragrafos: {len(dados['paragrafos'])} | "
          f"Tabelas: {len(dados['tabelas'])} | Notas: {len(dados['notas_rodape'])} | "
          f"Campos: {len(dados['campos'])} | Avisos: {len(dados['avisos'])}")


def coleta_campos_com_paragrafo(doc):
    return campos_do_documento(doc.element.body)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit("Uso: python3 -I extrair_docx.py ARQUIVO.docx PASTA_DE_SAIDA [--pdf]")
    main(sys.argv[1], sys.argv[2], "--pdf" in sys.argv[3:])

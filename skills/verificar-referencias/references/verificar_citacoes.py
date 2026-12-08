#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fase local da verificação de referências e citações de um TCC.

Uso (copie para a pasta de trabalho e rode com -I):
    python3 -I verificar_citacoes.py ARQUIVO

ARQUIVO pode ser:
  .txt   saída de `pdftotext -layout ARQUIVO.pdf TEXTO.txt` (entrada original;
         sem quebras de página, as páginas saem como "n/d")
  .pdf   lido direto com pdfplumber: páginas reais, sobrescritos e notas de rodapé
  .docx  lido direto com python-docx: sobrescritos e notas de rodapé reais;
         as páginas saem como "n/d"

Sistema de citação: o autor-data é sempre analisado. O numérico é analisado
quando o texto tem marcadores numéricos (sobrescritos, [n] ou (n)) e a lista
tem entradas numeradas. O casamento por sigla ou nome só é tentado para as
citações órfãs, assim nenhum casamento por sobrenome muda.

Opções (todas opcionais; sem elas o comportamento é automático):
  --perfil PERFIL   abnt | apa | chicago | mla | harvard | ieee | vancouver | iso690
                    só ajusta as expectativas: caixa alta do sobrenome (abnt,
                    iso690), ano entre parênteses (apa), ordem alfabética (não
                    se aplica a ieee/vancouver). Sem a opção, o padrão é detectado
                    e impresso.
  --autores-completos
                    "Nielsen and Chuang (2010)" casa todos os autores (padrão:
                    casa pelo último sobrenome e marca como parcial, como antes).

Idiomas: títulos de referências e de seções em vários idiomas; conectores de
autores (e, y, und, et, i, en, og, and, &); "et al.", "e col.", "y col.", "u. a.",
"e outros", "y otros" etc.; sem data (n.d., s.d., s.f., o. J., sans date, s.a.);
localizadores (p., pp., pág., S., ch., para.); partículas (van, von, de, la...) e
sufixos (Jr., Sr., II, III, Júnior, Filho, Neto).

O script faz casamentos automáticos. Tudo o que ele não resolve com segurança
vai para a seção PENDÊNCIAS, para conferência manual.
"""
import re
import sys
import unicodedata
from collections import Counter, defaultdict

PARTICULAS = {'de', 'da', 'do', 'dos', 'das', 'e', 'y', 'del', 'di', 'van', 'von', 'et', 'al',
              'la', 'le', 'du', 'ten', 'ter', 'den', 'der', 'und', 'en', 'og', 'and', 'i'}
PARTICULAS_SIGLA = {'de', 'da', 'do', 'dos', 'das', 'e', 'para', 'y', 'of', 'the', 'and'}
SUFIXOS = {'junior', 'filho', 'filha', 'neto', 'sobrinho', 'sr', 'ii', 'iii', 'iv'}
ANO_RE = r'(?:1[89]|20)\d{2}[a-z]?'
# conectores entre autores (pt, es, en, de, fr, it, nl, da/no)
CONECTORES = r'(?:e|y|and|und|et|i|en|og)'
# "et al." e equivalentes
ETAL = (r'(?:et\s+al\.?|et\s+alii|e\s+col\.?|y\s+col\.?|u\.\s?a\.?|e\s+outros|y\s+otros'
        r'|and\s+others|e\s+al\.?|e\s+colaboradores|y\s+colaboradores|u\.\s?a)')
# sem data: n.d., s.d., s.f., s.a., o. J., sans date, sem data, sin fecha, s/d
NODATE = (r'(?:[Nn]\.\s?[Dd]\.|[Ss]\.\s?[Dd]\.|[Ss]\.\s?[Ff]\.|[Ss]\.\s?[Aa]\.|o\.\s?J\.'
          r'|[Ss]ans\s+date|[Ss]ans\s+année|[Ss]em\s+data|[Ss]in\s+fecha|[Ss]/[Dd]\b'
          r'|[Oo]hne\s+Jahr|[Ww]ithout\s+date)')
# localizadores (só removidos do miolo da citação, antes de procurar ano)
LOCALIZADOR = r'(?:,?\s*(?:pp?|págs?|pág|S|ch|cap|para|sec|§)\.?\s*\d+(?:\s*[\-–]\s*\d+)?[a-z]?)'
# títulos da lista de referências (busca sem diferenciar maiúsculas)
TITULOS_REF = (r'(?:REFER[ÊE]NCIAS(?:\s+BIBLIOGR[ÁA]FICAS)?|Refer[êe]ncias(?:\s+bibliogr[áa]ficas)?'
               r'|Referencias(?:\s+bibliogr[áa]ficas)?|Bibliografia(?:\s+citada)?|Bibliograf[íi]a'
               r'|Bibliograf[íi]a\s+citada|Bibliografía|Bibliografía\s+citada|BIBLIOGRAPHY|Bibliography'
               r'|Works\s+Cited|Literatur(?:verzeichnis)?|Bibliographie|Riferimenti(?:\s+bibliografici)?'
               r'|Literatuur|Literatura\s+citada|Lista\s+de\s+refer[êe]ncias|References?|Obras\s+citadas'
               r'|Bibliographic\s+references)')
# início de anexos/apêndices (encerra a lista de referências)
TITULOS_FIM = (r'(?:AP[ÊE]NDICES?|ANEXOS?|Ap[êe]ndices?|Anexos?|Appendix|Appendices|Ap[ée]ndices?'
               r'|Apéndice|Apéndices|Anhang|Appendice|Annexe|Annexes|Annex|Bijlage|Bijlagen'
               r'|Anexo|Appendici|Anexi)')
# nome depois do sobrenome em estilo APA/Chicago: inicial ("M.", "M") ou prenome ("John")
NOME_INI = r"(?:[A-ZÀ-Ú](?:\.|\b)|[A-ZÀ-Ú][a-zà-ÿ]+(?=[\.,\s]|$))"
# sobrenome em Título (Nielsen, Dawson, Mckay, Van Dijk, Silva Júnior)
SOBRENOME_TC = (r"[A-ZÀ-Ú][\wÀ-ÿ'’\-]+(?:\s+(?:de|da|do|dos|das|del|di|van|von|la|le|du|ten|ter"
                r"|den|der)\s+[A-ZÀ-Ú][\wÀ-ÿ'’\-]+|\s+[A-ZÀ-Ú][\wÀ-ÿ'’\-]+)?")

# marcadores de sobrescrito no texto extraído (caracteres improváveis em texto comum)
AB, FB = '⟨', '⟩'

# Siglas comuns (sigla: nome normalizado). Nomes de entes tratados como autor
# (países, estados) casam por prefixo do cabeçalho: "SUÉCIA. Lei..." casa com SUECIA.
SIGLAS_EMBUTIDAS = {
    'IBGE': 'instituto brasileiro de geografia e estatistica',
    'IPEA': 'instituto de pesquisa economica aplicada',
    'BCB': 'banco central do brasil', 'BACEN': 'banco central do brasil',
    'DIEESE': 'departamento intersindical de estatistica e estudos socioeconomicos',
    'MEC': 'ministerio da educacao',
    'INEP': 'instituto nacional de estudos e pesquisas educacionais anisio teixeira',
    'CAPES': 'coordenacao de aperfeicoamento de pessoal de nivel superior',
    'CNPQ': 'conselho nacional de desenvolvimento cientifico e tecnologico',
    'OMS': 'organizacao mundial da saude', 'WHO': 'world health organization',
    'ONU': 'organizacao das nacoes unidas', 'UN': 'united nations',
    'OCDE': 'organizacao para a cooperacao e desenvolvimento economico',
    'OECD': 'organisation for economic co operation and development',
    'FMI': 'fundo monetario internacional', 'IMF': 'international monetary fund',
    'BIRD': 'banco internacional de reconstrucao e desenvolvimento',
    'IBRD': 'international bank for reconstruction and development',
    'STF': 'supremo tribunal federal', 'STJ': 'superior tribunal de justica',
    'TST': 'tribunal superior do trabalho', 'CNJ': 'conselho nacional de justica',
    'ANVISA': 'agencia nacional de vigilancia sanitaria', 'SUS': 'sistema unico de saude',
    'DATASUS': 'departamento de informatica do sus',
    'ABNT': 'associacao brasileira de normas tecnicas',
    'ISO': 'international organization for standardization',
    'IEEE': 'institute of electrical and electronics engineers',
    'ANEEL': 'agencia nacional de energia eletrica',
    'ANP': 'agencia nacional do petroleo gas natural e biocombustiveis',
    'EMBRAPA': 'empresa brasileira de pesquisa agropecuaria',
    'FIOCRUZ': 'fundacao oswaldo cruz',
    'SEBRAE': 'servico brasileiro de apoio as micro e pequenas empresas',
    'MTE': 'ministerio do trabalho e emprego', 'INSS': 'instituto nacional do seguro social',
    'CONAMA': 'conselho nacional do meio ambiente',
    'IBAMA': 'instituto brasileiro do meio ambiente e dos recursos naturais renovaveis',
    'INMET': 'instituto nacional de meteorologia',
    # acrescentadas porque aparecem neste TCC (sem entrada própria na lista de referências)
    # entes tratados como autor
    'BRASIL': 'brasil', 'SUECIA': 'suecia', 'CANADA': 'canada', 'JAPAO': 'japao',
}

NUM_INICIO = re.compile(r'^\s*(?:\[(\d{1,3})\]|(\d{1,3})\s*[.)])\s+(?=\S)(?!ed\b)')
MARC_RE = re.compile(
    re.escape(AB) + r'([^' + re.escape(FB) + r'\n]{1,30})' + re.escape(FB)
    + r'|\[(\d{1,3}(?:\s*[,–\-]\s*\d{1,3})*)\]'
    + r'|\((\d{1,3}(?:\s*[,–\-]\s*\d{1,3})*)\)')


def norm(s):
    """Minúsculas, sem acento, sem pontuação."""
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(c for c in s if not unicodedata.combining(c))
    s = s.lower().replace('’', '').replace("'", '')
    s = re.sub(r'[^a-z0-9]+', ' ', s)
    return s.strip()


def chave(sobrenome):
    """Chave de sobrenome: sem partículas, 'jr' vira 'junior', sufixos mantidos."""
    toks = [t for t in norm(sobrenome).split() if t not in PARTICULAS]
    toks = ['junior' if t == 'jr' else t for t in toks]
    return ' '.join(toks)


def base(ch):
    """Chave sem sufixo (Silva Júnior -> silva)."""
    toks = ch.split()
    while len(toks) > 1 and toks[-1] in SUFIXOS:
        toks = toks[:-1]
    return ' '.join(toks)


# ---------------------------------------------------------------- leitura

def carregar_texto(bruto):
    """Texto com quebras de página (\\f) -> lista de (pagina_pdf, pagina_impressa, texto)."""
    paginas = bruto.split('\f')
    sem_quebra = len(paginas) == 1
    linhas = []
    for i, pag in enumerate(paginas, start=1):
        pl = pag.split('\n')
        impressa = None
        # o número impresso sai no início ou no fim do bloco da página (depende do extrator)
        nao_vazias = [j for j, l in enumerate(pl) if l.strip()]
        for j in (nao_vazias[:1] + nao_vazias[-1:]):
            if re.fullmatch(r'\d{1,4}', pl[j].strip()):
                impressa = pl[j].strip()
                pl = pl[:j] + pl[j + 1:]
                break
        pdf = 'n/d' if sem_quebra else i
        for l in pl:
            linhas.append((pdf, impressa, l.rstrip()))
    return linhas


def carregar(caminho):
    """Entrada .txt (saída do pdftotext)."""
    with open(caminho, encoding='utf-8', errors='replace') as f:
        return carregar_texto(f.read())


def _linha_pdf(ws, dom):
    """Monta uma linha: sobrescritos entre marcadores, espaços pela distância entre palavras."""
    ws = sorted(ws, key=lambda w: w['x0'])
    out, prev = '', None
    for w in ws:
        sup = w.get('_sup', False)
        if prev is None:
            out = (AB + w['text'] + FB) if sup else w['text']
        else:
            gap = w['x0'] - prev['x1']
            if sup and prev.get('_sup') and gap < 0.5 * dom:
                out = out[:-1] + w['text'] + FB
            elif sup:
                out += ('' if gap < 0.3 * dom else ' ') + AB + w['text'] + FB
            else:
                out += ('' if gap < 0.15 * dom else ' ') + w['text']
        prev = w
    return out


def _pagina_pdf(page, num):
    """Texto de uma página com sobrescritos marcados, e notas de rodapé da página."""
    words = page.extract_words(extra_attrs=['size'], keep_blank_chars=False)
    if not words:
        return '', []
    W, H = float(page.width), float(page.height)
    cont = Counter()
    for w in words:
        cont[round(w['size'], 1)] += len(w['text'])
    dom = cont.most_common(1)[0][0]
    # régua horizontal na metade inferior separa o pé da página (notas de rodapé)
    reguas = [l['top'] for l in list(page.lines) + list(page.rects)
              if (l['x1'] - l['x0']) > 0.1 * W and (l['bottom'] - l['top']) < 2 and l['top'] > 0.5 * H]
    zona = min(reguas) if reguas else None

    def na_zona(w):
        if zona is not None:
            return w['top'] >= zona - 1
        return w['top'] > 0.8 * H and w['size'] < 0.9 * dom

    def sobrescrito(w):
        if w['size'] >= 0.85 * dom or not re.fullmatch(r'[\d,\-–−]+', w['text']):
            return False
        if na_zona(w):
            return False
        vizinhos = [m for m in words if m is not w and m['size'] >= 0.85 * dom
                    and m['x1'] <= w['x0'] + 1 and w['x0'] - m['x1'] < 2 * dom
                    and abs(m['bottom'] - w['bottom']) < dom]
        if not vizinhos:
            return w['size'] < 0.7 * dom
        prev = max(vizinhos, key=lambda m: m['x1'])
        return w['bottom'] < prev['bottom'] - 0.1 * dom

    corpo, zona_ws = [], []
    for w in words:
        if na_zona(w):
            zona_ws.append(w)
            continue
        w['_sup'] = sobrescrito(w)
        corpo.append(w)

    def agrupar(ws):
        """Agrupa palavras em linhas pela linha de base (ordem de cima para baixo)."""
        ws = sorted(ws, key=lambda w: w['bottom'])
        grupos, ref = [], None
        for w in ws:
            if grupos and abs(w['bottom'] - ref) <= 0.6 * dom:
                grupos[-1].append(w)
            else:
                grupos.append([w])
                ref = w['bottom']
        return grupos

    grupos = agrupar(corpo)
    bases = [g[0]['bottom'] for g in grupos]
    passo = sorted(b - a for a, b in zip(bases, bases[1:]))
    passo = passo[len(passo) // 2] if passo else dom * 1.5
    linhas_txt = []
    for k, g in enumerate(grupos):
        # espaço maior que a entrelinha típica = parágrafo novo (o extrator não põe linha em branco)
        if k and bases[k] - bases[k - 1] > 1.3 * passo:
            linhas_txt.append('')
        linhas_txt.append(_linha_pdf(g, dom))
    notas = []
    pe = []
    for g in agrupar(zona_ws):
        t = _linha_pdf(g, dom).replace(AB, '').replace(FB, '').strip()
        pe.append(t)
        m = re.match(r'^(\d{1,3})\s*(.*)$', t)
        if m and len(m.group(2)) > 0:
            notas.append({'num': int(m.group(1)), 'pag': num, 'texto': m.group(2)})
        elif notas:
            notas[-1]['texto'] += ' ' + t
    # o texto do pé da página também vai para o corpo (citações em notas contam)
    return '\n'.join(linhas_txt + ([''] + pe if pe else [])), notas


def carregar_pdf(caminho):
    """PDF lido direto com pdfplumber. Devolve (linhas, notas de rodapé)."""
    import pdfplumber
    partes, notas = [], []
    with pdfplumber.open(caminho) as pdf:
        for i, page in enumerate(pdf.pages, start=1):
            txt, nps = _pagina_pdf(page, i)
            partes.append(txt)
            notas.extend(nps)
    return carregar_texto('\f'.join(partes)), notas


def _notas_docx(doc):
    """id -> texto das notas de rodapé (word/footnotes.xml)."""
    from docx.oxml.ns import qn
    from docx.opc.constants import RELATIONSHIP_TYPE as RT
    from lxml import etree
    partes = [rel.target_part for rel in doc.part.rels.values() if rel.reltype == RT.FOOTNOTES]
    if not partes:
        return {}
    raiz = etree.fromstring(partes[0].blob)
    res = {}
    for fn in raiz.iter(qn('w:footnote')):
        i = fn.get(qn('w:id'))
        if i in ('-1', '0') or fn.get(qn('w:type')) in ('separator', 'continuationSeparator'):
            continue
        res[i] = ''.join(t.text or '' for t in fn.iter(qn('w:t'))).strip()
    return res


def carregar_docx(caminho):
    """DOCX lido direto com python-docx. Devolve (linhas, notas de rodapé).

    Limite: só parágrafos do corpo (não tabelas, cabeçalhos nem caixas de texto).
    Notas de rodapé entram logo após o parágrafo que as chama, com rótulo "nota N".
    Itens de lista automática (numPr) na seção de referências ganham número.
    """
    from docx import Document
    from docx.oxml.ns import qn
    doc = Document(caminho)
    textos_nota = _notas_docx(doc)
    linhas, notas = [], []
    em_refs, auto, n_nota = False, 0, 0
    for p in doc.paragraphs:
        segs, ids_nota = [], []
        for r in p.runs:
            for fr in r._r.findall(qn('w:footnoteReference')):
                ids_nota.append(fr.get(qn('w:id')))
            t = r.text
            sup = bool(t.strip()) and r.font.superscript is True and re.fullmatch(r'[\d,\-–−\s]+', t) is not None
            segs.append((t, sup))
        texto, acc = '', None
        for t, sup in segs:
            if sup:
                acc = (acc or '') + t.strip()
            else:
                if acc is not None:
                    texto += AB + acc + FB
                    acc = None
                texto += t
        if acc is not None:
            texto += AB + acc + FB
        if e_titulo_refs(texto):
            em_refs, auto = True, 0
        elif (em_refs and texto.strip() and p._p.pPr is not None and p._p.pPr.numPr is not None
              and not re.match(r'\s*[\[(]?\d', texto)):
            auto += 1
            texto = f'{auto}. ' + texto.strip()
        linhas.append(('n/d', None, texto.rstrip()))
        for i in ids_nota:
            n_nota += 1
            tn = textos_nota.get(i, '')
            notas.append({'num': n_nota, 'pag': 'n/d', 'texto': tn})
            linhas.append((f'nota {n_nota}', None, tn))
    return linhas, notas


# ---------------------------------------------------------------- referências

def e_titulo_refs(t):
    """Linha que é só o título da lista de referências, com número de seção opcional
    ("IX. Bibliografía:", "6 REFERENCES"). Sem diferenciar maiúsculas."""
    return bool(re.fullmatch(r'\s*(?:[IVXLC]+\.|\d{1,2}\.?)?\s*' + TITULOS_REF + r'\s*[:.]?\s*', t, flags=re.I))


def e_cabecalho_corrente(t):
    """Cabeçalho de página com o título da seção e o número da página ("References   65")."""
    return bool(re.fullmatch(r'\s*(?:\d{1,4}\s+)?' + TITULOS_REF + r'(?:\s+\d{1,4})?\s*', t, flags=re.I))


def achar_refs(linhas):
    """Índices (inicio, fim) do bloco de referências. Usa o último cabeçalho."""
    # cabeçalhos de página repetem o título ("References" em cada página): usa o primeiro
    # título seguido de uma entrada de referência (sobrenome em caixa alta ou Título + inicial)
    ini = None
    for i, (_, _, t) in enumerate(linhas):
        if not e_titulo_refs(t):
            continue
        prox = next((x[2].strip() for x in linhas[i + 1:i + 6] if x[2].strip()), '')
        if cabeca_caixa_alta(prox) or re.match(r'^\s*(?:\[\d+\]|\d+\.)\s', prox):
            ini = i
            break
    if ini is None:
        for i, (_, _, t) in enumerate(linhas):
            if e_titulo_refs(t):
                ini = i
    if ini is None:
        return None, None
    fim = len(linhas)
    for j in range(ini + 1, len(linhas)):
        if re.match(r'\s*' + TITULOS_FIM + r'\b', linhas[j][2]):
            fim = j
            break
    return ini, fim


def _caixa_alta(trecho):
    """Todas as letras do trecho em maiúscula (funciona com Ü, Ç, Ã etc.)."""
    letras = [c for c in trecho if c.isalpha()]
    return bool(letras) and all(c.isupper() for c in letras)


def cabeca_caixa_alta(s):
    """Linha que começa com sobrenome/entidade em caixa alta, ou com '_____' (autor repetido).
    Também aceita sobrenome em Título seguido de inicial ("Nielsen, M. A.", estilo APA)."""
    if s.startswith('_'):
        return True
    m = re.match(r"^([^\s,;.]+)", s)
    if bool(m) and len(m.group(1)) >= 2 and _caixa_alta(m.group(1)):
        return True
    return bool(re.match(r"^" + SOBRENOME_TC + r",\s+" + NOME_INI, s))


# início forte de entrada APA: "Sobrenome, I." ou "Entidade. (ano)"
INICIO_FORTE = re.compile(r"^" + SOBRENOME_TC + r",\s+[A-ZÀ-Ú]\.")
INICIO_ENTIDADE = re.compile(r"^[A-ZÀ-Ú][^.,\n]{1,80}?\.\s+\((?:(?:1[89]|20)\d{2}[a-z]?|n\.\s?d\.)\)")


def pessoa_head(head):
    """Autor pessoa: 'SOBRENOME, Nome' (caixa alta) ou 'Sobrenome, N. N.' / 'Sobrenome, Nome.' (APA, Chicago)."""
    m = re.match(r"^([^,;]{1,60}),\s", head)
    if bool(m) and _caixa_alta(m.group(1)):
        return True
    return bool(re.match(r"^" + SOBRENOME_TC + r",\s+" + NOME_INI, head))


def autores_de(head):
    """Sobrenomes de todos os autores de um cabeçalho de pessoas (sem a data).

    Separa por ';', por '&' / 'and' / 'y' / 'und' / 'et' etc. e por ', ' quando o trecho
    seguinte começa com 'Sobrenome, I.' (ex.: 'Smith, J., Jones, K., & Lee, M.').
    """
    h = re.sub(r'\s*\(\s*(?:\d{4}[a-z]?|' + NODATE + r')\s*\)', '', head)
    h = re.sub(r',?\s*(?:&|\b' + CONECTORES + r'\b)\s+(?=[A-ZÀ-Ú])', '; ', h)
    out = []
    for piece in [p.strip() for p in h.split(';') if p.strip()]:
        for sub in re.split(r',\s+(?=' + SOBRENOME_TC + r',\s+' + NOME_INI + r')', piece):
            sobrenome = sub.split(',')[0].strip()
            if sobrenome:
                out.append(sobrenome)
    return out


def corte_head(t):
    """Posição do fim do cabeçalho: ponto seguido de palavra em Título (ex.: 'Nome. Título...')."""
    for m in re.finditer(r'\.\s+', t):
        prox = t[m.end():m.end() + 2]
        if len(prox) == 2 and prox[0].isupper() and (prox[1].islower() or prox[1] == ' '):
            return m.start()
    return None


def paragrafos_refs(linhas, ini, fim):
    """Agrupa as linhas das referências em blocos separados por linha em branco.

    Uma linha que começa com número ("1.", "[1]") abre entrada nova e guarda o número.
    """
    blocos = []
    atual = None
    anterior = ''
    for pdf, imp, t in linhas[ini + 1:fim]:
        s = t.strip()
        if not s or e_cabecalho_corrente(s):
            atual = None
            anterior = ''
            continue
        m_num = NUM_INICIO.match(s)
        if m_num:
            atual = {'texto': s[m_num.end():], 'pag': pdf, 'imp': imp,
                     'num': int(m_num.group(1) or m_num.group(2))}
            blocos.append(atual)
            anterior = s
            continue
        # sem linha em branco entre entradas: nova entrada se a linha anterior fecha com
        # ponto/URL/ano e esta começa com sobrenome em caixa alta
        # lista de autores que continua em outra linha ("..., . . ." ou "...,") não abre entrada
        lista_continua = bool(re.search(r'(?:\.\s*\.\s*\.|…|,|\(|\s&)$', anterior))
        novo_sem_branco = (atual is not None and cabeca_caixa_alta(s) and not lista_continua
                           and (re.search(r'[\.\>\)\d\-–]$', anterior) or INICIO_FORTE.match(s)))
        novo_sem_branco = novo_sem_branco or (atual is not None and bool(INICIO_ENTIDADE.match(s))
                                              and not re.search(r'[,(]$', anterior))
        if atual is None or novo_sem_branco:
            inicio = novo_sem_branco or bool(INICIO_ENTIDADE.match(s) or INICIO_FORTE.match(s))
            atual = {'texto': s, 'pag': pdf, 'imp': imp, 'inicio': inicio}
            blocos.append(atual)
        else:
            atual['texto'] += ' ' + s
        anterior = s
    return blocos


def montar_entradas(blocos):
    """Une blocos que são continuação (não começam com sobrenome em caixa alta)."""
    entradas = []
    for b in blocos:
        t = b['texto']
        inicia = b.get('inicio') or cabeca_caixa_alta(t)
        if entradas and not inicia and b.get('num') is None:
            entradas[-1]['texto'] += ' ' + t
            continue
        entradas.append(dict(b))
    return entradas


PERFIL = 'automático'
# padrão: "Nome e Nome (ano)" é casado pelo último sobrenome (parcial, para conferir),
# como antes. Com --autores-completos, todos os autores do nome narrativo são casados.
AUTORES_COMPLETOS = False
PERFIS = {
    # perfil: (sobrenome em caixa alta, ano entre parênteses, ordem alfabética)
    'abnt': (True, False, True), 'iso690': (True, False, True),
    'apa': (False, True, True), 'harvard': (False, False, True),
    'chicago': (False, False, True), 'mla': (False, False, True),
    'ieee': (False, False, False), 'vancouver': (False, False, False),
}
PERFIL_EXIGE_CAIXA_ALTA = False
PERFIL_ANO_PARENTESES = False
PERFIL_ORDEM = True


def definir_perfil(nome):
    """Ajusta as expectativas conforme o perfil. None mantém o automático."""
    global PERFIL, PERFIL_EXIGE_CAIXA_ALTA, PERFIL_ANO_PARENTESES, PERFIL_ORDEM
    if nome is None:
        return
    caixa, par, ordem = PERFIS[nome]
    PERFIL, PERFIL_EXIGE_CAIXA_ALTA, PERFIL_ANO_PARENTESES, PERFIL_ORDEM = nome, caixa, par, ordem


def analisar_entrada(e, anterior_head):
    t = e['texto']
    e['alertas'] = []
    m = re.match(r'^(_{3,})\.?\s*', t)
    if m:
        head = anterior_head or ''
        e['heranca'] = True
    else:
        corte = corte_head(t)
        # cabeçalho termina antes do ano entre parênteses: "Microsoft Research. (2016). Título"
        m_ano = re.search(r'\.?\s*\(\s*(?:(?:1[89]|20)\d{2}[a-z]?|' + NODATE + r')\s*\)', t)
        if m_ano and (corte is None or m_ano.start() < corte):
            corte = m_ano.start()
        head = t[:corte] if corte is not None else t
        head = head.strip().rstrip('.').strip()
        e['heranca'] = False
    e['head'] = head
    e['pessoa'] = pessoa_head(head)
    e['ano_par'] = False
    e['sem_data'] = False
    if e['pessoa']:
        e['chaves'] = [chave(a) for a in autores_de(head)] or [chave(head)]
        e['sigla'] = None
    else:
        e['chaves'] = [chave(head)]
        sig = re.match(r'^([A-Z0-9]{2,8})\s[-–]\s', head)
        e['sigla'] = chave(sig.group(1)) if sig else None
        if e['sigla']:
            e['chaves'].append(e['sigla'])
        if not cabeca_caixa_alta(head) and not e['heranca'] and PERFIL_EXIGE_CAIXA_ALTA:
            e['alertas'].append('nome do autor fora de caixa alta (exigida pelo perfil ' + PERFIL + ')')
    # ano entre parênteses (APA, Harvard, Chicago variantes) tem prioridade: evita pegar ano do título
    mp = re.search(r'\(\s*((?:1[89]|20)\d{2}[a-z]?)\s*\)', t)
    mnd = re.search(r'[\(\[]\s*' + NODATE + r'\s*[\)\]]', t)
    if mp:
        e['ano'], e['ano_par'] = mp.group(1), True
    elif mnd:
        e['ano'], e['sem_data'] = None, True
    else:
        # ano: última ocorrência após retirar URL, "Disponível em" e "Acesso em"
        # primeiro o bloco "Disponível em: ... " inteiro (a URL pode estar quebrada em linhas), depois URLs soltas
        s = re.sub(r'Dispon[ií]vel em:?.*?(?=Acesso em|$)', ' ', t, flags=re.I)
        s = re.sub(r'Acesso em:?.*$', ' ', s, flags=re.I)
        s = re.sub(r'<?https?://\S+>?', ' ', s)
        anos = re.findall(r'(?<!\d)((?:1[89]|20)\d{2})([a-z])?(?!\d)', s)
        e['ano'] = (anos[-1][0] + anos[-1][1]) if anos else None
        e['sem_data'] = bool(re.search(r'(?<!\w)' + NODATE + r'(?!\w)', t))
    return e


def checar_formato(e):
    t = e['texto']
    if not e['ano'] and not e.get('sem_data'):
        e['alertas'].append('ano não identificado')
    if PERFIL_ANO_PARENTESES and e['ano'] and not e.get('ano_par') and not e.get('sem_data'):
        e['alertas'].append('ano fora dos parênteses (perfil ' + PERFIL + ' espera "(ano)")')
    if 'Disponível em' in t and 'Acesso em' not in t:
        e['alertas'].append('documento online sem "Acesso em" (conferir se há data de publicação)')
    if 'Acesso em' in t and 'Disponível em' not in t:
        e['alertas'].append('"Acesso em" sem "Disponível em"')
    if not re.search(r'[\.\>\)\d/]\s*$', t):
        e['alertas'].append('entrada não termina em ponto ou URL')
    return e


# ---------------------------------------------------------------- siglas e nomes

def iniciais(head):
    """Iniciais das palavras significativas: 'BANCO INTERNACIONAL DE ...' -> 'bird'."""
    toks = [t for t in norm(head).split() if t not in PARTICULAS_SIGLA]
    return ''.join(t[0] for t in toks[:8])


def dicionario_siglas(texto_corpo, refs):
    """Sigla -> nomes e origem. Origens: lista de referências, texto do TCC, embutida."""
    dic = {}

    def add(sig, nome, origem):
        k = chave(sig)
        if not k:
            return
        d = dic.setdefault(k, {'nomes': [], 'origens': []})
        nn = norm(nome)
        if nn and nn not in d['nomes']:
            d['nomes'].append(nn)
        if origem not in d['origens']:
            d['origens'].append(origem)

    # (a) lista de referências: "SIGLA - Nome" e "Nome (SIGLA)"
    for r in refs:
        head = r['head']
        m = re.match(r'^([A-Z0-9]{2,8})\s[-–]\s+(.+)$', head)
        if m:
            add(m.group(1), m.group(2), 'lista de referências')
        m = re.match(r'^(.*?)\s*\(([A-Z][A-Z0-9]{1,9})\)\s*$', head)
        if m:
            add(m.group(2), m.group(1), 'lista de referências')
    # (b) texto do TCC: "Nome por Extenso (SIGLA)" e "SIGLA (Nome por Extenso)"
    for m in re.finditer(r'\(([A-Z][A-Z0-9]{1,9})\)', texto_corpo):
        antes = texto_corpo[max(0, m.start() - 250):m.start()].split()
        coletadas = []
        for tok in reversed(antes[-12:]):
            limpo = tok.strip(',;:.')
            if limpo[:1].isupper() or limpo.lower() in PARTICULAS_SIGLA:
                coletadas.insert(0, limpo)
            else:
                break
        while coletadas and coletadas[0].lower() in PARTICULAS_SIGLA:
            coletadas.pop(0)
        if len(coletadas) >= 2:
            add(m.group(1), ' '.join(coletadas), 'texto do TCC: nome (SIGLA)')
    for m in re.finditer(r'\b([A-Z][A-Z0-9]{1,9})\s*\(([A-ZÀ-Ú][^()\n]{5,120})\)', texto_corpo):
        nome = m.group(2)
        if len(nome.split()) >= 2:
            add(m.group(1), nome, 'texto do TCC: SIGLA (nome)')
    # (c) lista embutida
    for sig, nome in SIGLAS_EMBUTIDAS.items():
        add(sig, nome, 'embutida')
    return dic


def chaves_extras(ref, dic):
    """Chaves de casamento além do sobrenome: {chave: origem}."""
    extras = {}
    head = ref['head']
    hn = norm(head)
    for m in re.finditer(r'\(([A-Z][A-Z0-9]{1,9})\)', head):
        extras.setdefault(chave(m.group(1)), 'sigla no cabeçalho')
    if not ref['pessoa']:
        ini = iniciais(head)
        if len(ini) >= 2:
            extras.setdefault(chave(ini), 'iniciais do nome')
    for k, info in dic.items():
        for nn in info['nomes']:
            if nn and (hn == nn or hn.startswith(nn + ' ')):
                origem = [o for o in info['origens'] if o != 'lista de referências'] or info['origens']
                rotulo = {'embutida': 'lista embutida de siglas'}.get(origem[0], origem[0])
                extras.setdefault(k, 'nome do cabeçalho ~ ' + rotulo)
                break
    return extras


# ---------------------------------------------------------------- citações autor-data

PAR = re.compile(r'\(([^()]{3,400})\)')
_NOME_NAR = (r"((?:[A-ZÀ-Ú][\wÀ-ÿ'’\-]+)(?:\s+(?:[A-ZÀ-Ú][\wÀ-ÿ'’\-]+|de|da|do|dos|das|e|y|and"
             r"|und|i|en|og|van|von|del|di|la|le|du|ten|ter|den|der))*)")
# "Nielsen and Chuang (2010)", "Dawson et al. (2005)", "Cunningham y Delany (2007)"
NAR = re.compile(
    _NOME_NAR + r"(?:\s+" + ETAL + r")?\s*\(\s*(" + ANO_RE + r"|" + NODATE + r")(?:\b|(?!\w))(?!\s*[–\-]\s*\d)"
)
# palavras que antecedem um ano sem ser autor ("Serie (1971–2013)", "Tabla (2010)")
NAO_AUTOR = {'serie', 'series', 'tabla', 'cuadro', 'figura', 'grafico', 'gráfico', 'fuente', 'año', 'anio',
             'periodo', 'período', 'table', 'figure', 'source', 'tabela', 'quadro', 'figura', 'fonte',
             'tabelle', 'abbildung', 'tableau', 'figure', 'data', 'dados', 'datos', 'anexo', 'apéndice',
             'apendice', 'trimestre', 'semestre', 'desde', 'hasta', 'entre', 'between', 'from', 'since'}
# "Eichengreen, B., & Hausmann, R. (1999)": sobrenome com iniciais, narrativa
_NOME_INI = r"[A-ZÀ-Ú][\wÀ-ÿ'’\-]+"
NAR_INI = re.compile(
    r"((?:" + _NOME_INI + r")(?:\s+(?:[A-ZÀ-Ú][\wÀ-ÿ'’\-]+|de|da|do|van|von|del|la|le|du))?)"
    r",\s*(?:[A-ZÀ-Ú]\.\s?-?)+"
    r"((?:\s*,\s*" + _NOME_INI + r",\s*(?:[A-ZÀ-Ú]\.\s?-?)+)*)"
    r"(?:\s*,?\s*(?:&|" + CONECTORES + r")\s+" + _NOME_INI + r",\s*(?:[A-ZÀ-Ú]\.\s?)+)?"
    r",?\s*\(\s*(" + ANO_RE + r"|" + NODATE + r")(?:\b|(?!\w))(?!\s*[–\-]\s*\d)"
)
# "Smith, J., & Jones, K. (2001)" no caso multi-autor, NAR_INI cobre


def sem_marcadores(t):
    """Tira os marcadores de sobrescrito (ex.: marca de nota entre 'Ipea' e '(2013)')."""
    return re.sub(re.escape(AB) + '[^' + re.escape(FB) + r'\n]*' + re.escape(FB), '', t)


def _limpar_autor(a):
    """Sobrenome de uma parte do autor na citação: tira et al., iniciais e sufixos de nota."""
    a = re.sub(r'(?<!\w)' + ETAL + r'\.?', '', a, flags=re.I)
    a = re.sub(r'^\s*(?:cf\.|ver|veja|v\.)\s*', '', a.strip(), flags=re.I)
    a = re.sub(r'^(?:\s*[A-ZÀ-Ú]\.\s*-?)+', '', a.strip())  # iniciais antes do sobrenome
    return a.split(',')[0].strip()


def _parece_autor(aut):
    """Autor plausível: palavras com inicial maiúscula, partículas, conectores ou iniciais.
    Descarta trechos de texto entre parênteses ("En dólares constantes del 2000")."""
    conectores = {'e', 'y', 'and', 'und', 'et', 'i', 'en', 'og', '&', 'al', 'col', 'outros', 'otros'}
    for tok in re.split(r'[\s,;]+', aut.strip()):
        if not tok or tok.lower().rstrip('.') in conectores or tok.lower() in PARTICULAS:
            continue
        if not (tok[0].isupper() or tok[0] in '(\'’-' or re.fullmatch(r'[A-ZÀ-Ú]\.?', tok)):
            return False
    return True


def _autores_citacao(aut):
    """Partes de 'A e B', 'A & B', 'A, B y C' (sobrenomes, sem et al.)."""
    aut = re.sub(r'(?<!\w)' + ETAL + r'\.?', '', aut, flags=re.I)
    partes = re.split(r'\s*&\s*|\s+' + CONECTORES + r'\s+|\s*;\s*', aut)
    return [x for x in (_limpar_autor(p) for p in partes) if x]


def citacoes_do_corpo(linhas, ini, fim):
    """Extrai citações autor-data (parentéticas e narrativas) por página."""
    paginas = defaultdict(lambda: {'imp': None, 'txt': []})
    for pdf, imp, t in (linhas[:ini] + linhas[fim:]) if ini is not None else linhas:
        paginas[pdf]['imp'] = imp
        paginas[pdf]['txt'].append(sem_marcadores(t).strip())
    achados = []
    sem_ano = []
    for pdf, info in paginas.items():
        txt = ' '.join(x for x in info['txt'] if x)
        txt = re.sub(r'\s+', ' ', txt)
        imp = info['imp']
        for m in PAR.finditer(txt):
            conteudo = re.sub(LOCALIZADOR, '', m.group(1))
            tem_nodate = bool(re.search(r'(?<!\w)' + NODATE + r'(?!\w)', conteudo))
            if not re.search(r'(?<!\d)' + ANO_RE + r'(?!\d)', conteudo) and not tem_nodate:
                if re.search(r'\?\?', conteudo) and re.match(r'\s*[A-ZÀ-Ú]', conteudo):
                    sem_ano.append({'pag': pdf, 'imp': imp, 'trecho': m.group(0)[:70]})
                continue
            # ";" separa obras, mas também separa autores ("DAGNINO; JOHANSEN, 2017"):
            # segmento sem ano é acumulado e vai junto com o próximo segmento que tem ano
            pendentes = []
            for seg in conteudo.split(';'):
                ms = re.match(r'^\s*(?P<aut>[^\d()]+?)\s*,?\s*(?P<ano>' + ANO_RE + r'\b|' + NODATE + r'(?!\w))', seg)
                if not ms:
                    if re.fullmatch(r'\s*[^\d()]+\s*', seg):
                        pendentes.append(seg.strip())
                    else:
                        pendentes = []
                    continue
                aut = ' e '.join(pendentes + [ms.group('aut')]) if pendentes else ms.group('aut')
                pendentes = []
                if 'apud' in aut:
                    aut = aut.split('apud')[-1]
                aut = re.sub(r'^\s*(cf\.|ver|veja|v\.)\s*', '', aut.strip(), flags=re.I)
                if len(aut.split()) > 8 or not _parece_autor(aut):
                    continue
                cands = [c for c in (chave(a) for a in _autores_citacao(aut)) if c]
                if not cands:
                    continue
                # "Smith, 2001a, 2001b": cada ano vira uma citação do mesmo autor
                anos = [ms.group('ano')] + re.findall(r',\s*(' + ANO_RE + r')\b', seg[ms.end():])
                for ano in anos:
                    sem = not re.match(r'(?:1[89]|20)\d{2}', ano)
                    achados.append({'pag': pdf, 'imp': imp, 'trecho': m.group(0)[:70],
                                    'cands': cands[:1] if len(cands) == 1 else cands,
                                    'ano': None if sem else ano, 'tipo': 'autor-data',
                                    'multi': len(cands) > 1})
        for m in NAR.finditer(txt):
            nome = m.group(1)
            toks = nome.split()
            if toks[0].lower() in NAO_AUTOR or re.fullmatch(r'[IVXLCDM]+', nome):
                continue
            partes = [p for p in re.split(r'\s+' + CONECTORES + r'\s+', nome) if p.strip()]
            if len(partes) > 1 and AUTORES_COMPLETOS:
                cands = [chave(p) for p in partes]
                cands += [chave(p.split()[-1]) for p in partes]
                multi = True
            else:
                cands = [chave(nome)]
                ultimo = chave(toks[-1])
                if ultimo and ultimo not in cands:
                    cands.append(ultimo)
                multi = False
            cands = [c for c in dict.fromkeys(cands) if c]
            if not cands:
                continue
            ano = m.group(2)
            achados.append({'pag': pdf, 'imp': imp, 'trecho': m.group(0)[-60:],
                            'cands': cands, 'ano': ano if re.match(r'(?:1[89]|20)\d{2}', ano) else None,
                            'tipo': 'narrativa', 'multi': multi})
        for m in NAR_INI.finditer(txt):
            trecho = m.group(0)
            sobrenomes = re.findall(r"(?:^|,|&|\s)\s*(" + _NOME_INI + r")(?=,\s*(?:[A-ZÀ-Ú]\.\s?-?)+)", trecho)
            ultimo = re.search(r"(?:&|" + CONECTORES + r")\s+(" + _NOME_INI + r")", trecho)
            if ultimo:
                sobrenomes.append(ultimo.group(1))
            cands = [c for c in dict.fromkeys(chave(x) for x in [m.group(1)] + sobrenomes[1:]) if c]
            if not cands:
                continue
            ano = m.group(m.lastindex)
            achados.append({'pag': pdf, 'imp': imp, 'trecho': trecho[-60:], 'cands': cands,
                            'ano': ano if re.match(r'(?:1[89]|20)\d{2}', ano) else None,
                            'tipo': 'narrativa', 'multi': len(cands) > 1})
    return achados, sem_ano


# ---------------------------------------------------------------- casamento

def indexar(refs):
    idx = defaultdict(list)
    for r in refs:
        for ch in r['chaves']:
            idx[base(ch)].append(r)
    return idx


def indexar_com_siglas(refs):
    """Índice com as chaves extras (sigla, iniciais, nome). Usado só para órfãs."""
    idx = defaultdict(list)
    for r in refs:
        chs = set(base(c) for c in r['chaves']) | set(base(k) for k in r.get('extras', {}))
        for k in chs:
            idx[k].append(r)
    return idx


def casar(c, idx):
    """Devolve ('ok'|'parcial'|'ambigua'|'ano'|'orfa', refs, detalhe)."""
    for k, cand in enumerate(c['cands']):
        achados = idx.get(base(cand), [])
        if not achados:
            continue
        por_ano = [r for r in achados if r['ano'] == c['ano']]
        if len(set(r['n'] for r in por_ano)) == 1:
            parcial = k > 0 and c['tipo'] == 'narrativa' and not c.get('multi')
            return ('parcial' if parcial else 'ok', por_ano, '')
        if len(set(r['n'] for r in por_ano)) > 1:
            return ('ambigua', por_ano, 'mais de uma referência com o mesmo autor e ano')
        anos = sorted(set(r['ano'] or 'sem ano' for r in achados))
        return ('ano', achados, 'autor existe, ano não confere; referência tem ' + ', '.join(anos))
    return ('orfa', [], '')


# ---------------------------------------------------------------- citações numéricas

def numeros_de_marcador(tok):
    """'1-3' -> [1, 2, 3]; '1,6' -> [1, 6]. Devolve (lista, erro)."""
    nums, erro = [], None
    for parte in re.split(r'\s*,\s*', tok.strip()):
        parte = parte.strip()
        if not parte:
            continue
        m = re.fullmatch(r'(\d{1,3})\s*[–\-−]\s*(\d{1,3})', parte)
        if m:
            a, b = int(m.group(1)), int(m.group(2))
            if a > b:
                erro = 'intervalo invertido'
            elif b - a > 50:
                erro = 'intervalo muito longo'
            else:
                nums.extend(range(a, b + 1))
        elif re.fullmatch(r'\d{1,3}', parte):
            nums.append(int(parte))
        else:
            erro = 'trecho não numérico'
    return nums, erro


def marcadores_numericos(linhas, ini, fim):
    """Marcadores numéricos do corpo (sem referências), na ordem do texto."""
    corpo = linhas[:ini] + linhas[fim:] if ini is not None else linhas
    out = []
    for pdf, imp, t in corpo:
        for m in MARC_RE.finditer(t):
            if m.group(1) is not None:
                tipo, tok = 'sobrescrito', m.group(1)
            elif m.group(2) is not None:
                tipo, tok = 'colchetes', m.group(2)
            else:
                tipo, tok = 'parênteses', m.group(3)
            nums, erro = numeros_de_marcador(tok)
            ctx = t[max(0, m.start() - 45):m.start()].replace(AB, '').replace(FB, '').strip()
            out.append({'pag': pdf, 'imp': imp, 'tok': tok.strip(), 'nums': nums,
                        'erro': erro, 'tipo': tipo, 'ctx': ctx[-45:]})
    return out


def verificar_numerico(marcs, refs, notas, origem):
    """Casa números citados com a lista numerada e checa ordem de primeira aparição."""
    refs_num = defaultdict(list)
    sem_num = []
    for e in refs:
        if e.get('num') is None:
            sem_num.append(e)
        else:
            refs_num[e['num']].append(e)
    duplicadas = sorted(k for k, v in refs_num.items() if len(v) > 1)
    sequencia = [(n, i) for i, m in enumerate(marcs) for n in m['nums']]
    vistos, maior, fora = set(), 0, []
    for n, i in sequencia:
        if n in vistos:
            continue
        if n != maior + 1:
            fora.append((n, maior + 1, marcs[i]))
        vistos.add(n)
        maior = max(maior, n)
    orfas = [(n, [m for m in marcs if n in m['nums']]) for n in sorted(vistos) if n not in refs_num]
    nunca = sorted(n for n in refs_num if n not in vistos)
    # marcador de sobrescrito (PDF) cujo número é de nota de rodapé na mesma página
    suspeitos = []
    if origem == 'pdf':
        for m in marcs:
            if m['tipo'] != 'sobrescrito':
                continue
            for nt in notas:
                if nt['pag'] == m['pag'] and nt['num'] in m['nums']:
                    suspeitos.append((m, nt['num']))
                    break
    erros = [m for m in marcs if m['erro']]
    return {'refs_num': refs_num, 'sem_num': sem_num, 'duplicadas': duplicadas,
            'vistos': vistos, 'fora': fora, 'orfas': orfas, 'nunca': nunca,
            'suspeitos': suspeitos, 'erros': erros}


# ---------------------------------------------------------------- relatório

def rotulo_pagina(pdf, imp):
    if pdf == 'n/d':
        return 'p. n/d'
    if isinstance(pdf, str) and pdf.startswith('nota'):
        return 'nota de rodapé ' + pdf.split()[-1]
    if imp and imp != str(pdf):
        return f'p. {pdf} (impressa {imp})'
    return f'p. {pdf}'


def detectar_padrao(refs, modo_num):
    """Padrão de referências pelo formato das entradas (heurística, impressa no relatório)."""
    if modo_num:
        return 'numérico (IEEE, Vancouver ou ISO 690 numérico)'
    n = len(refs)
    if not n:
        return 'não identificado'
    par = sum(1 for e in refs if e.get('ano_par'))
    caixa = sum(1 for e in refs if e['pessoa'] and _caixa_alta(re.split(r'[\s,]', e['head'])[0]))
    if par >= 0.6 * n:
        return 'APA (ano entre parênteses)'
    if caixa >= 0.6 * n:
        return 'ABNT ou ISO 690 (sobrenome em caixa alta)'
    return 'Chicago, MLA ou Harvard (sobrenome em caixa normal, ano sem parênteses)'


def main():
    args = sys.argv[1:]
    if '--perfil' in args:
        i = args.index('--perfil')
        if i + 1 >= len(args) or args[i + 1].lower() not in PERFIS:
            print('ERRO: --perfil aceita: ' + ', '.join(PERFIS))
            return 2
        escolhido = args[i + 1].lower()
        del args[i:i + 2]
    else:
        escolhido = None
    global AUTORES_COMPLETOS
    if '--autores-completos' in args:
        AUTORES_COMPLETOS = True
        args.remove('--autores-completos')
    if not args or args[0] in ('-h', '--help'):
        print(__doc__)
        return 2
    definir_perfil(escolhido)
    caminho = args[0]
    ext = caminho.rsplit('.', 1)[-1].lower() if '.' in caminho.rsplit('/', 1)[-1] else ''
    try:
        if ext == 'pdf':
            linhas, notas = carregar_pdf(caminho)
            formato = 'PDF (pdfplumber)'
        elif ext == 'docx':
            linhas, notas = carregar_docx(caminho)
            formato = 'DOCX (python-docx)'
        else:
            linhas, notas = carregar(caminho), []
            formato = 'texto (pdftotext -layout)'
    except ImportError as e:
        print(f'ERRO: biblioteca ausente ({e}). Para .txt não é preciso nenhuma biblioteca extra.')
        return 1
    ini, fim = achar_refs(linhas)
    if ini is None:
        print('ERRO: cabeçalho "Referências" não encontrado. Confira o texto extraído.')
        return 1

    blocos = paragrafos_refs(linhas, ini, fim)
    entradas = montar_entradas(blocos)
    refs = []
    anterior = None
    for n, e in enumerate(entradas, start=1):
        analisar_entrada(e, anterior)
        checar_formato(e)
        if not e['heranca']:
            anterior = e['head']
        e['n'] = n
        refs.append(e)

    corpo_txt = sem_marcadores('\n'.join(t for _, _, t in (linhas[:ini] + linhas[fim:])))
    dic = dicionario_siglas(corpo_txt, refs)
    for r in refs:
        r['extras'] = chaves_extras(r, dic)

    cit, sem_ano = citacoes_do_corpo(linhas, ini, fim)
    marcs = marcadores_numericos(linhas, ini, fim)
    n_num_refs = sum(1 for e in refs if e.get('num') is not None)
    modo_num = len(marcs) >= 3 and n_num_refs >= 3
    mistura = modo_num and len(cit) >= 3
    so_numerico = modo_num and not mistura

    # duplicatas e ordem alfabética (só autor-data)
    vistos = {}
    for e in refs:
        assinatura = (norm(e['head'])[:40], e['ano'], norm(e['texto'])[len(norm(e['head'])):][:30])
        if assinatura in vistos:
            e['alertas'].append(f'possível duplicata da entrada {vistos[assinatura]}')
        else:
            vistos[assinatura] = e['n']

    def ordem(e):
        return (norm(e['head']), re.sub(r'\D', '', e['ano'] or '0'))
    fora_ordem = []
    for i in range(1, len(refs)) if PERFIL_ORDEM else []:
        a, b = refs[i - 1], refs[i]
        if ordem(b) < ordem(a):
            fora_ordem.append((b['n'], a['n']))

    # casamento: passo 1 é o original (inalterado); passo 2 só para órfãs, por sigla ou nome
    idx = indexar(refs)
    idx2 = indexar_com_siglas(refs)
    citadas = set()
    resultados = []
    for c in cit:
        st, alvo, det = casar(c, idx)
        if st == 'orfa':
            st2, alvo2, det2 = casar(c, idx2)
            if st2 == 'ok' and alvo2:
                r0 = alvo2[0]
                origem = next((r0['extras'][base(k)] for k in c['cands'] if base(k) in r0.get('extras', {})),
                              'sobrenome/cabeçalho')
                st, alvo, det = 'sigla', alvo2, origem
            elif st2 in ('ano', 'ambigua') and alvo2:
                st, alvo, det = 'ano', alvo2, 'casada por sigla ou nome; ' + det2
        if st in ('ok', 'parcial', 'ambigua', 'ano', 'sigla'):
            for r in alvo:
                citadas.add(r['n'])
        resultados.append((c, st, alvo, det))

    num_nunca = []
    if modo_num:
        num_nunca = verificar_numerico(marcs, refs, notas, ext)['nunca']
    contagem = defaultdict(int)
    for _, st, _, _ in resultados:
        contagem[st] += 1
    nao_citadas = [r for r in refs if r['n'] not in citadas]
    usadas = Counter()
    for _, st, alvo, det in resultados:
        if st == 'sigla':
            usadas[det] += 1

    print('# Fase local: referências e citações')
    print(f'Arquivo: {caminho} ({formato})')
    print(f'Referências identificadas: {len(refs)} (blocos lidos: {len(blocos)})')
    if modo_num:
        print(f'Sistema detectado: {"misto (autor-data e numérico)" if mistura else "numérico"}; '
              f'marcadores numéricos: {len(marcs)}; referências numeradas: {n_num_refs}')
    else:
        print('Sistema detectado: autor-data'
              + (f' (marcadores numéricos isolados: {len(marcs)}, não analisados)' if marcs else ''))
    print('Padrão de referências: ' + detectar_padrao(refs, modo_num)
          + ('' if escolhido is None else f' | perfil informado: {escolhido}'))
    if mistura:
        print('AVISO: o trabalho mistura autor-data e numérico. Confirme qual sistema a instituição adota.')
    print(f'Citações autor-data identificadas no corpo: {len(cit)}')
    print(f'  casadas: {contagem["ok"]} | casadas por sobrenome parcial: {contagem["parcial"]} '
          f'| casadas por sigla ou nome: {contagem["sigla"]} | ambíguas: {contagem["ambigua"]} '
          f'| ano não confere: {contagem["ano"]} | órfãs: {contagem["orfa"]}')
    print(f'Dicionário de siglas: {len(dic)} chaves (da lista de referências: '
          f'{sum(1 for v in dic.values() if "lista de referências" in v["origens"])}; do texto: '
          f'{sum(1 for v in dic.values() if any(o.startswith("texto") for o in v["origens"]))}; '
          f'embutidas: {len(SIGLAS_EMBUTIDAS)}); órfãs resolvidas por sigla ou nome: {contagem["sigla"]}')
    if so_numerico:
        print(f'Referências nunca citadas (numérico): {len(num_nunca)}')
    else:
        print(f'Referências sem nenhuma citação encontrada: {len(nao_citadas)}')
    print(f'Notas de rodapé detectadas: {len(notas)}' if ext in ('pdf', 'docx') else
          'Notas de rodapé: não lidas no .txt (use .pdf ou .docx)')
    print()

    if so_numerico:
        print('Seções de autor-data (órfãs, ordem alfabética, duplicatas): não se aplicam ao sistema numérico.')
        print()
    else:
        print('## PENDÊNCIAS: citações órfãs (sem referência com esse autor)')
        for c, st, alvo, det in resultados:
            if st == 'orfa':
                sig = ' (parece sigla: conferir a entidade)' if re.fullmatch(r'[A-Z]{2,8}', c['cands'][0].upper()) and c['tipo'] == 'autor-data' else ''
                print(f'- {rotulo_pagina(c["pag"], c["imp"])}: "{c["trecho"]}" ({c["tipo"]}){sig}')
        print()

        print('## CASADAS POR SIGLA OU NOME (conferir o vínculo)')
        algum = False
        for c, st, alvo, det in resultados:
            if st == 'sigla':
                algum = True
                print(f'- {rotulo_pagina(c["pag"], c["imp"])}: "{c["trecho"]}" -> ref {alvo[0]["n"]} '
                      f'({alvo[0]["head"][:40]}), via {det}')
        if not algum:
            print('- nenhuma')
        print()

        print('## DICIONÁRIO DE SIGLAS USADO (chaves que resolveram citações)')
        if usadas:
            vistas = set()
            for c, st, alvo, det in resultados:
                if st != 'sigla':
                    continue
                k = base(next((x for x in c['cands'] if base(x) in alvo[0].get('extras', {})), c['cands'][0]))
                if k in vistas:
                    continue
                vistas.add(k)
                info = dic.get(k)
                nomes = '; '.join(info['nomes'][:2]) if info else '-'
                print(f'- {k.upper()}: {nomes} [{det}]')
            print(f'  órfãs resolvidas por sigla ou nome: {contagem["sigla"]}')
        else:
            print('- nenhuma órfã foi resolvida por sigla ou nome')
        print()

        print('## PENDÊNCIAS: citações com ano que não confere')
        for c, st, alvo, det in resultados:
            if st in ('ano', 'ambigua'):
                print(f'- {rotulo_pagina(c["pag"], c["imp"])}: "{c["trecho"]}": {det}')
        print()

        print('## PENDÊNCIAS: citações sem ano válido (ano "??" ou "s.d.")')
        for c in sem_ano:
            print(f'- {rotulo_pagina(c["pag"], c["imp"])}: "{c["trecho"]}"')
        if not sem_ano:
            print('- nenhuma')
        print()

        print('## PENDÊNCIAS: citações casadas só pelo último sobrenome (conferir)')
        for c, st, alvo, det in resultados:
            if st == 'parcial':
                print(f'- {rotulo_pagina(c["pag"], c["imp"])}: "{c["trecho"]}" -> ' +
                      '; '.join(f'ref {r["n"]} ({r["head"][:40]})' for r in alvo[:2]))
        print()

        print('## REFERÊNCIAS NÃO CITADAS (pode haver citação por sigla ou nome completo: conferir)')
        for r in nao_citadas:
            print(f'- ref {r["n"]}: {r["head"][:60]} ({r["ano"] or "sem ano"})')
        print()

        print('## ORDEM ALFABÉTICA (entrada fora de posição em relação à anterior)')
        if not fora_ordem:
            print('- nenhuma entrada fora de ordem')
        for b, a in fora_ordem:
            print(f'- ref {b} vem depois da ref {a} mas deveria vir antes')
        print()

    if modo_num:
        num = verificar_numerico(marcs, refs, notas, ext)
        print('## NUMÉRICO: números citados sem referência na lista')
        if not num['orfas']:
            print('- nenhum')
        for n, ms in num['orfas']:
            for m in ms:
                print(f'- {rotulo_pagina(m["pag"], m["imp"])}: "{m["tok"]}" ({m["tipo"]}), '
                      f'número {n} sem entrada; contexto: "...{m["ctx"]}"')
        print()
        print('## NUMÉRICO: referências nunca citadas')
        if not num['nunca']:
            print('- nenhuma')
        for n in num['nunca']:
            r = num['refs_num'][n][0]
            print(f'- ref {n}: {r["head"][:60]} ({r["ano"] or "sem ano"})')
        print()
        print('## NUMÉRICO: primeira aparição fora de ordem (a numeração segue a ordem da primeira citação)')
        if not num['fora']:
            print('- nenhuma')
        for n, esperado, m in num['fora']:
            print(f'- {rotulo_pagina(m["pag"], m["imp"])}: "{m["tok"]}" cita {n} pela primeira vez antes do {esperado}')
        print()
        print('## NUMÉRICO: marcadores com erro de leitura')
        if not num['erros']:
            print('- nenhum')
        for m in num['erros']:
            print(f'- {rotulo_pagina(m["pag"], m["imp"])}: "{m["tok"]}": {m["erro"]}')
        print()
        print('## NUMÉRICO: referências sem número')
        if not num['sem_num']:
            print('- nenhuma')
        for e in num['sem_num']:
            print(f'- entrada {e["n"]}: {e["head"][:60]}')
        if num['duplicadas']:
            print(f'- números usados por mais de uma entrada: {num["duplicadas"]}')
        print()
        print('## NUMÉRICO: notas de rodapé (excluídas da contagem de citações)')
        if not notas:
            print('- nenhuma nota detectada' + ('' if ext in ('pdf', 'docx') else ' (use .pdf ou .docx)'))
        for nt in notas:
            print(f'- nota de rodapé {nt["num"]} ({rotulo_pagina(nt["pag"], None)}): {nt["texto"][:70]}')
        print()
        print('## NUMÉRICO: possível marcador de nota no corpo (PDF; conferir se é citação)')
        if not num['suspeitos']:
            print('- nenhum')
        for m, nn in num['suspeitos']:
            print(f'- {rotulo_pagina(m["pag"], m["imp"])}: "{m["tok"]}" tem o mesmo número da nota de rodapé {nn} desta página')
        print()

    print('## FORMATO E DUPLICATAS (alertas; conferir na versão vigente da NBR 6023)')
    algum = False
    for r in refs:
        if r['alertas']:
            algum = True
            print(f'- ref {r["n"]} ({rotulo_pagina(r["pag"], r["imp"])}): ' + '; '.join(r['alertas']))
    if not algum:
        print('- nenhum alerta de formato automático')
    print()

    print('## LISTA DE REFERÊNCIAS (para o casamento manual)')
    for r in refs:
        marca = ' [herdado]' if r['heranca'] else ''
        rot = f' (nº {r["num"]})' if r.get('num') is not None else ''
        print(f'{r["n"]:>3}.{rot} {r["head"][:50]} | {r["ano"] or "sem ano"}{marca} | {rotulo_pagina(r["pag"], r["imp"])}')
    return 0


if __name__ == '__main__':
    sys.exit(main())

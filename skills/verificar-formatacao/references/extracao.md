# Extracting the formatting

> **Note on names.** The scripts write their JSON keys, section labels, and warnings in Portuguese (e.g. `secoes`, `paragrafos`, `campo_toc`, `papel_cm`, `margens_cm`, `numero_impresso_candidato`, `confianca`). Keep those names exactly as the script emits them when you read the output. Explanations here are in English.

## DOCX (preferred)

### Command

Use the script `references/extrair_docx.py` of this skill. It is not pasted here: copy it to the working folder of the thesis and run it from there with `python3 -I`. `-I` stops Python from loading modules from folders next to the file, which may contain untrusted files.

```bash
NOME=TCC_exemplo                       # file name without .docx
ARQ="/caminho/do/TCC_exemplo.docx"     # file sent by the user
mkdir -p "/tmp/tcc/$NOME"
cp "SKILL_PATH/references/extrair_docx.py" "/tmp/tcc/$NOME/"
cd "/tmp/tcc/$NOME" && python3 -I extrair_docx.py "$ARQ" "/tmp/tcc/$NOME" --pdf
```

If `python-docx` or `lxml` is missing, the script stops with a message. Install them into the same Python used with `-I`, and run again. If `soffice` is missing, the script warns and produces only the JSON and the TXT.

### What the script produces
- `formato.json`: `secoes` (paper, margins, page field, start of numbering), `paragrafos` (body and tables, with style, font, size, spacing, indent, alignment, and break), `estilos_usados` (styles in use), `tabelas` (rows, cell text, and borders), `notas_rodape` (from `word/footnotes.xml`), `campos` (SEQ, TOC, PAGEREF with the stored result), `sumario` (contents), and `avisos` (warnings).
- `tcc.txt`: text in document order, with tables as one line per table row, and footnotes at the end.
- `tcc.pdf` and `paginas.json` (with `--pdf`): physical page of each heading and caption, total pages, and the candidate printed number for each page.

### Cache fields
Caption numbers (SEQ), the table of contents (TOC), and the table of contents page numbers (PAGEREF) are results stored in the file. Word recalculates them only when opened or when told to update. The script therefore marks them all "cache, check in PDF". Do not flag a caption number or a contents page number as an error without checking the PDF.

### What to look at in the JSON
- `secoes`: paper (A4 is 21 × 29.7 cm), margins (expected: top 3, left 3, bottom 2, right 2 cm for ABNT; check the profile), page field in header or footer, and `numeracao_inicia_em`.
- `paragrafos`: group by `estilo` and `origem` (`corpo` for body, or `tabela N`) to find exceptions. A body paragraph with a font or spacing different from the majority is suspicious. `fonte`, `tamanho_pt`, and `negrito` are the dominant format by character count. If `fontes_mistas` is true, the paragraph has more than one format.
- `estilos_usados`: check whether headings use Word heading styles (`heading 1`, `heading 2`, or the equivalent in the document language). Headings formatted by hand do not enter the automatic table of contents.
- `tabelas`: `bordas` shows the borders defined. A table with no borders defined inherits the grid of its style; check it in the PDF.
- `notas_rodape`: real footnotes. If the list is empty and `avisos` says body paragraphs carry the footnote-text style, the note was typed into the body and is not a real footnote. Report that.
- `null` values mean Word inherits the document default. If the inherited value matters, check by rendering the page.

### Table of contents: how to check
1. Look at `sumario.campo_toc` and `sumario.instrucao`. Without a TOC field and without `toc N` styles, the table of contents was typed by hand: non-compliant.
2. A TOC field without `\o` does not generate the contents from the headings: non-compliant.
3. Compare `sumario.titulos_sem_entrada` and `sumario.entradas_sem_titulo`. Each difference is a heading missing from the contents, or an entry that does not exist in the body.
4. Compare each contents entry with the PDF page (`paginas.json`, field `titulos`). If the page in the contents differs from the physical page, the contents are out of date. If `numero_impresso_candidato` differs from the physical number, report both: "p. 12 (printed 10)".

### Rendering pages
- Convert: `soffice --headless --convert-to pdf --outdir "/tmp/tcc/$NOME" "$ARQ"`. If the script was not run with `--pdf`, use this command directly.
- Render one page to see a figure, table, or margin: `pdftoppm -r 80 -png -f N -l N "/tmp/tcc/$NOME/tcc.pdf" "/tmp/tcc/$NOME/pag"`. Then read the generated PNG with the image-reading tool.
- Limit: LibreOffice may repaginate compared with Word, especially with fonts it does not have. Say so in the report when a page differs, and cite the page of the converted PDF, not the Word page.

## PDF

A PDF keeps the appearance of the page, not the author's intent (styles). A PDF therefore allows only measurement, not confirmation of styles. DOCX remains preferable. Say so in the report and state that the measures are approximate.

### Command

Use the script `references/medir_pdf.py` of this skill. Copy it to the working folder and run it with `python3 -I`, as for DOCX. It uses only the standard library and `pdfplumber`, which is already installed.

```bash
NOME=TCC_exemplo                       # file name without .pdf
ARQ="/caminho/do/TCC_exemplo.pdf"      # file sent by the user
mkdir -p "/tmp/tcc/$NOME"
cp "SKILL_PATH/references/medir_pdf.py" "/tmp/tcc/$NOME/"
cd "/tmp/tcc/$NOME" && python3 -I medir_pdf.py "$ARQ" "/tmp/tcc/$NOME/medicao"
```

It prints a summary and writes `medicao/medicoes_pdf.json`. Each measure has `valor`, `unidade`, `tolerancia`, `confianca`, and `explicacao`.

### Confidence levels

Each measure has one of three levels. Write the level next to the value in the report.

| Confidence | When | Measures |
|---|---|---|
| `exata` | read from the file itself | paper, font name and size, bold, printed numbers and sequence |
| `±1 mm` | position read from the text, with approximate ascender | top margin, left margin, right margin with justified text, indents, position of the number, position of headings |
| `estimada` | depends on an assumption | bottom margin, right margin without justification, line spacing |

Reading notes:
- The font name may be the substitute stored by the engine that produced the PDF (for example Liberation Sans instead of Arial). The size is exact, but the name does not prove the font of the DOCX. Say so.
- Mirrored margins appear in `margens_por_paridade`. If the summary says "MIRRORED MARGINS", compare each margin with the rule for odd and even pages, not with the median.
- A heading that starts a page does not prove a manual break: the PDF does not show the cause. It is "natural flow" only when the previous page was full. Otherwise say that the cause is not determined.
- Lists of headings and of long quotations are approximate. Table and chart rows are filtered by the horizontal rule, but charts without rules may appear as text. Check the rendered page before asserting.

### What to look at in the JSON
- `papel`: A4 is 21 × 29.7 cm. Another size is reported as "not A4" or "A5".
- `margens` and `margens_por_paridade`: margins in cm. `inferior` is always `estimada`.
- `fontes`: body, long quotation, notes, and captions. Check the body size and the share of characters. A share below 50% indicates mixed formats.
- `espacamento`: ratio of each block type. Class: `simples` (1.15 to 1.2 of the font), `1,5` (1.7 to 1.8), and `duplo` (about 2.3). If the class is `indeterminado`, do not assert a class.
- `recuos`: first-line indent of paragraphs and indent of long quotations, in cm.
- `paginacao`: first numbered page, offset between printed number and physical page, position, and sequence breaks. `numeros_descartados_fora_da_sequencia` lists numbers that do not follow the majority offset (for example, the year on the cover).
- `titulos`: headings with level, size, bold, and `inicio_tipo`.

### Check by rendering
Before asserting a margin, font, or position non-conformity, render the page and check. Use `pdftoppm -r 80 -png -f N -l N file.pdf pag`, then read the PNG.

### Limits
- Measurement is made on the page, not on the Word style. Do not assert that a style is correct just because the page looks correct.
- Measures on pages without running text (cover, title page, pages with only a figure or table) are not included in the margins. Check them in the rendering.
- Line spacing in tables and quotation blocks depends on how many lines there are. With few pairs, the summary shows "not measured" or a number with few pairs. See `pares_medidos`.

---
name: verificar-formatacao
description: "Use when the user asks to check thesis or dissertation formatting, layout, structure, margins, fonts, spacing, pagination, headings, table of contents, or caption form. Trigger words include formatação, normas, layout, ABNT, NBR 14724, formato, Formatierung, mise en forme, impaginazione. Works for theses, dissertations, TCC, monografia, tesis, TFG, Bachelorarbeit, mémoire, or tesi, in any language and under any standard (ABNT, APA, Chicago, MLA, Harvard, IEEE, Vancouver, ISO 690, or the institution's manual). Checks form only, never content."
---

# Thesis formatting check

## Overview
Check whether the thesis follows the form required by the selected citation/formatting profile and, where it exists, the institution's manual. Assess FORM only: never comment on argument, text quality, data, or whether a reference exists. Write the report in the output language (see Step 0).

## When to use / when not
- **Use** for layout, structure, front and back matter, margins, fonts, spacing, pagination, headings, table of contents, captions, and the form of citations and references.
- **Do not use** for content, argument, or a mock examination board (`simular-banca`); for whether references exist or their data is correct (`verificar-referencias`); for language errors (`revisar-escrita`).

## Workflow
0. Follow `../../shared/idioma-e-norma.md`. It sets the output language, the thesis language, the profile (with its file in `../../shared/perfis/`), and the edition in force. Record profile | edition | date | source.
1. **Get the file.** Require the thesis. DOCX is preferred. Without a file, ask for it and stop.
   - Create the working folder `/tmp/tcc/<file-name-without-extension>/`. Copy `references/extrair_docx.py` there and run it with `python3 -I`, as in `references/extracao.md`. With `--pdf`, it also writes `tcc.pdf` and `paginas.json`.
   - For PDF, copy `references/medir_pdf.py` there and run it with `python3 -I`. Each measure has a confidence level (`exata`, `±1 mm`, `estimada`) that the report must show. A PDF keeps no styles: say DOCX remains preferable.
2. **Apply the general checklist.** Read `references/checklist-general.md` and mark each item as compliant, non-compliant, or not applicable. Confirm measures in `formato.json`. Render the page to PDF and check it when a measure is not enough. Fields with stored results (SEQ, TOC, PAGEREF) are cache: confirm them in the PDF before marking.
3. **Apply the profile's specifics.** Read the profile's formatting section (headings, citation form, reference layout, front matter, pagination). Use the institution's manual where it differs from the profile.
   - ABNT profile only: read `references/abnt/normas-vigentes.md` (historical editions only; the current edition comes from Step 0), `references/abnt/checklist-estrutura.md`, and `references/abnt/checklist-elementos.md`.
   - Other profiles: apply the profile file's rules for the items it regulates. A standard that does not regulate an item is not a source of errors for that item.
4. **Write the report** with `references/template-relatorio.md`. Cite the page (see the page convention in section 1 of the template) or the section for each non-conformity, plus the standard clause.

**Institution manual.** If the user sends the institution's manual, read it and apply it. Where it differs from the profile, the manual wins; record the difference. Without a manual, say so in the report.

## Output
Deliver the full report in chat, following `references/template-relatorio.md`. It starts with the 10 most important problems. Do not repeat compliant items outside the checklist. Save to a file only if the user asks. For a filled-in example, see `examples/exemplo-relatorio.md` (ABNT, Portuguese) or `examples/example-apa-en.md` (APA, English; fictitious).

## Rules
- Assess form only. Do not judge content, terminology, or argument.
- Every finding cites the page or section and the standard clause, with the profile and edition.
- Do not treat an estimated PDF measure as fact. An "estimada" value alone cannot support a critical finding.
- Do not invent a rule. If the profile does not regulate something, say "not regulated by the profile".
- Use the page convention: physical PDF page, plus the printed page when different, e.g. "p. 15 (printed 13)".

## Reference files
- `references/checklist-general.md`: read in step 2. Language-independent structure, front and back matter, headings, captions, pagination, consistency.
- `references/extracao.md`: read before measuring. Script commands, what to check in the JSON, TOC and page checks, PDF confidence levels.
- `references/extrair_docx.py`, `references/medir_pdf.py`: extraction and measurement scripts. Copy into the working folder; do not edit.
- `references/abnt/`: ABNT profile only (see step 3).
- `references/template-relatorio.md`: read in step 4 as the report model.
- `examples/exemplo-relatorio.md`, `examples/example-apa-en.md`: examples only. Data is fictitious.

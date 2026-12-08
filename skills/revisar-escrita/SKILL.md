---
name: revisar-escrita
description: "Use when the user asks to review the language, style, or academic writing of a thesis, dissertation, TCC, monografia, tesis, TFG, Bachelorarbeit, mémoire, or tesi. Trigger words include revisar escrita, linguagem, português, redação, revisión de redacción, Schreibstil, relecture, revisione linguistica. Works in any language: register, ambiguity, repetition, long sentences, spelling, grammar, punctuation, acronyms, technical or statistical wording, verb tense, or text that reads as AI-generated. Points to each passage and suggests a correction without rewriting the work."
---

# Academic writing review

## Overview
Review the writing of the thesis in its own language. For each problem, point to the exact passage, explain the problem, and suggest a correction. Do not rewrite the work. Write the report in the output language (see Step 0). Applies to any field of knowledge.

## When to use / when not
- **Use** for language, register, clarity, term and acronym consistency, technical and statistical wording, tense, and generic-text markers.
- **Do not use** for content or the mock board (`simular-banca`); for layout (`verificar-formatacao`); for references (`verificar-referencias`); for coherence between sections (`verificar-coerencia`); for defence preparation (`treino-defesa`); for integrity (`verificar-integridade`); for the abstract (`verificar-resumo`); for version comparison (`comparar-versoes`).

## Workflow
0. Follow `../../shared/idioma-e-norma.md`. It sets the output language, the thesis language (which picks the language checklist), the profile, and the edition in force. Record profile | edition | date | source.
1. **Get the material.** Require the thesis as DOCX (preferred) or PDF. Without a file, ask and stop.
   - DOCX: create `/tmp/tcc/<file-name-without-extension>/`, copy `../verificar-formatacao/references/extrair_docx.py` there, and run `python3 -I extrair_docx.py FILE.docx /tmp/tcc/<name>/ --pdf`. `tcc.txt` holds the text in order, with tables; `tcc.pdf` gives page numbers.
   - PDF: `pdftotext -layout FILE.pdf -` (each page ends with a page break).
   - Cite the physical PDF page. Where the printed number differs, cite both, as in the template. Without a PDF, cite section and paragraph.
2. **Set the register.** Check the profile and the manual for whether first person is accepted. Without a manual, use impersonal form and say so in the report.
3. **Pick the language checklist.** Use the thesis language: `references/lingua-pt.md` (Portuguese), `references/lingua-en.md` (English), `references/lingua-es.md` (Spanish). For any other language, use `references/checklist-general.md` only and say that no language-specific checklist exists.
4. **Apply the general checklist.** Read `references/checklist-general.md` and go through the groups in order. Then apply the language checklist.
5. **Check the patterns.** For Portuguese, read `references/lingua-pt.md` (its common pairs) before writing a correction, so the same correction form is used throughout.
6. **Review before delivery.** Each finding needs a page or section, the passage in quotation marks, the problem, and the correction. Do not report a style preference as an error. The 10 most serious findings go first; the rest are grouped by type.
7. **Write the report** following `references/template-relatorio.md`.

## Output
Follow `references/template-relatorio.md`: header with the page convention and coverage, count by problem type, the 10 most serious findings, then the rest grouped by type. Prefer tables to prose. No generic praise.

## Rules
- Do not rewrite the thesis. Per finding, at most two rewritten sentences.
- Do not change the meaning or the technical content. For an unclear technical term, ask the author and record it under "Points for the author to decide".
- A direct quotation or code identifier is not part of the style review.
- A generic-text marker is a sign to verify, not proof. Consider it only for work from 2023 onward. Never state that a text was generated.
- State in the first line of the report which profile and language checklist were used, or that no manual was sent.

## Reference files
- `references/checklist-general.md`: step 4. Language-independent academic writing checks.
- `references/lingua-pt.md`: Portuguese grammar, conventions, and common pairs (step 5 and Portuguese theses).
- `references/lingua-en.md`: English checks (articles, agreement, spelling variants, false friends).
- `references/lingua-es.md`: Spanish checks (tildes, pronouns, gerund, punctuation, loanwords).
- `references/template-relatorio.md`: step 7. Report model.
- `examples/exemplo-relatorio.md`, `examples/example-apa-en.md`: examples only. Data is fictitious.

---
name: verificar-resumo
description: "Use when the user asks to review the abstract, summary, keywords, or résumé of a thesis, dissertation, TCC, monografia, tesis, TFG, Bachelorarbeit, mémoire, or tesi. Trigger words include resumo, abstract, palavras-chave, resumen, palabras clave, Zusammenfassung, Schlagwörter, résumé, mots-clés, riassunto, parole chiave. Works in any language and under any standard (ABNT, APA, Chicago, MLA, Harvard, IEEE, Vancouver, ISO 690, or the institution's rules). Checks content coverage, word count, keyword rules, verb voice and tense, and whether the second-language abstract faithfully translates the main one."
---

# Thesis abstract, summary and keywords check

## Overview
Check the abstract, the summary, and the keywords of the thesis against the selected profile and against the thesis itself. Work alone from start to finish. Write the report in the output language (see Step 0). Cite the page or section for every finding.

## When to use / when not
- **Use** to review the abstract, summary, keywords, or their word counts, keyword numbers and formats, and whether the summary reflects what the thesis actually did.
- **Do not use** for references cited in the summary (`verificar-referencias`); for general layout, margins, or the table of contents (`verificar-formatacao`); for technical merit or the mock board (`simular-banca`); for plagiarism (`verificar-integridade`); for version comparison (`comparar-versoes`); for coherence between sections (`verificar-coerencia`); for language review of the whole text (`revisar-escrita`); for defence preparation (`treino-defesa`).

## Workflow
0. Follow `../../shared/idioma-e-norma.md`. It sets the output language, the thesis language, the profile (`../../shared/perfis/`), and the edition in force. Record profile | edition | date | source.
1. **Get the material and classify it.** Require the thesis as PDF or DOCX. Without a file, ask and stop. Create `/tmp/tcc/<file-name-without-extension>/`. PDF: `pdftotext -layout FILE.pdf /tmp/tcc/<name>/tcc.txt`. DOCX: convert with `soffice --headless --convert-to pdf` and follow the PDF route; without LibreOffice, use `pandoc` and cite "section X.Y, §N". Locate the abstract(s), the keywords, and the summary/résumé label. Classify the work by type, since the content rules depend on it.
2. **Fix the profile's rules.** Read the profile file for abstracts and keywords (Step 0 §3). Where the profile is silent, record "not set by the profile". Check the institution manual, if sent; it prevails.
   - ABNT profile only: read `references/abnt/normas-vigentes.md` and `references/abnt/checklist-resumo.md`, which hold the ABNT word limits and keyword rules.
3. **Apply the general checklist.** Read `references/checklist-general.md` and mark each item as compliant, non-compliant, check visually, or not verified.
4. **Compare with the thesis.** For each claim in the abstract about objective, method, or result, find the section and page in the body that supports it.
5. **Write the report** with `references/template-relatorio.md`. Section 1 lists the 10 most important problems. Deliver in chat. Rewrite the abstract only if the user asks.

## Output
Follow the order of `references/template-relatorio.md`. Prefer tables to prose. Show the word count and the counting method. No generic praise. Save to a file only if the user asks.

## Rules
- Never present a counting, separation, or format rule as confirmed without the source for the edition in force. If the check fails, mark "EDITION NOT CONFIRMED".
- Do not require a keyword count the profile does not fix. Write "not set by the profile" and use the institution manual, if any.
- A correction of up to one sentence may be suggested. Rewriting a paragraph of the abstract only on request.
- Do not promise in the abstract what the body does not deliver. Point out each unsupported promise.
- Visual features (bold, spacing, indent) are not measurable in extracted text. Mark them "check visually" or render the page.

## Reference files
- `references/checklist-general.md`: step 3. Content, structure, voice and tense, count method, keywords, abstract fidelity, consistency with the body, reporting.
- `references/abnt/`: ABNT profile only (see step 2).
- `references/template-relatorio.md`: step 5. Report model.
- `examples/exemplo-relatorio.md`, `examples/example-apa-en.md`: examples only. Data is fictitious.

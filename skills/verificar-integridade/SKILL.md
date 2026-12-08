---
name: verificar-integridade
description: "Use when the user asks to check the academic integrity of a thesis, dissertation, TCC, monografia, tesis, TFG, Bachelorarbeit, mémoire, or tesi: copied passages without citation, citations that do not support their claim, data or figures without a source, self-plagiarism, or undeclared AI-generated text. Trigger words include integridade, plágio, plagio, integridad, plagiat, Plagiat, integrità, intégrité, Integrität. Works in any language. Reports indicators to confirm, with page and URL, never proven plagiarism."
---

# Thesis integrity check

## Overview
Look for signs of academic-integrity problems in the thesis and record each one with page, short passage, evidence, and status. Work alone from start to finish. Write in the output language (see Step 0). Every finding is an INDICATOR to confirm. Never present a finding as proven plagiarism.

## When to use / when not
- **Use** to check copied passages without citation, misused citations, data and figures without a source, self-plagiarism, or signs of undeclared AI-generated text.
- **Do not use** to check whether a reference exists or its format and whether citations match the list (`verificar-referencias`); to assess argument, method, or grade (`simular-banca`); for layout and table of contents (`verificar-formatacao`); for the abstract and keywords (`verificar-resumo`); to compare two versions (`comparar-versoes`); for coherence between sections (`verificar-coerencia`); for language and writing (`revisar-escrita`); for defence preparation (`treino-defesa`).
- This check does not replace the institution's official plagiarism-detection software. Say so in the report.

## Workflow
0. Follow `../../shared/idioma-e-norma.md`. It sets the output language, the thesis language, and the profile.
1. **Get the material and classify it.** Require the thesis as PDF or DOCX. Without a file, ask and stop. Create `/tmp/tcc/<file-name-without-extension>/`. PDF: `pdftotext -layout FILE.pdf /tmp/tcc/<name>/tcc.txt`. DOCX: convert with `soffice --headless --convert-to pdf` and follow the PDF route; without LibreOffice, use `pandoc` and cite "section X.Y, §N" instead of a page. Read the cover or the cataloguing record to find the year of the work, since the AI item depends on it. Classify the work by type (empirical, review or theoretical, legal-doctrinal, development or project, case study, research proposal). If the user sends the institution's manual or an earlier work by the author, keep them for comparison.
2. **Sample and search.** Follow `references/procedimento-busca.md`: pick 2 to 3 distinctive sentences per chapter, with a total cap of 15, search them in quotes, and open only the sources that suggest a match.
3. **Apply the checklist.** Go through `references/checklist-integridade.md` item by item. Record each result as INDICATOR to confirm, NOT VERIFIED, or no indicator.
4. **Review before delivery.** Each indicator needs a page, a short passage, the URL of the evidence, and a confirmation step. Remove any item without evidence.
5. **Write the report** following `references/template-relatorio.md`. Section 1 lists the 10 most important problems. Deliver in chat; save to a file only if the user asks.

## Output
Follow the order of `references/template-relatorio.md`. Prefer tables to prose. Do not include praise or a summary of the thesis. Quote at most about 15 words from any passage of the author. Mark each item "INDICATOR to confirm", "NOT VERIFIED" (with reason), or "no indicator". Report the sample coverage.

## Rules
- Never assert plagiarism. Use "indicator", "coincidence to confirm", or "weak signal".
- Never invent a source, URL, page, or passage. Without evidence, write "NOT VERIFIED" and the reason.
- A coincidence becomes an indicator only with the matched source passage in hand. A search hit without a compared passage is not proof.
- A sign of AI-generated text is weak by itself, and applies only to work from 2023 onward. Do not conclude AI use from style alone.
- If the user sends the institution's manual, it prevails where it differs from other rules; say so. If not sent, write "not sent" and do not search for institutional policies.

## Reference files
- `references/procedimento-busca.md`: read in step 2. How to choose sentences, build the search, open sources, and record evidence.
- `references/checklist-integridade.md`: read in step 3. Copying without citation, citations that do not support, data without a source, self-plagiarism, and signs of AI-generated text.
- `references/template-relatorio.md`: read in step 5 as the output model.
- `examples/exemplo-relatorio.md`, `examples/example-apa-en.md`: examples only. Data is fictitious.

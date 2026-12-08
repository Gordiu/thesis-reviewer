---
name: verificar-coerencia
description: "Use when the user asks to check the coherence, internal alignment, or logical chain of a thesis, dissertation, TCC, monografia, tesis, TFG, Bachelorarbeit, mémoire, or tesi: whether the problem, objectives, method, results, and conclusion line up, or whether the objectives were met. Trigger words include coerência, coherencia, cohérence, Kohärenz, coerenza, objetivos, objetivos específicos, Zielsetzung, objectifs. Works in any language, field, and standard. Flags unmet objectives, conclusions without support, abandoned scope, and contradictions."
---

# Thesis coherence check

## Overview
Check that the thesis forms a logical chain: problem, research question, hypothesis or thesis, general objective, specific objectives, method, results or analysis, and conclusion. Assess only the alignment between the parts: never the technical, legal, or scientific merit, and never the form. Write in the output language (see Step 0). If the institution's manual is sent, it prevails over the section names and order described here.

## When to use / when not
- **Use** to check alignment between sections, whether objectives were met, and whether the conclusion follows from the results or analysis.
- **Do not use** for an overall grade or mock board (`simular-banca`); for references (`verificar-referencias`); for formatting (`verificar-formatacao`); for language (`revisar-escrita`); for defence preparation (`treino-defesa`); for integrity (`verificar-integridade`); for the abstract (`verificar-resumo`); for version comparison (`comparar-versoes`).

## Workflow
0. Follow `../../shared/idioma-e-norma.md`. It sets the output language, the thesis language, and the profile.
1. **Get the material.** Require the thesis as PDF or DOCX. Without a file, ask and stop. Read the title page to identify the stage (proposal, qualification, or final version). Extract the text (`pdftotext -layout` for PDF; `pandoc` for DOCX), keeping pages or sections.
2. **Classify the type.** From the introduction and method, identify the type (empirical, review or theoretical, legal-doctrinal, development or product, case study, research proposal). The type table in `references/checklist-coerencia.md`, section 0, says which links to check and what counts as a result.
3. **Map the chain.** Locate each link and note its page or section. A missing link is a finding, not an assumption. If there are no explicit objectives, follow the rule in checklist item A.
4. **Apply the checklist.** Read `references/checklist-coerencia.md` and go through the items in order.
5. **Build the matrix.** Read `references/matriz-rastreabilidade.md` and create one row per specific objective.
6. **Review before delivery.** Each finding needs a page or section, the passage that supports it, and a targeted correction. If the text does not contain the evidence, write "NOT LOCATED" rather than claiming the evidence is absent.
7. **Write the report** following `references/template-relatorio.md`. Deliver in chat; save to a file only if the user asks.

## Output
Follow `references/template-relatorio.md`: verdict in one line, mapped chain, matrix, findings by severity, and an adjustment plan. Show the 10 most important findings first. Prefer tables to prose. No generic praise.

## Rules
- Cite the page or section for every point. Use the physical PDF page; if the printed number differs, write "p. 15 (printed 13)". In DOCX, use "section X.Y, §N", or convert to PDF with `soffice --headless --convert-to pdf` if a page is needed.
- Do not judge whether a hypothesis, thesis, or legal interpretation is true, or whether the method is the best. Judge whether the method answers the objective. Example: "the text claims to have shown X, but no section shows the demonstration" is coherence; "thesis X is wrong" is merit and is out of scope.
- Do not rewrite the thesis. Suggest targeted adjustments of up to two sentences.
- Do not invent a missing link or content that is not in the file.
- An objective's verb is a finding only when it does not match the level of the action planned. Do not require a particular verb.
- Do not attribute to a standard the order between problem, hypothesis, and objectives. If a standard must be cited for proposal content, use the profile's rule for proposals and only for content items.

## Reference files
- `references/checklist-coerencia.md`: read in step 4. Type table (section 0), chain links, types of incoherence.
- `references/matriz-rastreabilidade.md`: read in step 5. Objective, where it is met, evidence, and status table.
- `references/template-relatorio.md`: read in step 7 as the output model.
- `examples/exemplo-relatorio.md`, `examples/example-apa-en.md`: examples only. Data is fictitious.

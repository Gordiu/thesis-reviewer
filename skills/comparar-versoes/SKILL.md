---
name: comparar-versoes
description: "Use when the user asks to compare two versions of a thesis, dissertation, TCC, monografia, tesis, TFG, Bachelorarbeit, mémoire, or tesi (for example the qualification draft and the final version), to check whether corrections requested by the board or supervisor were made, or to see what changed between versions. Trigger words include comparar versões, versões, comparação, Versionsvergleich, comparer versions, confronto versioni, comparar versiones. Works in any language. Classifies each requested correction as met, partly met, not met, regression, or not located, and flags unrequested changes and new errors."
---

# Compare thesis versions

## Overview
Compare two versions of the thesis, section by section, and check whether the requested corrections were made. Work alone from start to finish. Write in the output language (see Step 0). Cite the page in both versions for every finding.

## When to use / when not
- **Use** to compare a qualification draft with the final version, a revised version with an earlier one, or to check a list of corrections requested by the board or the supervisor.
- **Do not use** to judge the merit of the changes or to run the mock board (`simular-banca`); to check references one by one (`verificar-referencias`); to check the formatting of one version (`verificar-formatacao`); to check the abstract and keywords (`verificar-resumo`); to check integrity (`verificar-integridade`); to check coherence within one version (`verificar-coerencia`); to review writing (`revisar-escrita`); to prepare defence questions (`treino-defesa`).

## Workflow
0. Follow `../../shared/idioma-e-norma.md`. It sets the output language, the thesis language, and the profile.
1. **Get the material.** Require both versions as PDF or DOCX. Without both, ask for what is missing and stop. If the user sends the list of corrections from the board or the supervisor, or an earlier report, use it as the input of step 4.
2. **Prepare and extract.** Follow section 1 of `references/procedimento-diff.md`: create the working folder and extract the text (PDF with `pdftotext -layout`; DOCX with `pandoc --quiet ... -t markdown`, which keeps headings).
3. **Compare.** Copy `references/diff_secoes.py` to the working folder and run it with `python3 -I`. Before classifying, check the list of recognised sections and the differences, as section 2 of the procedure describes.
4. **Classify the requested corrections.** For each correction, mark Met, Partly met, Not met, Regression, or Not located, with the page in both versions. If there is no list, skip this step and say so.
5. **Look for side effects.** List new errors (a reference removed but still cited; a figure or table renumbered wrongly; a table of contents out of date; an empty citation) and relevant unrequested changes.
6. **Write the report** following `references/template-relatorio.md`. Deliver in chat; save to a file only if the user asks.

## Output
Follow the order of `references/template-relatorio.md`. Prefer tables to prose. If there are more than ten points of attention, start with the ten most important (not met, regressions, and new errors) and group the rest by type. No praise and no summary of the thesis.

## Rules
- Never mark a correction as met without showing the page where the change is in the new version.
- Use "Regression" when the new version worsened a passage or deleted what was correct. Also record it as a new error.
- Pages: give the physical PDF page; if the printed number differs, write "p. 12 (printed 10)". In DOCX, cite "section X, §N"; if a page is needed, use the converted PDF and say that the pagination is approximate.
- If a requested correction is vague, mark "Partly met" and say what you checked.
- If the text cannot be extracted reliably, say which passage was not read and do not invent its content.
- If the script warns that it used paragraph mode, say so in the scope of the report.
- A missing table of contents or reference list in one version is not an error: record "not applicable" in the scope.
- If the user sends the institution's manual, it prevails where it differs from the profile; say so in the report.

## Reference files
- `references/procedimento-diff.md`: read in steps 2 and 3. Working folder, extraction, script use, and classification.
- `references/diff_secoes.py`: comparison script. Copy to the working folder and run with `python3 -I`.
- `references/template-relatorio.md`: read in step 6 as the output model.
- `examples/exemplo-relatorio.md`, `examples/example-apa-en.md`: examples only. Data is fictitious.

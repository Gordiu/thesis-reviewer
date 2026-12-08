---
name: verificar-referencias
description: "Use when the user asks to check, verify, validate, or review the references, bibliography, works cited, or citations of a thesis, dissertation, TCC, monografia, tesis, TFG, Bachelorarbeit, mémoire, or tesi. Trigger words include references, bibliography, referências, referencias, bibliografía, Literaturverzeichnis, bibliographie, bibliografia. Works in any language and under any citation standard (ABNT, APA, Chicago, MLA, Harvard, IEEE, Vancouver, ISO 690, or the institution's own style). Checks that each reference exists, that its data and format are correct, that in-text citations match the list, and that the sources are adequate."
---

# Thesis reference check

## Overview
Check every reference and in-text citation in the thesis: all of them locally, and a sample of them on the web. Report the coverage. Work alone from start to finish. Write the report in the output language (see Step 0).

## When to use / when not
- **Use** to check the bibliography, references, or citations, or to review the list before submission.
- **Do not use** for a claim, figure, or passage without a source (`verificar-integridade`); for content, argument, or the mock board (`simular-banca`); for general layout such as margins, fonts, table of contents, or pagination (`verificar-formatacao`).

## Workflow
0. Follow `../../shared/idioma-e-norma.md`. It sets the output language, the thesis language, the citation profile (`../../shared/perfis/`), and the edition in force. Record profile | edition | date | source.
1. **Get the material and classify it.** Require the thesis as PDF or DOCX. Without a file, ask and stop. Create `/tmp/tcc/<file-name-without-extension>/`. PDF: `pdftotext -layout FILE.pdf /tmp/tcc/<name>/tcc.txt`. DOCX: convert with `soffice --headless --convert-to pdf` and follow the PDF route; if LibreOffice is unavailable, use `pandoc` and cite "section X.Y, §N" instead of a page. Read the cover and title page and classify the work: empirical, review or theoretical, legal-doctrinal, development or project, case study, or research proposal. For a research proposal, also apply the profile's proposal standard.
2. **Fix the citation profile and edition.** Follow Step 0 §3 and §4. Record the profile's rules in the table in `references/checklist-general.md`, section 0. That table is the criterion for the rest of the check.
3. **Local phase, all references.** Copy `references/verificar_citacoes.py` to `/tmp/tcc/<name>/` and run `python3 -I /tmp/tcc/<name>/verificar_citacoes.py /tmp/tcc/<name>/tcc.txt --perfil <profile> --autores-completos > /tmp/tcc/<name>/fase-local.txt`, with `<profile>` = the one chosen in Step 0 (`abnt`, `apa`, `chicago`, `mla`, `harvard`, `ieee`, `vancouver`, `iso690`; omit for auto-detection). `--autores-completos` matches every co-author of narrative citations such as "Nielsen and Chuang (2010)". The script also accepts the PDF or DOCX directly (`tcc.pdf`, `tcc.docx`), with no `pdftotext` or `soffice`; there it reads real pages, footnotes, and superscripts. It matches acronyms and entity names, handles numeric systems, and warns if the work mixes author-date and numeric. Read the output and confirm each flag by opening the passage. Then go through `references/checklist-general.md`, sections A to C.
4. **Web phase, by sample.** Follow section D of `references/checklist-general.md`. Include every suspect from the local phase, and complete the sample to the larger of 10 references or 30% of the total. Use WebSearch with the exact title in quotes, and WebFetch on doi.org or the publisher's site. Do not use the Crossref API.
5. **Review before delivery.** Each error needs the page, a ready correction, and a URL or DOI that supports it. Do not claim a reference exists without having seen the source. Without evidence, write NOT VERIFIED and the reason.
6. **Write the report** following `references/template-relatorio.md`. Section 1 lists the 10 most important problems. Section 2 gives coverage and the score.

## Output
Follow the order and fields of `references/template-relatorio.md`. Prefer tables to prose. Give corrected references ready to paste. No generic praise. Deliver in chat; save to a file only if the user asks.

## Rules
- Never invent a reference, DOI, page, year, or figure.
- "Not found in 2 searches" is NOT VERIFIED, never "non-existent".
- Record the URL or DOI that proves each check.
- Do not assess the merit of the argument.
- If the user sends the institution's manual, it prevails over the profile where they differ. State this in the report. If no manual was sent, write "not sent". Do not search the web for institutional citation rules.

## Reference files
- `references/checklist-general.md`: steps 2 to 4. Profile table, local checks, citation matching, source quality, web sample procedure.
- `references/verificar_citacoes.py`: local-phase script (step 3). Run with `python3 -I` from a copy in the working folder.
- `references/abnt/`: ABNT profile only: edition list (`normas-vigentes.md`), reference formats (`checklist-referencias.md`), citation format (`checklist-citacoes.md`).
- `references/template-relatorio.md`: step 6. Report model and score bands.
- `examples/exemplo-relatorio.md`, `examples/example-apa-en.md`: examples only. Data is fictitious.

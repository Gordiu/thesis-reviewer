---
name: treino-defesa
description: "Use when the user asks to prepare for the defence of a thesis, dissertation, TCC, monografia, tesis, TFG, Bachelorarbeit, mémoire, or tesi: a timed presentation script, a slide structure, or a simulated oral examination with questions asked one at a time. Trigger words include defesa, defender, defence, defense, Verteidigung, soutenance, discussione, treinar defesa, ensaiar apresentação, ask me like the board, me pergunte como a banca. Works in any language and field."
---

# Thesis defence practice

## Overview
Prepare the user for the defence in three modes: a presentation script, a slide structure, and an interactive examination. Base everything on the thesis supplied; never invent a result, figure, or source. Write in the output language (see Step 0). Works for any field and institution; the institution's rules on length and order prevail over the suggestions here.

## When to use / when not
- **Use** for a timed speaking script, a slide structure, or a rehearsal of board questions.
- **Do not use** for an overall grade or board report (`simular-banca`); for references (`verificar-referencias`); for formatting (`verificar-formatacao`); for coherence between sections (`verificar-coerencia`); for language (`revisar-escrita`); for integrity (`verificar-integridade`); for the abstract (`verificar-resumo`); for version comparison (`comparar-versoes`).

## Workflow
0. Follow `../../shared/idioma-e-norma.md`. It sets the output language, the thesis language, and the profile.
1. **Get the material and set the parameters.** Require the thesis as PDF or DOCX; without it, ask and stop. For slides, also ask for the PPTX if it exists. Classify the work type using the table at the top of `references/roteiro-apresentacao.md`. If the message gives no time, use 15 minutes and say so in the report; do not stop to ask. If no mode is given, produce the script and offer the examination at the end.
2. **Find the weak points.** If the user already has a report from `verificar-coerencia` or `verificar-referencias`, use it as the starting point. Otherwise read the thesis and note, with page or section, what the board will attack: a claim without a source, an objective without a result, a choice without justification, an undeclared limitation.
3. **Run the requested mode.**
   - **Script:** read `references/roteiro-apresentacao.md`, use the column for the time given, and check that the blocks add up to that time.
   - **Slides:** use the structure for the work type in `references/roteiro-apresentacao.md`. Do not generate a file unless asked.
   - **Examination:** read `references/banco-perguntas.md` and `references/criterios-resposta.md`. Ask 5 questions unless another number is requested, one at a time. Wait for the answer, critique it on a 0 to 10 scale, state what was missing, and give a model answer of two or three sentences. Only then move to the next question.
4. **Close.** At the end of each mode, or of the examination, write the summary following `references/template-relatorio.md`.

## Output
Follow `references/template-relatorio.md`. In the examination, each question appears alone, without the following ones. Prefer short lists and time tables. No generic praise.

## Rules
- Questions from the thesis's own field come first; then generic questions; last, questions that come from the weak points, always citing the page.
- A model answer uses only what the thesis contains. If the work does not answer, say so and indicate what the user must check.
- Never ask two questions in one message during the examination.
- Do not generate slides or files without a request.
- Do not praise without a concrete reason.

## Reference files
- `references/roteiro-apresentacao.md`: read for script and slide modes. Work-type table, time split, script per block, slide structure.
- `references/banco-perguntas.md`: read in examination mode. Generic questions, questions by field, method for generating specific questions. Written in English; ask the questions in the output language.
- `references/criterios-resposta.md`: read in examination mode, before critiquing the first answer.
- `references/template-relatorio.md`: read when closing each mode, as the output model.
- `examples/exemplo-relatorio.md`, `examples/example-apa-en.md`: examples only. Data is fictitious.

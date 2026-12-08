# thesis-reviewer

Claude plugin that reviews undergraduate theses (TCC, monografia, TFG, Bachelorarbeit, mémoire…), dissertations and capstone papers **in any language** and under **the standard of any country**.

It answers in the user's language, detects the thesis language and picks the citation/formatting profile: what the user says → the institution's manual → what the thesis declares or uses → the country and field default. It confirms the edition in force on every run.

## Install

**Claude Code:**
```
/plugin marketplace add Gordiu/thesis-reviewer
/plugin install thesis-reviewer@thesis-reviewer
```
**Claude app:** download the repository as a ZIP, rename it to `thesis-reviewer.plugin` and open it in Claude, or add the skills folders manually.

## Skills

| Skill | What it does |
|---|---|
| `simular-banca` | Mock examining board: grade, critique by criterion, defense questions |
| `verificar-referencias` | Every reference and citation: existence (web sample), data, format, citation ↔ list matching |
| `verificar-formatacao` | Formatting only: structure, margins, fonts, spacing, pagination, captions (DOCX exact, PDF measured with confidence) |
| `verificar-coerencia` | Problem → objectives → method → results → conclusion alignment |
| `revisar-escrita` | Academic writing and grammar (general + PT, EN, ES checklists) |
| `verificar-integridade` | Signs of copying, citations that do not support the claim, data without source |
| `verificar-resumo` | Abstract and keywords, and translation fidelity between abstracts |
| `treino-defesa` | Presentation script, slide outline and interactive Q&A |
| `comparar-versoes` | What changed between two versions and whether requested corrections were made |

## Supported profiles

ABNT (Brazil), APA 7, Chicago 18 / Turabian, MLA 9, Harvard, IEEE, Vancouver, ISO 690 (with NP 405, UNE-ISO 690, DIN, NF). See [`shared/perfis/README.md`](shared/perfis/README.md) to add a new one.

## Requirements

Python 3 with `pdfplumber`, `python-docx`, `lxml`; `pdftotext` (poppler), `pandoc`, LibreOffice (`soffice`) for DOCX→PDF. Web search for edition checks and reference verification.

## Limits

- It does not replace the supervisor, the examining board or the institution's plagiarism software. Integrity findings are signs to confirm.
- PDF measurements carry a confidence level; DOCX is preferred for formatting.
- Profiles mark details still to confirm with "(verify)".

## Testing

Tested on real theses: Biology (BR, DOCX), Economics (BR, PDF), Law (BR, PDF), Physics/CS (NL, English, APA) and Economics (AR, Spanish).

## License

[CC BY-NC 4.0](LICENSE): anyone may use, copy, adapt and share this plugin **for free and for non-commercial purposes**, giving credit to the author. Selling it or using it in a paid product or service is not allowed without the author's permission.

Pt-BR: uso livre e gratuito para estudantes, professores e instituições, com crédito ao autor; uso comercial proibido sem autorização.

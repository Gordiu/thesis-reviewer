# Step 0 — Language and standard (mandatory in every skill)

Run this before any analysis. It takes a few seconds and decides everything that follows.

## 1. Output language
- Reply in the language the user writes in. If the user writes in one language and the thesis is in another, reply in the user's language and quote thesis excerpts in the original.
- Translate the headings of the report template to the output language. Keep norm names, codes and quoted text unchanged.
- If the user explicitly asks for another language, use it.

## 2. Thesis language
- Detect it from the body text (not from the abstract alone: many theses carry an English abstract).
- Language-dependent checks (grammar, spelling, abstract wording) use the thesis language. If it has a dedicated checklist under the skill's `references/` (e.g. `lingua-pt.md`, `lingua-en.md`), read it; otherwise apply the language-independent checklist and say so in the report.

## 3. Standard (citation + formatting profile)
Pick the profile in this order, and state in the report which one was used and why:
1. **What the user said** ("use APA", "Vancouver", "norma da minha faculdade").
2. **The institution's manual/template**, if the user sent it. It always wins where it differs from a general standard.
3. **What the thesis itself declares** ("formatted according to APA 7", "conforme a ABNT").
4. **What the thesis visibly uses** (citation pattern + reference layout), when consistent.
5. **The default for the country and field** (table below).
If two candidates conflict (e.g. ABNT country default but the thesis is consistently APA), follow the higher item and report the conflict. If nothing indicates the field and the country default is ambiguous, ask the user one short question; when nobody can answer, use the country default and say so.

| Country / region | Usual default | Common alternatives by field |
|---|---|---|
| Brazil | ABNT (`perfis/abnt.md`) | Vancouver (health), APA (psychology), IEEE (engineering) |
| Portugal | NP 405 (`perfis/iso690.md`) | APA (social sciences), IEEE, Vancouver |
| Spain, Latin America (Spanish-speaking) | APA 7 or UNE-ISO 690 (`perfis/iso690.md`) | Vancouver (health), IEEE, Chicago (humanities) |
| USA, Canada | APA 7 (social/behavioral), MLA 9 (languages, literature), Chicago/Turabian (history, humanities) | IEEE (engineering), Vancouver/AMA (medicine), ACS (chemistry) |
| UK, Ireland, Australia, NZ, South Africa | Harvard (`perfis/harvard.md`) | APA, OSCOLA (law), IEEE, Vancouver |
| Germany, Austria, Switzerland | Institutional (author-date or footnotes), DIN ISO 690 (`perfis/iso690.md`) | APA, IEEE, Chicago notes (humanities, law) |
| France, Belgium, Quebec | NF ISO 690 / institutional | APA, Vancouver |
| Italy | Institutional / ISO 690 | APA, Chicago |
| Other countries | APA 7 (most fields) or ISO 690 | Field conventions as above |

Field overrides that apply almost everywhere: medicine/nursing → Vancouver (or AMA); electrical/computer engineering → IEEE; psychology → APA; law → national legal style (say so if the plugin has no profile for it and evaluate only internal consistency).

## 4. Current edition (every use)
- Run `date` to know today's date.
- Read the profile's "Current edition" line. It is a starting point, not proof: do at most 2 web searches to confirm the edition in force today (official publisher/standards body, or two university library guides that agree). An erratum or reprint is not a new edition.
- Apply the current edition. If the thesis predates a change, mark those items "changed in edition YYYY" instead of treating them as serious errors.
- If nothing can be confirmed, use the most recent known edition and mark "EDITION NOT CONFIRMED".
- Record in the report: profile | edition | date | source.

## 5. Things that never change with the language or standard
- Never invent content, references or data; cite page (physical PDF page, plus printed page if different) or section for every finding.
- The institution's manual wins over any general standard.
- A standard that does not regulate something (e.g. ISO 690 says nothing about margins) is not a source of errors for that item: evaluate only consistency and the institution's rules, and say so.

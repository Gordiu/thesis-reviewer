# Citation and formatting profiles

Each file describes one citation or formatting standard in the same section structure. The skills read these profiles through Step 0 (`shared/idioma-e-norma.md`), which picks the profile from the user's request, the institution's manual, what the thesis declares, what it visibly uses, and the country default.

## Profiles

| File | Standard | Current edition (starting point) | Typical use |
|---|---|---|---|
| `abnt.md` | ABNT NBR 6023, 10520, 14724, 6028 | NBR 6023:2025; NBR 10520:2023; NBR 14724:2024 (errata 2025) | Brazil (default) |
| `apa.md` | APA Style | Publication Manual, 7th ed., 2019 | Psychology, education, social sciences |
| `chicago.md` | Chicago (notes-bibliography and author-date); Turabian | Chicago 18th ed., 2024; Turabian 9th ed. 2018 (10th announced for 2026) | History, humanities; theses (Turabian) |
| `mla.md` | MLA | MLA Handbook, 9th ed., 2021 | Languages, literature |
| `harvard.md` | Harvard (institutional variants) | No official edition; Cite Them Right 13th ed. (verify) | UK, Ireland, Australia, NZ, South Africa (default) |
| `ieee.md` | IEEE | IEEE Reference Guide and Editorial Style Manual (undated; verify) | Engineering, computing |
| `vancouver.md` | Vancouver (ICMJE, NLM Citing Medicine) | ICMJE Jan 2026 update; NLM Citing Medicine 2nd ed. | Medicine, health |
| `iso690.md` | ISO 690:2021, plus NP 405, UNE-ISO 690, DIN ISO 690, NF ISO 690 | ISO 690:2021 (4th ed., 2021) | Portugal, Spain, Germany, France, international |

## Which skills use the profiles

- **All skills** run Step 0 (`shared/idioma-e-norma.md`) before analysis. Step 0 selects the profile and records the edition.
- **`verificar-referencias`** and **`verificar-formatacao`** also keep their own ABNT edition tables in `skills/<skill>/references/normas-vigentes.md`. Keep `abnt.md` aligned with those files when an ABNT edition changes.
- **`verificar-resumo`** uses the abstract and keyword rules (ABNT NBR 6028 is in `abnt.md`; others are in their profiles).
- **`verificar-integridade`**, **`verificar-coerencia`**, **`revisar-escrita`**, **`simular-banca`**, **`treino-defesa`** and **`comparar-versoes`** run Step 0 for language and profile selection only; they do not read a profile's rules in detail.

## Known open items

- Verify the Turabian 10th edition status and the Chicago 18th edition publication month.
- Verify the MLA 9 author-count and page-format rules (the official pages were not retrievable).
- Verify the NP 405 part years (only NP 405-1:1994 is confirmed).
- Verify whether UNE-ISO 690:2024 replaces UNE-ISO 690:2013.
- Verify whether NF ISO 690 has a 2021 adoption (AFNOR lists the 2010 edition).
- Reconcile the DOI rule: the ABNT reference checklist says "use the DOI in place of the URL"; the ABNT 2025 summary says the DOI is given as a full link.

## How to add a new profile

1. Copy an existing profile (for example `apa.md`) and rename it to `<style>.md` in lower case, using the style's short name (for example `oscola.md`, `acs.md`, `ama.md`, `cse.md`, `asa.md`, `gbt7714.md`, `sist02.md`).
2. Keep the sections in this order, with these headings:

```
# <Style name> (<publisher or body>)

**Current edition:** <edition, year, publisher or body> (verify the source)

**Search query to confirm the edition:** `<one or two queries>`

**Where it is used:** <countries, fields, institutions>

## In-text citation system
<author-date, numeric, notes; et al. threshold; "&" vs "and"; page locator; multiple works; same author same year; secondary citation; direct quotation (short and block, with the threshold); examples>

## Reference list
<title of the list; order; layout (hanging indent, spacing); key formats for book, chapter, journal article, website, thesis, report, dataset, law, software; DOI and URL rules; 3 correct example entries, labelled as format examples>

## Document layout rules
<only if the standard defines them: margins, font, spacing, page numbers, heading levels>
<otherwise: "Not regulated by this standard: use the institution's manual; check only consistency.">

## Abstract and keywords
<word limits and keyword rules if defined; otherwise "Not regulated by this standard.">

## Common errors to check
<8 to 12 bullets>

## Language notes
<labels for online access, "et al." equivalents in other languages, undated markers, "available at" equivalents>
```

3. Confirm every number and rule against the publisher or standards body. If a rule cannot be confirmed, write it with "(verify)". Do not invent rules.
4. Keep the profile under about 170 lines.
5. Add a row to the table above, and add the file name to the table in `shared/idioma-e-norma.md` if the style is a country default or common alternative.
6. Mention the style in the plugin's `plugin.json` keywords only if it is a major addition.

Candidate profiles for contributors: OSCOLA (UK law), ACS (chemistry), AMA (medicine, US), CSE (life sciences), ASA (sociology), GB/T 7714 (China), SIST 02 (Slovenia), and the institutional author-date guides used in Germany and Austria.

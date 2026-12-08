# Reference check checklist (any language, any profile)
> Script output labels (e.g. "CASADAS POR SIGLA OU NOME", "possível marcador de nota") are written in Portuguese by `verificar_citacoes.py`; match them as they appear.


Two phases. The local phase covers all references and uses no web. The web phase covers a sample, and the report states the coverage.

## 0. Profile table (build it before checking)

Fill this table from the profile file in `../../../shared/perfis/` and the institution's manual, if sent. It is the criterion for everything below.

| Element | Rule from the profile or manual | Source (file, section, edition) |
|---|---|---|
| In-text form (author-date, numeric, notes) | | |
| Author order and name form in the list | | |
| Order of the list (alphabetical, by appearance) | | |
| Emphasis of the container title (italic, bold, underline) | | |
| Date rules (year, access date, DOI vs URL) | | |
| Format per document type (book, chapter, article, thesis, report, dataset, legal, web) | | |
| Multiple works by one author in one year | | |

Where the profile does not regulate an item, write "not regulated" and do not flag it as an error.

## A. Local phase (all references)

Run `verificar_citacoes.py` (see SKILL.md, step 3). The output covers format, order, duplicates, years, and matching with the body. Confirm each flag by reading the entry. The script is a screen, not a verdict.

1. **Required fields present:** author, title, place, publisher, and year. For online sources: the access date and URL, or the DOI, as the profile requires.
2. **Year:** the year of publication of the edition cited. If the document has no publication date, record the access date and do not invent a year.
3. **Order:** by the first author's surname (or by the institution name, without a leading article), as the profile sets. Works by the same author: oldest to newest. Use the script's entry numbers to point to the correct position.
4. **Duplicates:** the same work listed twice, with or without small spelling differences. Compare the DOI and title.
5. **Matching with the body:** every reference is cited at least once, and every citation has an entry. The script matches by surname without accents, case, or suffix (Jr., Filho, Neto), and handles "et al." and year suffixes (2020a). It does not resolve entity acronyms. An acronym in the text with no match in the list is a pending item: check whether the acronym appears in a reference or the text.
6. **Emphasis, italics, spacing, alignment:** extracted text from `pdftotext` does not show these. Do not flag an error on that basis. Mark "check visually" and, where it matters, render the page: `pdftoppm -f N -l N -r 110 -png FILE.pdf /tmp/tcc/<name>/page`. Then open the image.

## B. Format per document type

Use the profile's rules recorded in section 0. The abnt/ folder holds the ABNT examples when the profile is ABNT.

## C. Source quality and currency

Flag with the reason. Applies to any field.

- **Blog, forum, social media, Wikipedia, AI-generated summary, commercial content page:** a problem in academic work. Suggest a primary or peer-reviewed source, or the underlying database.
- **Source more than 10 years older than the year of submission:** a warning, unless it is a classic or foundational work in the field. Justify the exception when you accept it.
- **Secondary source used where the primary is available:** flag it.
- **Technical documentation and institutional sites:** acceptable when they state the version and access date. Flag when those are missing.
- **Mix of sources:** check whether peer-reviewed articles, academic books, official data, and legislation predominate, as the work type requires. Warn if the mix is weak for the type.
- **Signs of fabrication:** an author or DOI that appears in no search, a title that does not exist, data that does not match the source. Raise it as a serious alert and ask the author to confirm.

## D. Web phase, by sample

**Sample size:** cover every suspect from the local phase and complete to the larger of 10 references or 30% of the total. Example: with 31 references and 3 suspects, the minimum is 10. If the suspects exceed that number, check all of them.

**Order for choosing the rest:** references with a DOI first; then journal articles; then databases and legislation; then books and others.

**Procedure per reference (up to 2 WebSearch and 1 WebFetch):**
1. If there is a DOI, WebFetch `https://doi.org/<DOI>` and ask for title, authors, year, and journal. Do not use the Crossref API or Crossref bibliographic search: Bash access is blocked, and the search returns unrelated results.
2. Without a DOI, WebSearch the exact title in quotes. If nothing matches, run a second search with author, year, and part of the title.
3. For a book or report, prefer the publisher's or the institution's catalogue, opened with WebFetch.
4. For a database or series, confirm that the URL and series exist and that the database name matches.
5. Compare title, authors, year, and place with the reference. Record the URL that proves it.

**Status per reference:**
- VERIFIED: exists and the data match. Record the URL.
- DATA MISMATCH: exists, but a field does not match. Record the field, the correct value, and the URL.
- NOT VERIFIED: no match in 2 searches, or the source is not accessible. Give the reason. Never classify as non-existent.

**Mandatory statement:** "Verified on the web: X of N references (P%). Suspects included: S. Criterion: [what was sampled]." Without this line the report is incomplete.

## E. Out of scope

Unsourced data or claims, paraphrase without citation, and copied passages belong to `verificar-integridade`. This check covers format and the matching of references and citations.

# Formatting report template

Fill the sections in this order and deliver in chat. Save to a file only if the user asks. Translate the headings to the output language. Keep norm names, codes, and quoted text unchanged. Delete empty sections except 1, 2, and 3.

**Profile used | edition | source | output language | thesis language:** [e.g. APA 7 | 2020 (confirmed) | APA Style site, checked 2026-12-08 | English | English] · If ABNT: [ABNT | NBR 14724:2024 with errata 2025 | ...]

---

## 1. Header
- **File checked:** name and format (DOCX or PDF). If PDF, say measures are approximate, the PDF keeps no styles, and DOCX remains preferable. Give the confidence of each measure used (exact, ±1 mm, estimated).
- **Institution manual:** sent (name it) or not sent. If not sent, say the check followed only the selected profile.
- **Reference date:** output of `date +%Y-%m-%d`. **Coverage:** how many standards were confirmed (e.g. "7 of 9 confirmed").
- **Page convention:** "p. X" is the physical PDF page. If the printed number differs, write "p. X (printed Y)". Without a PDF, cite the section and paragraph number (e.g. "section 2.1, §4").

## 2. Summary and score
- **Non-conformities:** X critical | Y major | Z minor.
- **Formatting score:** N/10, with the calculation.

Severity:
- **Critical:** prevents acceptance or regular reading (e.g. a required element is missing, no table of contents, wrong pagination in the body).
- **Major:** a rule breach that appears on many pages or in required elements (e.g. wrong margins throughout, block quotations without indent).
- **Minor:** an isolated deviation (e.g. one caption with wrong spacing, one table without a source line).

Score bands by the number of critical and major items:

| Situation | Band | Band ceiling |
|---|---|---|
| No critical and up to 3 major | 9 to 10 | 10 |
| No critical and more than 3 major | 7 to 8.9 | 8.9 |
| 1 or 2 critical | 5 to 6.9 | 6.9 |
| 3 or more critical | 0 to 4.9 | 4.9 |

Within the band: score = ceiling − 0.25 × major − 0.05 × minor, not below the band floor. Show the calculation. Fictitious example: 1 critical, 2 major, 3 minor gives band 5 to 6.9; 6.9 − 0.50 − 0.15 = 6.25.

## 3. The 10 most important problems
A table of up to 10 rows: critical first, then major, then minor.

| Severity | Location (page or section) | As found | Confidence | Required | Rule |
|---|---|---|---|---|---|
| Critical/Major/Minor | p. X or section Y | what the file shows, with the measured value if any | exact, ±1 mm, estimated (or "not measured") | the requirement as a value or rule | standard clause and edition status |

Rules:
- "As found" should give a measured value where possible (e.g. "left margin 2.5 cm").
- "Confidence" is the level of the measure behind the row. In DOCX, XML measures are "exact". In PDF, use the level `medir_pdf.py` gave. If the row has no measure, write "not measured" and say why.
- An "estimated" row never alone supports a critical finding. Render the page and check, or downgrade and say so.
- "Required" is the specific rule of the profile or manual, not a generic suggestion.
- If the rule comes from the institution manual, write "institution manual" in the Rule column with its name.
- If the rule changed after the thesis was written, write "changed in edition YYYY" in the Rule column.

## 4. Remaining items, grouped
Same table as section 3, grouped by type (structure, margins and font, contents, tables, citations, references, appendices). Do not repeat the 10 from section 3. If one type repeats many times, group it in one line (e.g. "all 12 table captions without source line: pp. 20, 22, ...").

## 5. Checklist summary
Reproduce the checklist items with ✅, ❌ or —, grouped by section:
- Structure and pagination (`references/checklist-general.md`, sections 1 to 6)
- Elements (`references/checklist-general.md`, sections 7 to 10; plus the profile folder if used)

✅ items appear only as a mark. ❌ items refer to the row in section 3 or 4.

## 6. Standards applied
| Standard | Edition in force | Status in the thesis | Relevant changes | Source |
|---|---|---|---|---|

## 7. Fix steps in Word
Include only the errors that appear in sections 3 and 4. For each, give numbered steps. Use the English Word menu names.

Reference steps (adapt values to the profile or manual):

**Margins.** Layout > Margins > Custom Margins. Enter the four values and choose "Apply to: Whole document".

**Paper size.** Layout > Size > choose the paper size required (or "More Paper Sizes").

**Body font and spacing.** Right-click the "Normal" style in the styles gallery > Modify. Set the font, size, and line spacing required, then apply the style to the body text.

**Heading styles (for the table of contents).** Select the heading, apply "Heading 1" from the styles gallery. Modify the style to the format the profile or manual requires. Use "Heading 2" and "Heading 3" for the next levels.

**Page numbering from the introduction.** Insert a "Next Page" section break before the introduction (Layout > Breaks > Next Page). In pre-textual sections, remove the page-number field in the header or footer (Insert > Page Number > Remove Page Numbers, for that section). Keep numbering continuous; do not restart unless the manual asks (Insert > Page Number > Format Page Numbers > Start at).

**Table of contents.** References > Table of Contents > Automatic Table. After fixing headings, right-click the table > Update Field > Update entire table.

**Block quotation (indent).** Select the paragraph > Home > Paragraph > Indentation Left, set the value the profile requires. Apply the spacing and smaller font the profile sets, without quotation marks.

**Figure or table caption.** References > Insert Caption. Choose Figure or Table and write the title. Place it above or below as the profile requires.

## 8. Next steps
One sentence: what the user should fix first, in order of severity. Do not offer content review.

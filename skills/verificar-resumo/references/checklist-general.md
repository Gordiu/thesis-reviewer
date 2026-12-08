# Abstract, summary and keywords checklist (any language, any profile)

Apply each item with a page or section. Format and count criteria come from the profile file or the institution's manual. If a point is not set by the profile, record it as a suggestion, not an error. The rules apply to any field of knowledge.

## A. Minimum content
- [ ] States the objective of the work.
- [ ] States the method or approach.
- [ ] States the main results.
- [ ] States the conclusion or contribution.
- [ ] Each missing item is reported with the section of the thesis where it exists, if it does.
- [ ] The requirement depends on the abstract type (see B). An indicative abstract, which only says what the work covers, does not fail for lacking results or conclusions. An informative abstract does.

## B. Form
- [ ] **Type:** informative or indicative. State which type the thesis uses and judge it against that type.
- [ ] **Single paragraph:** apply it if the profile sets it; otherwise record it as a recommendation.
- [ ] **Heading:** the abstract and summary headings in the spelling the manual requires. If no manual was sent, record "manual not sent".
- [ ] **Visual aspects (check visually):** heading bold, spacing, indent, font size. Extracted text does not show these. Render the page with `pdftoppm -f N -l N -r 110 -png FILE.pdf /tmp/tcc/<name>/page` and look at the image. Without rendering, mark "check visually" and do not conclude an error.

## C. Voice and tense
- [ ] Voice follows the rule the profile confirms. If the profile is silent on the point, record it as a suggestion, not an error.
- [ ] Tense is consistent within the abstract: completed actions in one tense, conclusions in one tense.
- [ ] First-person pronouns are an error only if the profile or manual requires impersonal form.

## D. Word count
Extract the text without layout, so lines join, and cut out the abstract:

```
pdftotext FILE.pdf /tmp/tcc/<name>/tcc-raw.txt
# then open tcc-raw.txt and note the first and last line of the abstract
sed -n '<start>,<end>p' /tmp/tcc/<name>/tcc-raw.txt | wc -w
```

- [ ] The count excludes the heading and the keyword line. Confirm that the cut started and ended in the right place by opening the passage.
- [ ] Record the method: what was included and excluded. State that the number is approximate (numbers and acronyms may count as words).
- [ ] Compare with the limit or range the profile confirms. If the profile sets no limit, write "not set by the profile" and use the manual, if any. Never invent a limit.

## E. Keywords
- [ ] **Quantity:** if the profile sets a number, compare. If not, write "not set by the profile". Use the institution manual if there is one; without it, only suggest.
- [ ] **Separator and format** (comma, semicolon, final punctuation, capitalisation): apply what the profile confirms; otherwise "EDITION NOT CONFIRMED" or "not set by the profile".
- [ ] **Relevance:** the terms match the content of the thesis.
- [ ] **Controlled vocabulary:** if the manual or the library names a thesaurus or list of descriptors, use it as the criterion. If not, say so.
- [ ] Keywords do not repeat the full title word for word.

## F. Second-language abstract and keywords
- [ ] The abstract in the second language exists, with the same structure and information as the main abstract, in the same order.
- [ ] The keywords in the second language match the number of the main-language keywords.
- [ ] The second-language abstract faithfully translates the main abstract: no claim exists in one language and not in the other. List each divergence.
- [ ] Terminology is correct for the field in the second language. Watch for false friends and loanword traps (e.g. Portuguese "atualmente" is "currently", not "actually"; "pretender" is "intend", not "pretend"; "eventualmente" is "possibly", not "eventually").
- [ ] Each term used in the second-language abstract is the one the field uses there.

## G. Consistency with the thesis
- [ ] Each objective, method, and result in the abstract appears in the body, with a page or section.
- [ ] Numbers in the abstract match the numbers in the results section.
- [ ] No promise in the abstract lacks support in the body.

## H. Reporting
For each non-compliant item, give: location (page or section), the problem, the evidence in the thesis, and the suggested correction. A correction of up to one sentence may be suggested. Rewrite a paragraph only on request.

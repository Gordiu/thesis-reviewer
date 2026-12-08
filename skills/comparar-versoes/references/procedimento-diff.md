# Version comparison procedure

## 1. Working folder and extraction

Create `/tmp/tcc/<new-version-name-without-extension>/` (for example `/tmp/tcc/final/`). All files of this comparison live there: the extracted texts, the copy of the script, and the output. Do not use fixed folders such as `/tmp/comparar/`.

Extract each version according to its format:

| Format | Command | File | How the script reads it |
|---|---|---|---|
| PDF | `pdftotext -layout version.pdf old.txt` | `.txt` | pages separated by form feed; cites "p. N" |
| DOCX | `pandoc --quiet version.docx -t markdown --wrap=none -o old.md` | `.md` | Word headings become lines starting with `#`, even with automatic numbering; cites "section X, §N" |

- Do not use `pandoc -t plain` for DOCX: it loses the headings and the script cannot find the sections.
- If one version is PDF and the other DOCX, the formatting will produce differences that are not about content. Say so in the scope and, if possible, use the same source for both.
- DOCX pages: only if you need a specific page, convert with `soffice --headless --convert-to pdf --outdir <folder> version.docx`, extract with `pdftotext -layout`, and locate the passage with `grep`. Cite "p. N (converted PDF)" and say in the scope that the pagination of the converted PDF may differ from the PDF delivered. If LibreOffice is unavailable, cite "section X, §N".
- Check the start of each text. If the table of contents is mixed into the body, note it; the script ignores dotted-leader contents lines with page numbers.

## 2. Run the script and check the output

Copy the script to the working folder and run it with `-I`:

```
cp <skill>/references/diff_secoes.py <folder>/
cd <folder> && python3 -I diff_secoes.py old.md new.md
```

Use `old.txt` and `new.txt` when the source is PDF. The output goes to the screen. Do not save a report to a file unless the user asks.

The script recognises headings in three ways: lines with `#` (DOCX); numbered lines such as `1 INTRODUCTION` or `2.1 Related work` with no full stop after the number; and common unnumbered headings (abstract, introduction, method, discussion, conclusions, references, appendix, annex, and their equivalents in other languages), with or without accents and in any letter case. If it finds fewer than three sections in one version, it warns and compares the whole document by paragraph.

Check the output before classifying:

- **Paragraph-mode warning:** the script found fewer than three sections in one version. Record this in the scope.
- **Recognised sections:** compare them with the table of contents. If a heading is missing, correct its line in the extracted text (add `#` or put the heading on its own line) and run again.
- **Section present in only one version:** confirm before reporting it as removed or added. It may be a different spelling of the heading.
- **Missing parts:** a missing table of contents or reference list in one version is not an error. Record "not applicable" in the scope.
- **Possible empty citations:** the script marks citations left with no author or text (e.g. "according to , the monopoly"). Read the page to confirm.
- **Lines starting with a number:** these may be read as headings. Check them against the list of sections.
- **Text differences:** the comparison ignores extra spaces and Markdown markup. Each change shows context, with the old text in `[-old-]` and the new in `{+new+}`.

## 3. Read before classifying

- For each difference you will report, read the full text of both versions at the location indicated. The output shows only the changed fragment and can hide the context.
- In PDF, a long paragraph may appear as a single block, because the extraction does not always separate paragraphs. Read the whole passage.

## 4. Classify the requested corrections

For each correction in the list, find the matching passage in the new version, and confirm in the old version that it was different.

| Status | When to use it |
|---|---|
| Met | The requested change is in the new version, with the page indicated, and covers what was asked. If the change created a new error, record the error in section 6 of the report. |
| Partly met | Only part of the request was done, or the change is vague. Say what is missing. |
| Not met | The passage is the same as in the old version. |
| Regression | The new version worsened the passage or deleted what was correct (for example, a long quotation removed instead of reformatted). Also counts as a new error. |
| Not located | The passage could not be found in either version. Say what was searched. |

## 5. Look for side effects

- A reference that left the reference list but is still cited in the body: search for the surname and year in the new version. Only if the version has a reference list.
- Figures, tables, or boxes whose numbering skips or repeats: list the captions in order.
- A table of contents that does not match the body headings: compare its titles with the headings recognised by the script. Only if the version has a table of contents.
- Empty citations: confirm those found by the script, and say whether they already existed in the old version.
- Unrequested change in an approved passage: record the page and the difference, without judging whether it is better.

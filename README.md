# Constitution of India: clean, machine-readable text

The full Constitution of India as plain files: one Markdown file per Article, plus a single JSON file. Made for people, search tools and AI agents.

> **Unofficial copy.** Built from the government PDF. Always check important text against the official source.

## For AI agents and developers

Fetch any Article directly, no API key needed:

```
https://raw.githubusercontent.com/raksidehigh/constitution-of-india/main/articles/article-21.md
https://raw.githubusercontent.com/raksidehigh/constitution-of-india/main/articles/article-21A.md
```

- [`data/index.json`](data/index.json): number, title, Part and file path of every Article and Schedule (small; start here).
- [`data/constitution.json`](data/constitution.json): everything in one file.
- [`AGENTS.md`](AGENTS.md): how AI agents should fetch, quote and cite the text. [`llms.txt`](llms.txt) is a short map of the repo.
- For the history behind the text (all 107 amendments, landmark judgments, the Constituent Assembly), see **[The Republic Archive](https://www.therepublicarchive.com)**, which is built on this data.

## Version

| | |
|---|---|
| Text as on | **12 December 2026** |
| Amendments included | up to the **Constitution (One Hundred and Seventh Amendment) Act, 2026** |
| Also includes | Kerala (Alteration of Name) Act, 2026 ("Keralam") |
| Base text | "The Constitution of India 2026 (English Version)", Legislative Department, Ministry of Law and Justice, legislative.gov.in (uploaded 15/10/2026, text as on 10 September 2026) |
| Later changes | Applied from the official Gazette text. See [Updates since the base text](#updates-since-the-base-text). |

## What's inside

```
preamble.md
articles/article-1.md … article-395.md      506 files (incl. 21A, 243ZH, 371-I, 371J …)
schedules/schedule-01.md … schedule-12.md
data/constitution.json                      everything in one file
scripts/build.py                            PDF → these files (first build)
scripts/render.py                           data/constitution.json → the Markdown files
scripts/amendments/                         one script per amendment applied after the base PDF
scripts/check_against_pdf.py                checks the output against the PDF text
scripts/stats.py                            quick sanity checks
scripts/make_index.py                       writes data/index.json
data/index.json                             lookup table: number, title, Part, path
AGENTS.md, llms.txt                         guides for AI agents
```

**Counts:** 26 Parts, 506 Articles (35 of them omitted), 12 Schedules, 3 Appendices, 783 amendment footnotes.

## How an Article looks

```markdown
# Article 21A. Right to education

*Part III · Right to Freedom*

The State shall provide free and compulsory education to all children of the age of six to fourteen years in such manner as the State may, by law, determine.]

---

[^25]: Ins. by the Constitution (Eighty-sixth Amendment) Act, 2002, s. 2 (w.e.f. 1-4-2010).
```

- `[^25]` marks text changed by an amendment. The note at the bottom says which Act changed it, and when.
- Square brackets `[ … ]` show where amended text starts and ends, the same as in the official book.
- `***` means words were removed by an amendment (also as in the book).

## JSON shape

```json
{
  "meta": { "as_on": "12 December 2026", "counts": { "articles": 506 } },
  "preamble": "WE, THE PEOPLE OF INDIA, …",
  "parts": [ { "number": "III", "title": "Fundamental Rights", "footnotes": [] } ],
  "articles": [
    {
      "number": "21",
      "title": "Protection of life and personal liberty",
      "part": "III",
      "chapter": null,
      "heading": "Right to Freedom",
      "page": 42,
      "omitted": false,
      "text": "No person shall be deprived of his life or personal liberty except according to procedure established by law.",
      "footnotes": []
    }
  ],
  "schedules": [ { "number": 1, "name": "First Schedule", "text": "…", "footnotes": [] } ],
  "appendices": [ { "number": "I", "text": "…", "footnotes": [] } ]
}
```

In `text`, each line is one clause or sub-clause: `(1)`, `(a)`, `(i)`, `Provided that…`, and so on.

## How it was checked

- Every Article number matches the official **Contents** list at the front of the book. Nothing is missing and the order is the same.
- 98.8% of 8-word chunks in the Article text match the PDF text exactly. The rest are chunks that cross a page break, where the PDF puts footnotes in the middle of the sentence.
- Every footnote marker has its footnote text.

## Known limits (v1)

- **Schedule tables are flattened.** Tables in the First Schedule (state names / territories), the Seventh Schedule lists and Appendix I (enclave tables) come out as plain text, and some columns run together. The Articles are not affected.
- **Article 238** is not printed in the book at all, because the whole of Part VII was omitted. It is kept here as an "omitted" placeholder.
- One footnote in Appendix I ("Corrected vide …") is not linked to a spot in the text.
- The Preface of the source PDF wrongly calls it the "diglot" edition. That is a mistake in the source file and doesn't affect the text.

## Contributing

- **Found a mistake?** Open an issue using the **Text error** form.
- **A new amendment is out?** Open an issue using the **New amendment** form.

## License

- Code in `scripts/`: MIT. See [LICENSE](LICENSE).
- The Constitution text is from the Legislative Department, Ministry of Law and Justice, Government of India. It is not covered by the MIT license.

## Rebuild from the PDF

```bash
pip install pymupdf
python3 scripts/build.py constitution.pdf out/
pdftotext constitution.pdf raw.txt            # from poppler-utils
python3 scripts/check_against_pdf.py out/constitution.json raw.txt
```

## Updates since the base text

| Act | Assent | In force | What changed |
|---|---|---|---|
| Constitution (One Hundred and Seventh Amendment) Act, 2026 | 12 Dec 2026 | 12 Dec 2026 | Articles 54, 55, 81, 82, 170, 330, 332; Article 334A replaced. Lok Sabha up to 815 + 35 seats, State Assemblies up to 650, census references moved to 2051, new rules for women's reservation. Source: Gazette of India, Extraordinary, Part II, Section 1, No. 53, 12 Dec 2026. |

## Updating when a new amendment becomes law

`data/constitution.json` is the source of truth. The Markdown files are generated from it.

1. Get the Amendment Act's official text (Gazette of India / legislative.gov.in).
2. Add a script `scripts/amendments/aNNN_YEAR.py` that makes each change exactly as the Act says. Copy `a107_2026.py` as a template: every change names the exact old words and stops if they aren't found exactly once.
3. Add a footnote for every change in the official style: `Subs. by the Constitution (… Amendment) Act, YEAR, s. N, for “old words” (w.e.f. D-M-YYYY).`
4. Run `python3 scripts/amendments/aNNN_YEAR.py && python3 scripts/render.py`.
5. Update the Version table and "Updates since the base text" above.
6. One commit per amendment, then a new release. `git log` becomes the amendment history.

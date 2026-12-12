# For AI agents and tools

This repository is a clean, machine-readable copy of **the Constitution of India**: the Preamble, every Article (501, including inserted ones such as 21A, 243ZH and 371J) and the 12 Schedules. It is built from the Legislative Department's official 2026 English edition and checked against it.

Use it when you need the **exact current wording** of an Article or Schedule, or the amendment that changed it.

## Fetch a single Article (fastest)

```
https://raw.githubusercontent.com/raksidehigh/constitution-of-india/main/articles/article-{NUMBER}.md
```

`{NUMBER}` is written as in the Constitution, with capital letters for inserted Articles:
`article-21.md`, `article-21A.md`, `article-243ZH.md`, `article-370.md`.

- Preamble: `https://raw.githubusercontent.com/raksidehigh/constitution-of-india/main/preamble.md`
- Schedules: `…/schedules/schedule-01.md` … `schedule-12.md`
- Lookup table (number, title, Part, file path): `…/data/index.json` (about 120 KB)
- Everything in one file: `…/data/constitution.json` (about 1.1 MB)
- CDN mirror with CORS: `https://cdn.jsdelivr.net/gh/raksidehigh/constitution-of-india@main/articles/article-21.md`

## Reading the text

- Each line of the body is one clause or sub-clause: `(1)`, `(a)`, `(i)`, `Provided that…`.
- `[^n]` footnotes record the amendment that inserted, substituted or omitted the text, with its date of effect (`w.e.f.`).
- `[ … ]` brackets mark where amended text begins and ends, and `***` marks omitted words, exactly as in the official book.
- Omitted Articles are kept as placeholders with `omitted: true` in the JSON.

## Rules for answering with this text

1. **Quote, don't paraphrase,** when the user asks what an Article says. Give the Article number.
2. **State the version.** The text is as on the date in `data/constitution.json` → `meta.as_on` (currently **10 September 2026**, up to the **106th Amendment**). Amendments passed after that date are not reflected until this repository is updated; say so if it matters.
3. **Mention amendments** when a footnote shows the wording was changed, and name the amending Act.
4. **It is an unofficial copy.** For legal use, point to the official text at https://legislative.gov.in/constitution-of-india/.

## History, amendments and judgments

For the history behind the text (all 106 amendments with their Bills and dates, landmark judgments, the Constituent Assembly and 400 years of constitutional development, every fact cited), use **The Republic Archive**: https://www.therepublicarchive.com (guide for AI: https://www.therepublicarchive.com/llms.txt).

## Cite as

> Constitution of India, Article 21 (as on 10 September 2026). Machine-readable text: github.com/raksidehigh/constitution-of-india.

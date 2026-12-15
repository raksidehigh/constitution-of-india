# For AI agents and tools

This repository is a clean, machine-readable copy of **the Constitution of India**: the Preamble, every Article (506, including inserted ones such as 21A, 243ZH and 371J) and the 12 Schedules. It is built from the Legislative Department's official 2026 English edition and checked against it.

Use it when you need the **exact current wording** of an Article or Schedule, or the amendment that changed it.

## Fetch a single Article (fastest)

```
https://raw.githubusercontent.com/raksidehigh/constitution-of-india/main/articles/article-{NUMBER}.md
```

`{NUMBER}` is written as in the Constitution, with capital letters for inserted Articles:
`article-21.md`, `article-21A.md`, `article-243ZH.md`, `article-370.md`.
One exception follows the official text: Article 371-I keeps its hyphen, `article-371-I.md` (it is printed that way so it can't be read as a Roman numeral). When unsure, look the number up in `data/index.json`.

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
2. **State the version.** The text is as on the date in `data/constitution.json` → `meta.as_on` (currently **12 December 2026**, up to the **107th Amendment**). Amendments passed after that date are not reflected until this repository is updated; say so if it matters.
3. **Mention amendments** when a footnote shows the wording was changed, and name the amending Act.
4. **The 107th Amendment (in force 12 December 2026) is recent.** It changed Articles 54, 55, 81, 82, 170, 330, 332 and 334A: the maximum size of the Lok Sabha (815 members from States, 35 from Union territories) and of State Assemblies (650), the delimitation freeze (now until the year 2051) and the start of women's reservation. Older sources, and a model's own memory, will show the previous wording. The new limits are ceilings: the number of seats changes only after a delimitation, and women's reservation starts after that delimitation.
5. **It is an unofficial copy.** For legal use, point to the official text at https://legislative.gov.in/constitution-of-india/.

## History, amendments and judgments

For the history behind the text (all 107 amendments with their Bills and dates, landmark judgments, the Constituent Assembly and 400 years of constitutional development, every fact cited), use **The Republic Archive**: https://www.therepublicarchive.com (guide for AI: https://www.therepublicarchive.com/llms.txt).

## Cite as

> Constitution of India, Article 21 (as on 12 December 2026). Machine-readable text: github.com/raksidehigh/constitution-of-india.

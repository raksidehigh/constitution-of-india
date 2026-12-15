"""
Turn the official Constitution of India PDF into clean, structured data.

Usage:  python3 build.py <constitution.pdf> <output_dir>

What it does, in plain steps:
  1. Read every line of the PDF together with its font size, style and position.
  2. Throw away page junk: running headers, page numbers.
  3. Separate footnotes (smaller font at the page bottom) from the main text.
  4. Replace the tiny footnote numbers in the text with global markers like [^12].
  5. Join lines back into paragraphs.
  6. Cut the text into Preamble, Parts, Chapters, Articles, Schedules, Appendices.
  7. Check the Articles against the official Contents list at the front of the book.
  8. Write constitution.json + one Markdown file per Article and Schedule.
"""
import json
import re
import sys
from pathlib import Path

import pymupdf

PDF, OUT = Path(sys.argv[1]), Path(sys.argv[2])
doc = pymupdf.open(PDF)

HEADER_Y = 100          # anything above this line is the running page header
DASH = "—"


def norm(t):
    """Fix odd characters Word puts in the PDF."""
    t = t.replace("\u2013\u2013", DASH).replace("\uf02a", "*").replace("⎯", DASH).replace("―", DASH).replace(" ", " ")
    return t


SMALL_WORDS = {"of", "the", "and", "in", "to", "for", "with", "by", "on", "or", "a", "an", "as", "at", "etc.",
               "its", "between", "within", "under", "relating"}


def nice_title(t):
    """'LANGUAGE OF THE UNION' -> 'Language of the Union'."""
    words = t.lower().split()
    cap = lambda w: "-".join(p[:1].upper() + p[1:] for p in w.split("-"))
    return " ".join(w if (i and w in SMALL_WORDS) else cap(w) for i, w in enumerate(words))


def span_style(s):
    return {"bold": bool(s["flags"] & 16), "italic": bool(s["flags"] & 2)}


# ---------------------------------------------------------------- 1. find page ranges
def find_page(text, start=0):
    for i in range(start, len(doc)):
        if text in doc[i].get_text():
            return i
    raise SystemExit(f"could not find: {text}")


BODY_START = find_page("WE, THE PEOPLE OF INDIA", 20)
CONTENTS_START = find_page("CONTENTS", 1)

# ---------------------------------------------------------------- 7a. official contents list
def contents_articles():
    """Read the Contents pages: returns [(number, title)] in book order."""
    rows = []
    for pno in range(CONTENTS_START, BODY_START):
        cur = None
        for b in doc[pno].get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                t = norm("".join(s["text"] for s in l["spans"])).strip()
                if not t:
                    continue
                x = l["bbox"][0]
                m = re.fullmatch(r"\[?(\d+[A-Z]*(?:-[A-Z]+)?)\.?\s*(.*)", t)
                if m and 84 <= x <= 112:
                    cur = [m.group(1), m.group(2)]
                    rows.append(cur)
                elif cur is not None and x >= 150 and not re.match(r"^(PART|CHAPTER|SCHEDULE)", t):
                    # title text sits in a second column, maybe over several lines
                    if cur[1] and cur[1].endswith(("." , ".]")) and x > 200:
                        continue
                    cur[1] = (cur[1] + " " + t).strip()
                else:
                    cur = None
    clean = []
    seen = set()
    for num, title in rows:
        if num in seen:
            continue
        seen.add(num)
        title = re.sub(r"\s+", " ", title).strip().rstrip("]").strip()
        clean.append((num, title))
    return clean


EXPECTED = contents_articles()
# The contents page writes some numbers with a hyphen ("243-I", "243Z-O", "371-I") so they can't be
# read as Roman numerals; the body may print them without it ("243I"). Compare without hyphens.
def num_key(n):
    return n.replace("-", "")


EXPECTED_NUMS = [num_key(n) for n, _ in EXPECTED]

# ---------------------------------------------------------------- 2-5. lines -> paragraphs
footnotes = {}          # global id -> text
fn_page = {}            # global id -> page it was printed on
fn_counter = 0
paras = []              # list of dicts: text, x, page, kind hints


def marker_parts(s, body_size):
    """A tiny superscript like '3', '**', '2***' or '21.' (= note 2 + paragraph '1.').
    Returns (lead, rest) or None."""
    t = norm(s["text"]).strip()
    if not t or s["size"] >= body_size - 3:
        return None
    m = re.fullmatch(r"(\d+|\*+)([\*\.\d\s]*)", t)
    return (m.group(1), m.group(2)) if m else None


def is_marker(s, body_size):
    return marker_parts(s, body_size) is not None


for pno in range(BODY_START, len(doc)):
    page = doc[pno]
    lines = []
    sizes = {}
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            sp = [s for s in l["spans"] if s["text"].strip()]
            if not sp:
                continue
            for s in sp:
                sizes[round(s["size"], 1)] = sizes.get(round(s["size"], 1), 0) + len(s["text"])
            lines.append(l)
    if not lines:
        continue
    big_sizes = {k: v for k, v in sizes.items() if k >= 13.5}
    body_size = max(big_sizes or sizes, key=(big_sizes or sizes).get)
    lines.sort(key=lambda l: l["bbox"][1])
    # put pieces that sit on the same printed row (within 4pt) in left-to-right order
    clustered, row_y = [], None
    for l in lines:
        if row_y is None or abs(l["bbox"][3] - row_y) > 4:
            row_y = l["bbox"][3]
        clustered.append((row_y, l["bbox"][0], l))
    lines = [l for _, _, l in sorted(clustered, key=lambda t: (t[0], t[1]))]
    # justified text sometimes comes out as several "lines" on the same row: merge them
    rows = []
    for l in lines:
        if rows and abs(rows[-1]["bbox"][3] - l["bbox"][3]) < 4 and l["bbox"][0] > rows[-1]["bbox"][2] - 2:
            rows[-1]["spans"] = rows[-1]["spans"] + [dict(l["spans"][0], text=" ")] + l["spans"]
            rows[-1]["bbox"] = (rows[-1]["bbox"][0], rows[-1]["bbox"][1], l["bbox"][2], l["bbox"][3])
        else:
            rows.append({"bbox": tuple(l["bbox"]), "spans": list(l["spans"])})
    lines = rows

    page_map = {}       # footnote number on this page -> global id
    body_lines, fn_lines = [], []
    in_notes = False
    # numbers that appear as tiny superscripts on this page: only these can start footnotes
    page_markers = set()
    for l in lines:
        for s in l["spans"]:
            mp = marker_parts(s, body_size)
            if mp:
                page_markers.update(mp[0][:k] for k in range(1, len(mp[0]) + 1))
    for l in lines:
        sp = [s for s in l["spans"] if s["text"].strip()]
        text = norm("".join(s["text"] for s in l["spans"])).strip()
        y, x = l["bbox"][1], l["bbox"][0]
        if y < HEADER_Y and (re.fullmatch(r"\d+", text) or "THE CONSTITUTION OF INDIA" in text
                             or re.fullmatch(r"\(.*\)", text) or re.fullmatch(r"\d+\s+THE CONSTITUTION OF INDIA", text)):
            continue                                    # running header
        if y > 720 and re.fullmatch(r"\d+", text):
            continue                                    # page number
        sized = [s["size"] for s in sp if not is_marker(s, body_size) and re.search(r"\w", norm(s["text"]))]
        big = max(sized) if sized else 0
        small = body_size - 3.6 < big < body_size - 0.8
        mm = re.match(r"^(\d+)(?:\.\s*|\s)|^(\*+)", text)
        if small and x < 105 and mm and (mm.group(2) or mm.group(1) in page_markers):
            in_notes = True                             # first footnote of the page
        if in_notes:
            fn_lines.append((x, text, l))
        else:
            body_lines.append((x, y, l, sp))

    # footnotes of this page
    cur = None
    start_x = None
    for x, text, l in fn_lines:
        nxt = str(sum(1 for k in page_map if k.isdigit()) + 1)
        m = re.match(r"^(" + nxt + r")(?:\.\s*|\s+)(.*)", text) or re.match(r"^(\*+)\s*(.*)", text)
        if m and x < 105 and (start_x is None or x <= start_x + 4):
            start_x = start_x if start_x is not None else x
            gid = fn_counter = fn_counter + 1
            page_map[m.group(1)] = gid
            footnotes[gid] = m.group(2).strip()
            fn_page[gid] = pno + 1
            cur = gid
        elif cur is not None:
            footnotes[cur] += " " + text
        else:
            # footnote continued from the previous page
            if footnotes:
                last = max(footnotes)
                footnotes[last] += " " + text

    # the page's left margin = the most common starting x of body lines
    wide = sorted(round(l["bbox"][0]) for x, _, l, _ in body_lines if l["bbox"][2] - l["bbox"][0] > 380)
    margin = wide[len(wide) // 10] if wide else 80      # left edge of full-width lines

    # body text
    stars_done = set()
    for x, y, l, sp in body_lines:
        parts, bold_chars, ital_chars, total = [], 0, 0, 0
        for s in l["spans"]:
            t = norm(s["text"])
            mp = marker_parts(s, body_size)
            if mp:
                lead, rest = mp
                n = lead
                if lead.isdigit():
                    n = next((lead[:k] for k in range(len(lead), 0, -1) if lead[:k] in page_map), lead)
                rest = lead[len(n):] + rest
                if n not in page_map:          # marker whose note is on the page we haven't read
                    fn_counter += 1
                    page_map[n] = fn_counter
                    footnotes[fn_counter] = ""
                    fn_page[fn_counter] = pno + 1
                parts.append(f"[^{page_map[n]}]" + rest)
                continue
            parts.append(t)
            if t.strip():
                total += len(t.strip())
                if s["flags"] & 16:
                    bold_chars += len(t.strip())
                if s["flags"] & 2:
                    ital_chars += len(t.strip())
        text = re.sub(r"\s+", " ", "".join(parts)).strip()
        for key in sorted((k for k in page_map if k.startswith("*") and k not in stars_done), key=len, reverse=True):
            pat = r"(?<!\*)" + re.escape(key) + r"(?!\*)"
            if re.search(pat, text):
                text = re.sub(pat, f"[^{page_map[key]}]", text, count=1)
                stars_done.add(key)
        if not text:
            continue
        first_real = next((s for s in sp if not is_marker(s, body_size)), sp[0])
        paras.append({
            "text": text, "x": x, "page": pno + 1, "margin": margin,
            "bold_start": bool(first_real["flags"] & 16),
            "all_bold": bold_chars == total,
            "all_italic": ital_chars == total,
        })

# join lines into paragraphs: a line at the left margin continues the one before it
LABEL_RE = re.compile(r"^(?:\[\^\d+\])*[\[\s\"“*]*(?:\(\d+[A-Z]*\)|\([a-z]{1,3}\)|\([ivxl]+\)|\d+[A-Z]*(?:-[A-Z]+)?\.\s|Provided|Explanation|Note|PART |CHAPTER )")
def is_heading(p):
    plain = re.sub(r"\[\^\d+\]", "", p["text"]).strip("[] ")
    return p["x"] > 180 and len(plain) < 90 and (p["all_bold"] or plain.isupper() or p["all_italic"])


joined = []
for p in paras:
    starts_new = (not joined
                  or LABEL_RE.match(p["text"]) is not None                     # (1), (a), (ii), 12., Provided…
                  or is_heading(p) or is_heading(joined[-1])                              # centred headings
                  or p["all_italic"] or joined[-1]["all_italic"]
                  or (p["x"] > max(p["margin"], 80) + 8 and joined[-1]["text"].rstrip().endswith((".", ":", ";", DASH, "]", ".”", "—", ")"))))
    if starts_new:
        joined.append(dict(p))
    else:
        prev = joined[-1]
        sep = "" if prev["text"].endswith(("-", DASH)) and not prev["text"].endswith(" -") else " "
        prev["text"] += sep + p["text"]
        prev["all_bold"] = prev["all_bold"] and p["all_bold"]

# ---------------------------------------------------------------- 6. structure
ORD = ["FIRST", "SECOND", "THIRD", "FOURTH", "FIFTH", "SIXTH", "SEVENTH", "EIGHTH",
       "NINTH", "TENTH", "ELEVENTH", "TWELFTH"]
SCHED_RE = re.compile(r"^(?:\[\^\d+\])?\[?(" + "|".join(ORD) + r") SCHEDULE\]?(.*)$")
PART_RE = re.compile(r"^(?:\[\^\d+\])*\s*\[?PART ([IVXL]+[A-C]?)\]?$")
CHAP_RE = re.compile(r"^(?:\[\^\d+\])?\[?CHAPTER ([IVXL]+[A-Z]?)\.?\s*" + DASH + r"?\s*(.*)$")
APPX_RE = re.compile(r"^APPENDIX ([IVX]+)$")
ART_RE = re.compile(r"^((?:\[\^\d+\])*)\s*\[?(\d+[A-Z]*(?:-[A-Z]+)?)\.\s*(.*)$")

preamble, articles, schedules, appendices, parts = [], [], [], [], []
mode = "preamble"
cur_part = cur_chapter = None
cur_sub = None
cur = None
expect_i = 0
skipped_nums = []
last_was_chapter = False
last_was_sub = False
last_was_part_title = False
pending_part_title = False


def new_article(num, rest, page, lead_markers):
    title, body = rest, ""
    if DASH in rest:
        title, body = rest.split(DASH, 1)
    return {
        "number": num,
        "title": title.strip().strip("[]").strip().rstrip("."),
        "part": cur_part["number"] if cur_part else None,
        "chapter": cur_chapter,
        "heading": cur_sub,
        "page": page,
        "paragraphs": [body.strip()],
        "raw_first": (lead_markers + " " if lead_markers else "") + f"{num}. {rest}",
    }


for p in joined:
    t = p["text"]

    if mode in ("articles", "schedules") and SCHED_RE.match(t) and "395" in EXPECTED_NUMS[:expect_i]:
        mode = "schedules"
        cur = {"number": ORD.index(SCHED_RE.match(t).group(1)) + 1,
               "name": SCHED_RE.match(t).group(1).title() + " Schedule",
               "page": p["page"], "paragraphs": [SCHED_RE.match(t).group(2).strip()], "heading_src": t}
        schedules.append(cur)
        continue
    if mode == "schedules" and APPX_RE.match(t):
        mode = "appendices"
    if mode == "appendices" and APPX_RE.match(t):
        cur = {"number": APPX_RE.match(t).group(1), "page": p["page"], "paragraphs": []}
        appendices.append(cur)
        continue

    if mode in ("preamble", "articles"):
        m = PART_RE.match(t)
        if m and p["x"] > 150:
            mode = "articles"
            cur_part = {"number": m.group(1), "title": "", "page": p["page"], "notes_src": [t]}
            parts.append(cur_part)
            cur_chapter = cur_sub = None
            pending_part_title = True
            continue
        if pending_part_title:
            pending_part_title = False
            if p["x"] > 120 and not ART_RE.match(t):
                cur_part["title"] = nice_title(re.sub(r"\[\^\d+\]|\*+|[\[\]]", "", t).strip(". "))
                cur_part["notes_src"].append(t)
                last_was_part_title = True
                continue
        if last_was_part_title and p["x"] > 120 and not CHAP_RE.match(t) and re.sub(r"\[\^\d+\]|[^A-Za-z]", "", t).isupper():
            cur_part["title"] = nice_title(cur_part["title"] + " " + re.sub(r"\[\^\d+\]|\*+|[\[\]]", "", t).strip(". "))
            cur_part["notes_src"].append(t)
            continue
        last_was_part_title = False
        if last_was_chapter and t.isupper() and p["x"] > 150:
            cur_chapter += " " + nice_title(t)
            continue
        last_was_chapter = False
        m = CHAP_RE.match(t)
        if m and p["x"] > 100:
            last_was_chapter = True
            chap_title = nice_title(re.sub(r"\[\^\d+\]", "", m.group(2)).strip(" []"))
            cur_chapter = f"Chapter {m.group(1)}" + (f" — {chap_title}" if chap_title else "")
            cur_part["notes_src"].append(t)
            cur_sub = None
            continue
        if mode == "preamble":
            if t not in ("THE CONSTITUTION OF INDIA", "P REAMBLE", "PREAMBLE"):
                preamble.append(t)
            continue
        prev_sub, last_was_sub = last_was_sub, False
        m = ART_RE.match(t)
        window = EXPECTED_NUMS[expect_i:expect_i + 3]
        if m and num_key(m.group(2)) in window:
            # numbers we jumped over are printed nowhere in the body (e.g. Part VII, art. 238)
            for skipped in window[:window.index(num_key(m.group(2)))]:
                empty_parts = [pt["number"] for pt in parts[:-1] if not any(x["part"] == pt["number"] for x in articles)]
                articles.append({"number": skipped, "title": "", "part": empty_parts[-1] if empty_parts else cur_part["number"],
                                 "chapter": None, "heading": None, "page": None,
                                 "paragraphs": [], "raw_first": f"{skipped}. [Not printed]—Omitted along with the whole Part (see the Part's footnote)."})
                skipped_nums.append(skipped)
            expect_i += window.index(num_key(m.group(2))) + 1
            cur = new_article(m.group(2), m.group(3), p["page"], m.group(1))
            articles.append(cur)
            continue
        # italic centred sub-heading like "Right to Equality"
        if p["all_italic"] and p["x"] > 100 and len(t) < 120 and not LABEL_RE.match(t):
            piece = re.sub(r"\[\^\d+\]", "", t).strip("[] ")
            cur_sub = (cur_sub + " " + piece) if prev_sub else piece
            last_was_sub = True
            if cur_part: cur_part["notes_src"].append(t)
            continue
        if cur is not None:
            cur["paragraphs"].append(t)
        continue

    if cur is not None:
        cur["paragraphs"].append(t)

# ---------------------------------------------------------------- 7b. checks
problems = []
if expect_i != len(EXPECTED_NUMS):
    problems.append(f"only matched {expect_i} of {len(EXPECTED_NUMS)} articles; next expected {EXPECTED_NUMS[expect_i]}")

used = set()
def collect_notes(texts):
    ids = []
    for t in texts:
        for g in re.findall(r"\[\^(\d+)\]", t):
            g = int(g)
            if g not in ids:
                ids.append(g)
    used.update(ids)
    return [{"id": g, "text": re.sub(r"\s+", " ", footnotes.get(g, "")).strip()} for g in ids]


def finish_article(a, title_lookup):
    after_first = a["paragraphs"][1:]          # paragraph 0 is the rest of the heading line
    a["paragraphs"] = [x for x in a["paragraphs"] if x]
    first = a.pop("raw_first")
    short = len(" ".join(a["paragraphs"])) < 400
    whole = first + " " + " ".join(after_first)
    a["omitted"] = (short and bool(re.search(r"Omitted|\bsubs\. by articles", whole))) or a["number"] in skipped_nums
    official = title_lookup.get(num_key(a["number"]))
    title = re.sub(r"\[\^\d+\]", "", official or a["title"]).strip(" []")
    title = re.sub(r"\s*[.\]]*\s*" + DASH + r"\s*Omitted.*$", "", title).strip(" []")
    if title.endswith(".") and not title.endswith("etc."):
        title = title[:-1]
    a["title"] = title.strip(" []") or "Omitted"
    if a["omitted"]:
        whole = re.sub(r"\s+", " ", whole)
        note = whole.split(DASH, 1)[1] if DASH in whole else ""
        a["paragraphs"] = [re.sub(r"^\s*Omitted", "Omitted", note).strip(" ]") or "Omitted."]
    a["text"] = "\n".join(a["paragraphs"])
    a["footnotes"] = collect_notes([first] + a["paragraphs"])
    a["source_first_line"] = first
    del a["paragraphs"]
    return a


titles = {num_key(n): t for n, t in EXPECTED}
articles = [finish_article(a, titles) for a in articles]
for pt in parts:
    pt["footnotes"] = collect_notes(pt.pop("notes_src"))
preamble_notes = collect_notes(preamble)
for s in schedules + appendices:
    s["text"] = "\n".join(s.pop("paragraphs"))
    s["footnotes"] = collect_notes([s.pop("heading_src", ""), s["text"]])

unlinked = [g for g in footnotes if g not in used and footnotes[g].strip()]
if unlinked:
    problems.append(f"{len(unlinked)} footnotes never referenced in text: {[(g, fn_page[g], footnotes[g][:50]) for g in unlinked[:8]]}")
empty_notes = [g for g in used if not footnotes.get(g, "").strip()]
if empty_notes:
    problems.append(f"{len(empty_notes)} footnote markers have no footnote text: {[(g, fn_page[g]) for g in sorted(empty_notes)]}")

meta = {
    "title": "The Constitution of India",
    "as_on": "10 September 2026",
    "amendments_included_up_to": "The Constitution (One Hundred and Sixth Amendment) Act, 2023",
    "also_includes": ["The Kerala (Alteration of Name) Act, 2026 (18 of 2026)"],
    "source": "Legislative Department, Ministry of Law and Justice — 'The Constitution of India 2026 (English Version)', uploaded 15/10/2026, legislative.gov.in",
    "note": "Unofficial machine-readable copy. Always check against the official PDF.",
    "counts": {"parts": len(parts), "articles": len(articles),
               "articles_omitted": sum(a["omitted"] for a in articles),
               "schedules": len(schedules), "appendices": len(appendices),
               "footnotes": len(used)},
}

OUT.mkdir(parents=True, exist_ok=True)
data = {"meta": meta, "preamble": "\n".join(preamble), "preamble_footnotes": preamble_notes, "parts": parts,
        "articles": articles, "schedules": schedules, "appendices": appendices}
(OUT / "constitution.json").write_text(json.dumps(data, ensure_ascii=False, indent=2))

# ---------------------------------------------------------------- 8. markdown files
def md_notes(notes):
    return "".join(f"[^{n['id']}]: {n['text']}\n" for n in notes)


adir = OUT / "articles"
adir.mkdir(exist_ok=True)
for a in articles:
    head = f"# Article {a['number']}. {a['title']}\n\n"
    where = " · ".join(x for x in [f"Part {a['part']}" if a["part"] else "", a["chapter"] or "", a["heading"] or ""] if x)
    body = f"*{where}*\n\n" if where else ""
    body += ("**Omitted.**\n\n" if a["omitted"] else "")
    body += "\n\n".join(a["text"].split("\n")) + "\n"
    if a["footnotes"]:
        body += "\n---\n\n" + md_notes(a["footnotes"])
    (adir / f"article-{a['number']}.md").write_text(head + body)

sdir = OUT / "schedules"
sdir.mkdir(exist_ok=True)
for s in schedules:
    body = f"# {s['name']}\n\n" + "\n\n".join(x for x in s["text"].split("\n") if x.strip()) + "\n"
    if s["footnotes"]:
        body += "\n---\n\n" + md_notes(s["footnotes"])
    (sdir / f"schedule-{s['number']:02d}.md").write_text(body)

(OUT / "preamble.md").write_text("# Preamble\n\n" + "\n\n".join(preamble) + "\n\n---\n\n" + md_notes(preamble_notes))

print(json.dumps(meta["counts"], indent=1))
print("not printed in body (treated as omitted):", skipped_nums)
print("problems:", problems or "none")

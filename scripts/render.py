"""
Write the Markdown files (articles/, schedules/, preamble.md) from data/constitution.json.

data/constitution.json is the source of truth. After changing it, run:

    python3 scripts/render.py

from the repo root.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
d = json.loads((ROOT / "data" / "constitution.json").read_text())


def md_notes(notes):
    return "".join(f"[^{n['id']}]: {n['text']}\n" for n in notes)


adir = ROOT / "articles"
adir.mkdir(exist_ok=True)
for a in d["articles"]:
    head = f"# Article {a['number']}. {a['title']}\n\n"
    where = " · ".join(x for x in [f"Part {a['part']}" if a["part"] else "", a["chapter"] or "", a["heading"] or ""] if x)
    body = f"*{where}*\n\n" if where else ""
    body += "**Omitted.**\n\n" if a["omitted"] else ""
    body += "\n\n".join(a["text"].split("\n")) + "\n"
    if a["footnotes"]:
        body += "\n---\n\n" + md_notes(a["footnotes"])
    (adir / f"article-{a['number']}.md").write_text(head + body)

sdir = ROOT / "schedules"
sdir.mkdir(exist_ok=True)
for s in d["schedules"]:
    body = f"# {s['name']}\n\n" + "\n\n".join(x for x in s["text"].split("\n") if x.strip()) + "\n"
    if s["footnotes"]:
        body += "\n---\n\n" + md_notes(s["footnotes"])
    (sdir / f"schedule-{s['number']:02d}.md").write_text(body)

pre = d["preamble"].split("\n")
(ROOT / "preamble.md").write_text("# Preamble\n\n" + "\n\n".join(pre) + "\n\n---\n\n" + md_notes(d["preamble_footnotes"]))
print(f"wrote {len(d['articles'])} articles, {len(d['schedules'])} schedules, preamble")

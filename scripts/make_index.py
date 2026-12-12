"""Write data/index.json: a small lookup table (number, title, Part, status, file path) for every
Article and Schedule, so tools can find the right file without loading the full constitution.json.
Usage: python3 scripts/make_index.py data/constitution.json data/index.json"""
import json, sys

src, out = sys.argv[1], sys.argv[2]
d = json.load(open(src, encoding="utf-8"))
part_titles = {p["number"]: p["title"] for p in d["parts"]}
RAW = "https://raw.githubusercontent.com/raksidehigh/constitution-of-india/main/"
index = {
    "meta": {**d["meta"], "raw_base": RAW, "full_json": RAW + "data/constitution.json"},
    "preamble": {"path": "preamble.md"},
    "articles": [
        {
            "number": a["number"],
            "title": a["title"],
            "part": a["part"],
            "part_title": part_titles.get(a["part"]),
            "omitted": a["omitted"],
            "amended": bool(a["footnotes"]),
            "path": f"articles/article-{a['number']}.md",
        }
        for a in d["articles"]
    ],
    "schedules": [
        {"number": s["number"], "name": s["name"], "path": f"schedules/schedule-{int(s['number']):02d}.md"}
        for s in d["schedules"]
    ],
}
with open(out, "w", encoding="utf-8") as f:
    json.dump(index, f, ensure_ascii=False, indent=1)
print("articles", len(index["articles"]), "schedules", len(index["schedules"]))

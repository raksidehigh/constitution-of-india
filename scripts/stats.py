import json, re, sys
d = json.load(open(sys.argv[1]))
arts = d["articles"]
print("omitted:", [a["number"] for a in arts if a["omitted"]])
leak = [a["number"] for a in arts if not a["omitted"] and re.search(r"\(w\.e\.f\.|Subs\. by the|Ins\. by the Constitution", a["text"])]
print("possible footnote text inside article body:", leak)
ids = set()
for a in arts + d["schedules"] + d["appendices"]:
    for f in a["footnotes"]: ids.add(f["id"])
print("footnotes linked:", len(ids))
empty = [a["number"] for a in arts if not a["omitted"] and len(a["text"]) < 40]
print("suspiciously short:", empty)
long_ = sorted(arts, key=lambda a: -len(a["text"]))[:5]
print("longest:", [(a["number"], len(a["text"])) for a in long_])
notitle = [a["number"] for a in arts if not a["title"]]
print("no title:", notitle)
words = sum(len(x["text"].split()) for x in arts + d["schedules"] + d["appendices"]) + len(d["preamble"].split())
fwords = sum(len(f["text"].split()) for x in arts + d["schedules"] + d["appendices"] for f in x["footnotes"])
print("words body:", words, "footnote words:", fwords)

"""Check every 8-word window of every article against the raw PDF text."""
import json, re, sys
d = json.load(open(sys.argv[1]))
raw = open(sys.argv[2]).read()
def n(t):
    t = re.sub(r"\[\^\d+\]", " ", t)
    t = t.replace("", "*")
    t = re.sub(r"[^A-Za-z]+", " ", t).lower()
    return " ".join(t.split())
R = n(raw)
total = miss = 0
bad = {}
for a in d["articles"] + d["schedules"]:
    w = n(a["text"]).split()
    key = a.get("number") if "title" in a else a["name"]
    for i in range(0, max(1, len(w) - 7), 4):
        win = " ".join(w[i:i+8])
        total += 1
        if win not in R:
            miss += 1
            bad.setdefault(key, []).append(win)
print(f"windows checked: {total}, not found: {miss} ({100*miss/total:.2f}%)")
worst = sorted(bad.items(), key=lambda kv: -len(kv[1]))[:12]
for k, v in worst: print(k, len(v), "|", v[0])

"""
Apply the Constitution (One Hundred and Seventh Amendment) Act, 2026 to data/constitution.json.

Source: Gazette of India, Extraordinary, Part II, Section 1, No. 53, 12 December 2026
        (Ministry of Law and Justice, Legislative Department).
Assent: 12 December 2026. In force: 12 December 2026 (S.O. 6787(E)).

Every change says exactly which words it replaces. The script stops if the old words
are not found exactly once, so nothing is changed by guesswork.

Run from the repo root:   python3 scripts/amendments/a107_2026.py && python3 scripts/render.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
P = ROOT / "data" / "constitution.json"
d = json.loads(P.read_text())
A = {a["number"]: a for a in d["articles"]}

ACT = "the Constitution (One Hundred and Seventh Amendment) Act, 2026"
WEF = "(w.e.f. 12-12-2026)"
OLD_CENSUS = "until the relevant figures for the first census taken after the year 2026 have been published"
NEW_FIGURES = ("latest published census figures available on the date of the commencement of the "
               "Constitution (One Hundred and Seventh Amendment) Act, 2026")

if any("One Hundred and Seventh Amendment" in f["text"] for a in d["articles"] for f in a["footnotes"]):
    raise SystemExit("107th Amendment already applied — nothing to do.")

next_id = max(f["id"] for x in d["articles"] + d["schedules"] + d["appendices"] + d["parts"] for f in x["footnotes"])
next_id = max(next_id, max((f["id"] for f in d["preamble_footnotes"]), default=0)) + 1


def note(article, text):
    """Add a footnote to an article; returns the marker like [^781]."""
    global next_id
    fid = next_id
    next_id += 1
    article["footnotes"].append({"id": fid, "text": text})
    return f"[^{fid}]"


def sub(num, old, new):
    """Replace `old` with `new` in an article's text. `old` must appear exactly once."""
    a = A[num]
    n = a["text"].count(old)
    if n != 1:
        raise SystemExit(f"Article {num}: expected 1 match, found {n} for: {old[:90]}")
    a["text"] = a["text"].replace(old, new)


def drop_unused_notes(num):
    a = A[num]
    used = set(re.findall(r"\[\^(\d+)\]", a["text"] + " " + a["source_first_line"]))
    a["footnotes"] = [f for f in a["footnotes"] if str(f["id"]) in used]


def census_phrase(old_years_markup):
    """The text has e.g. 'after the year [^64][2026] have been published' (old footnote inside)."""
    return f"until the relevant figures for the first census taken after the year {old_years_markup} have been published"


# --- s. 2: Article 54, Explanation substituted -------------------------------------------
a = A["54"]
m = note(a, f"Subs. by {ACT}, s. 2, for the Explanation {WEF}.")
sub("54", "[^61][Explanation.—In this article and in article 55, “State” includes the National Capital "
          "Territory of Delhi and the Union territory of [^62]Puducherry.]",
    f"{m}[Explanation.—In this article and in article 55, “State” includes the Union territory of Jammu "
    f"and Kashmir, the National Capital Territory of Delhi and the Union territory of Puducherry.]")
drop_unused_notes("54")

# --- s. 3: Article 55, proviso to the Explanation ----------------------------------------
a = A["55"]
m = note(a, f"Subs. by {ACT}, s. 3, for “{OLD_CENSUS}” {WEF}.")
sub("55", census_phrase("[^64][2026]"), f"{m}[until the year 2051]")
drop_unused_notes("55")

# --- s. 4: Article 81 -------------------------------------------------------------------
a = A["81"]
m = note(a, f"Subs. by {ACT}, s. 4, for “five hundred and thirty” {WEF}.")
sub("81", "[^84][five hundred and thirty members]", f"[^84][{m}[eight hundred and fifteen] members]")
m = note(a, f"Subs. by {ACT}, s. 4, for “twenty” {WEF}.")
sub("81", "[^85][twenty members]", f"[^85][{m}[thirty-five] members]")
m = note(a, f"Subs. by {ACT}, s. 4, for “{OLD_CENSUS}” {WEF}.")
sub("81", census_phrase("[^88][2026]"), f"{m}[until the year 2051]")
m = note(a, f"Subs. by {ACT}, s. 4, for “2001 census” {WEF}.")
sub("81", "as a reference to the [^90][2001] census.]]", f"as a reference to the {m}[{NEW_FIGURES}].]]")
drop_unused_notes("81")

# --- s. 5: Article 82, third proviso ----------------------------------------------------
a = A["82"]
m = note(a, f"Subs. by {ACT}, s. 5, for “{OLD_CENSUS}” {WEF}.")
sub("82", census_phrase("[^92][2026]"), f"{m}[until the year 2051]")
m = note(a, f"Subs. by {ACT}, s. 5, for “on the basis of the 1971 census” {WEF}.")
sub("82", "as readjusted on the basis of the 1971 census; and", f"as readjusted {m}[in accordance with article 334A]; and")
m = note(a, f"Subs. by {ACT}, s. 5, for “2001 census” {WEF}.")
sub("82", "on the basis of the [^94][2001] census, under this article.", f"on the basis of the {m}[{NEW_FIGURES}], under this article.")
drop_unused_notes("82")

# --- s. 6: Article 170 ------------------------------------------------------------------
a = A["170"]
m = note(a, f"Subs. by {ACT}, s. 6, for “five hundred” {WEF}.")
sub("170", "not more than five hundred, and not less than sixty", f"not more than {m}[six hundred and fifty], and not less than sixty")
m = note(a, f"Subs. by {ACT}, s. 6, for “{OLD_CENSUS}, be construed as a reference to the 2001 census” {WEF}.")
sub("170", census_phrase("[^171][2026]") + ", be construed as a reference to the [^172][2001] census.]",
    f"{m}[until the year 2051, be construed as a reference to the {NEW_FIGURES}].]")
m = note(a, f"Subs. by {ACT}, s. 6, for “{OLD_CENSUS}” {WEF}.")
sub("170", "Provided also that " + census_phrase("[^171][2026]"), f"Provided also that {m}[until the year 2051]")
m = note(a, f"Subs. by {ACT}, s. 6, for “on the basis of the 1971 census” {WEF}.")
sub("170", "as readjusted on the basis of the 1971 census; and", f"as readjusted {m}[in accordance with article 334A]; and")
m = note(a, f"Subs. by {ACT}, s. 6, for “2001 census” {WEF}.")
sub("170", "on the basis of the [^172][2001] census, under this clause.", f"on the basis of the {m}[{NEW_FIGURES}], under this clause.")
drop_unused_notes("170")

# --- s. 7: Article 330, proviso to the Explanation --------------------------------------
a = A["330"]
m = note(a, f"Subs. by {ACT}, s. 7, for “{OLD_CENSUS}, be construed as a reference to the 2001 census” {WEF}.")
sub("330", census_phrase("[^364][2026]") + ", be construed as a reference to the [^365][2001] census.]",
    f"{m}[until the year 2051, be construed as a reference to the {NEW_FIGURES}].]")
drop_unused_notes("330")

# --- s. 8: Article 332, clauses (3A) and (3B) -------------------------------------------
a = A["332"]
m = note(a, f"Subs. by {ACT}, s. 8, for “the taking effect, under article 170, of the re-adjustment, on the "
            f"basis of the first census after the year 2026” {WEF}.")
sub("332", "until the taking effect, under article 170, of the re-adjustment, on the basis of the first census "
           "after the year [^370][2026], of the number",
    f"until {m}[the readjustment, under article 170, takes effect after the year 2051], of the number")
m = note(a, f"Subs. by {ACT}, s. 8, for “on the basis of the first census after the year 2026” {WEF}.")
sub("332", "takes effect on the basis of the first census after the year [^372][2026], of the number",
    f"takes effect {m}[after the year 2051], of the number")
drop_unused_notes("332")

# --- s. 9: Article 334A substituted -------------------------------------------------------
a = A["334A"]
a["footnotes"] = []
m = note(a, f"Subs. by {ACT}, s. 9, for article 334A {WEF}. Article 334A was earlier inserted by the "
            f"Constitution (One Hundred and Sixth Amendment) Act, 2023, s. 5 (w.e.f. 16-4-2026).")
BODIES = ("the House of the People, the Legislative Assembly of a State, the Legislative Assembly of the "
          "National Capital Territory of Delhi, the Legislative Assembly of the Union territory of Puducherry "
          "and the Legislative Assembly of the Union territory of Jammu and Kashmir")
clauses = [
    f"(1) Notwithstanding anything in the foregoing provisions of this Part or Part VIII, the reservation of "
    f"seats for women in {BODIES} shall take effect after the first delimitation exercise undertaken upon the "
    f"commencement of the Constitution (One Hundred and Seventh Amendment) Act, 2026:",
    "Provided that for the purposes of giving immediate effect to such reservation, the delimitation so "
    "undertaken shall provide for an increase of fifty per cent. in—",
    "(a) the number of seats allocated to each State and Union territory in the House of the People; and",
    "(b) the total number of seats in the Legislative Assembly of each State and Union territory,",
    "over and above the number of seats existing immediately before such delimitation.",
    f"(2) The reservation of seats for women in {BODIES} shall cease to have effect on the expiration of a "
    f"period of fifteen years from the commencement of the Constitution (One Hundred and Sixth Amendment) "
    f"Act, 2023 unless Parliament may by law extend the period for such further time as it may specify in "
    f"this behalf.",
    f"(3) The reservation of seats for women in {BODIES} shall be allotted by rotation in a State or a Union "
    f"territory, by such authority and in such manner, as Parliament may by law determine.",
    "(4) Nothing in this article shall affect any representation in the House of the People, the Legislative "
    "Assembly of a State, the Legislative Assembly of the National Capital Territory of Delhi, the Legislative "
    "Assembly of the Union territory of Puducherry or the Legislative Assembly of the Union territory of Jammu "
    "and Kashmir until the dissolution of the then existing House of the People or the Legislative Assembly "
    "of a State or Union territory.]",
]
a["title"] = "Reservation of seats for women to take effect"
a["text"] = "\n".join(clauses)
a["source_first_line"] = f"{m}[334A. Reservation of seats for women to take effect.—{clauses[0]}"

# --- "ibid." notes ------------------------------------------------------------------------
# These two notes said "ibid." after an Eighty-fourth Amendment note that is no longer used,
# so "ibid." would now point to the wrong Act. Name the Act in full.
for num, old, sec in (("81", "Subs. by s.3, ibid.,", "s. 3"), ("82", "Subs. by s.4, ibid.,", "s. 4")):
    hits = [f for f in A[num]["footnotes"] if f["text"].startswith(old)]
    if len(hits) != 1:
        raise SystemExit(f"Article {num}: expected 1 note starting with: {old}")
    hits[0]["text"] = hits[0]["text"].replace(
        old, f"Subs. by the Constitution (Eighty-fourth Amendment) Act, 2001, {sec},")

# --- metadata ----------------------------------------------------------------------------
meta = d["meta"]
meta["as_on"] = "12 December 2026"
meta["amendments_included_up_to"] = "The Constitution (One Hundred and Seventh Amendment) Act, 2026"
meta.setdefault("updates", []).append({
    "act": "The Constitution (One Hundred and Seventh Amendment) Act, 2026",
    "assent": "2026-12-12",
    "in_force": "2026-12-12",
    "source": "Gazette of India, Extraordinary, Part II, Section 1, No. 53, 12 December 2026",
    "articles_changed": ["54", "55", "81", "82", "170", "330", "332", "334A"],
})
all_ids = {f["id"] for x in d["articles"] + d["schedules"] + d["appendices"] + d["parts"] for f in x["footnotes"]}
meta["counts"]["footnotes"] = len(all_ids | {f["id"] for f in d["preamble_footnotes"]})

P.write_text(json.dumps(d, ensure_ascii=False, indent=2))
print("applied the 107th Amendment; footnotes now", meta["counts"]["footnotes"])

"""Writes data/all-saints.xlsx from the database and the reference list.  Run after build.py: python make_excel.py"""
import re
from urllib.parse import unquote
import json, sqlite3
from pathlib import Path
from urllib.parse import quote
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
ROOT = Path(__file__).parent
M = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
db = sqlite3.connect(ROOT / "data" / "saints.db"); db.row_factory = sqlite3.Row
one = lambda sql, i: [r[0] for r in db.execute(sql, (i,))]

def sheet(ws, heads, rows, widths, link_cols=()):
    ws.append(heads)
    for r in rows: ws.append(r)
    for c in ws[1]:
        c.font = Font(name="Arial", size=10, bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="1E2340")
        c.alignment = Alignment(vertical="center", wrap_text=True)
    body, link, top = Font(name="Arial", size=10), Font(name="Arial", size=10, color="0563C1", underline="single"), Alignment(vertical="top", wrap_text=True)
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.font, c.alignment = body, top
            if isinstance(c.value, str) and c.value[:1] == "=": c.data_type = "s"
            if c.column in link_cols and c.value: c.hyperlink = c.value; c.font = link
    for i, w in enumerate(widths, 1): ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "B2"; ws.auto_filter.ref = ws.dimensions

wb = Workbook(); ws = wb.active; ws.title = "On the website"
rows, used = [], set()
for s in db.execute("SELECT * FROM saint ORDER BY popularity, name").fetchall():
    i = s["id"]
    trad = one("SELECT t.name FROM honored_by h JOIN tradition t ON t.id=h.tradition_id WHERE saint_id=? ORDER BY t.id", i)
    feasts = [f"{r[0]}: {M[r[1]-1]} {r[2]}" for r in db.execute("SELECT t.name, month, day FROM feast f JOIN tradition t ON t.id=f.tradition_id WHERE saint_id=? ORDER BY t.id, month, day", (i,))]
    src = [u for u in one("SELECT url FROM source WHERE saint_id=?", i) if u]
    rows.append([s["name"], s["title"], s["calling"], s["country"], s["born"], s["died"], ", ".join(trad), "; ".join(feasts), ", ".join(one("SELECT faith FROM other_faith WHERE saint_id=?", i)),
                 ", ".join(one("SELECT of FROM patronage WHERE saint_id=?", i)), s["recognized"], s["also_known_as"], s["story"], s["fact_status"], src[0] if src else None])
sheet(ws, ["Name", "Known for", "Calling", "Country (today)", "Born", "Died", "Honored by", "Feast days", "Other faiths", "Patron of", "Recognized", "Also known as", "Life", "Fact status", "Source"], rows,
      [26, 34, 12, 16, 24, 24, 30, 38, 12, 36, 22, 28, 80, 16, 44], (15,))
ref = json.loads((ROOT / "data" / "reference-saints.json").read_text("utf8"))
on_site = set(json.loads((ROOT / "data" / "on-site.json").read_text("utf8"))) if (ROOT / "data" / "on-site.json").exists() else set()
# events and lists are not saints; saints on the site that the collection missed are added
ref = [r for r in ref if not re.match(r"(Canoni[sz]ation|Beatification|List|Beheading|Martyrdom) of ", r["name"])]
have = {r["wikipedia"] for r in ref}
for s in json.loads((ROOT / "data" / "saints.json").read_text("utf8")):
    title = next((unquote(u.split("/wiki/")[1]).replace("_", " ") for _, u in s["sources"] if "en.wikipedia.org/wiki/" in u), None)
    if s["slug"] == "peter": title = "Saint Peter"
    if title in on_site and title not in have:
        ref.append(dict(name=s["name"], description=s["title"], born=None, died=s["death_year"], feast=None, languages=None, wikipedia=title, wikidata=None))
ref.sort(key=lambda r: r["name"])
ws2 = wb.create_sheet("Reference list")
sheet(ws2, ["Name", "Description", "Born (year)", "Died (year)", "Feast day", "Wikipedia languages", "On the website", "Wikipedia", "Wikidata"],
      [[r["name"], r["description"], r["born"], r["died"], r["feast"], r["languages"], "Yes" if r["wikipedia"] in on_site else "", 
        "https://en.wikipedia.org/wiki/" + quote(r["wikipedia"].replace(" ", "_"), safe="(),'") if r["wikipedia"] else None, "https://www.wikidata.org/wiki/" + r["wikidata"] if r["wikidata"] else None] for r in ref],
      [36, 50, 11, 11, 30, 12, 12, 50, 38])
check = json.loads((ROOT / "data" / "feast-check.json").read_text("utf8"))
rank = {"Not found in the calendar checked": 0, "Not checked": 1, "Local, older or alternative date": 2, "Confirmed": 3}
check.sort(key=lambda r: (rank[r[5]], r[0]))
sheet(wb.create_sheet("Feast days"), ["Name", "Church", "Date", "Note", "Result", "Checked against", "Previous date on the site"],
      [[n, c, f"{M[m-1]} {d}", note, st, src, " and ".join(f"{M[int(x.split('/')[0])-1]} {x.split('/')[1]}" for x in was.split(" and ")) if was else None] for n, c, m, d, note, st, src, was in check],
      [34, 22, 12, 36, 34, 40, 28])
removed = json.loads((ROOT / "data" / "feasts-removed.json").read_text("utf8"))
sheet(wb.create_sheet("Dates removed"), ["Name", "Church", "Date removed", "Note it had"], [[n, c, f"{M[m-1]} {d}", note] for n, c, m, d, note in sorted(removed)], [34, 22, 16, 36])
ws3 = wb.create_sheet("Notes")
for a, b in [("On the website", f"The {len(rows)} saints on the site, exported from data/saints.db."),
             ("Reference list", f"{len(ref):,} names collected on 2026-12-28 from Wikidata (people marked as saints) and from English Wikipedia articles with a saint fact box. It is not an official list: some well-known saints may still be missing, and it includes blesseds and a few doubtful entries."),
             ("What it includes", "Some entries are blessed, legendary, groups, or people whose sainthood is disputed. The same person can appear twice under different names. It isn't an official church list."),
             ("Feast days", "Every feast day on the site and whether it appears in the calendar checked on 2026-12-28. The column Checked against names the source. The Catholic listing used (santiebeati.it) is a reference site, not an official church calendar. Many Western saints in the Orthodox column, and most Anglican, Lutheran, Armenian and national Catholic dates, were read in calendars hosted on Wikipedia. Coptic and Ethiopian dates are for a standard year; they fall a day later in some years."),
             ("Dates removed", "Dates that no calendar we could read supports, or that move from year to year. The saint keeps the church tag; only the date was taken off the site."),
             ("Years", "Negative years are BC. Early dates are often approximate."),
             ("Wikipedia languages", "How many Wikipedia languages have an article. A rough guide to how well known a saint is.")]:
    ws3.append([a, b])
for row in ws3.iter_rows():
    row[0].font = Font(name="Arial", size=10, bold=True); row[1].font = Font(name="Arial", size=10); row[1].alignment = Alignment(wrap_text=True, vertical="top"); row[0].alignment = Alignment(vertical="top")
ws3.column_dimensions["A"].width = 24; ws3.column_dimensions["B"].width = 95
wb.save(ROOT / "data" / "all-saints.xlsx"); print("Wrote data/all-saints.xlsx:", len(rows), "on the website,", len(ref), "in the reference list")

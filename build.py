"""Builds data/saints.db and the website in site/ from data/saints.json.  Run: python build.py"""
import json, shutil, sqlite3
from html import escape as e
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / "site"
SITE_URL = ""   # e.g. "https://example.com". Once set: search engines are allowed in and a sitemap is written.
MONTHS = "January February March April May June July August September October November December".split()
CALLINGS = "Apostle Martyr Bishop Monastic Missionary Lay Ruler Mystic Prophet Angel".split()
TRADITIONS = ["Catholic", "Eastern Orthodox", "Oriental Orthodox", "Church of the East", "Anglican", "Lutheran"]
SHORT = {"Eastern Orthodox": "Orthodox", "Oriental Orthodox": "Oriental"}
ERAS = [("Before Christ", 0), ("Early Church, to 500", 500), ("Middle Ages, 500 to 1500", 1500), ("Modern, 1500 to 1900", 1900), ("Recent, since 1900", 9999)]
def build_db(saints):
    path = ROOT / "data" / "saints.db"
    path.unlink(missing_ok=True)
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    db.executescript((ROOT / "data" / "schema.sql").read_text("utf8"))
    for t in TRADITIONS:
        db.execute("INSERT INTO tradition(name) VALUES (?)", (t,))
    cols = "slug name also_known_as title calling born died death_year place country recognized emblem emblem_label hook story legend legacy quote quote_source popularity image fact_status".split()
    for s in saints:
        row = {c: s.get(c) for c in cols} | {"story": "\n\n".join(s["story"])}
        sid = db.execute(f"INSERT INTO saint({','.join(cols)}) VALUES ({','.join('?' * len(cols))})", [row[c] for c in cols]).lastrowid
        for t, m, d, note in s["feasts"]:
            db.execute("INSERT INTO feast VALUES (?,(SELECT id FROM tradition WHERE name=?),?,?,?)", (sid, t, m, d, note))
        db.executemany("INSERT INTO patronage VALUES (?,?)", [(sid, p) for p in s["patron"]])
        for t in dict.fromkeys(s["honored_by"] + [f[0] for f in s["feasts"]]):
            db.execute("INSERT INTO honored_by VALUES (?,(SELECT id FROM tradition WHERE name=?))", (sid, t))
        db.executemany("INSERT INTO other_faith VALUES (?,?,?)", [(sid, *x) for x in s["other_faiths"]])
        db.executemany("INSERT INTO patron_topic VALUES (?,?)", [(sid, x) for x in s["topics"]])
        db.executemany("INSERT INTO key_date VALUES (?,?,?,?)", [(sid, i, *k) for i, k in enumerate(s["dates"])])
        db.executemany("INSERT INTO source VALUES (?,?,?)", [(sid, *x) for x in s["sources"]])
    db.commit()
    return db

def load(db):
    out = []
    for r in db.execute("SELECT * FROM saint ORDER BY popularity, name"):
        s = dict(r)
        q = lambda sql: [dict(x) for x in db.execute(sql, (s["id"],))]
        s["feasts"] = q("SELECT t.name tradition, f.month, f.day, f.note FROM feast f JOIN tradition t ON t.id=f.tradition_id WHERE saint_id=? ORDER BY t.id, f.month")
        s["patron"] = [x["of"] for x in q("SELECT of FROM patronage WHERE saint_id=? ORDER BY rowid")]
        s["dates"] = q("SELECT year, event FROM key_date WHERE saint_id=? ORDER BY position")
        s["sources"] = q("SELECT label, url FROM source WHERE saint_id=?")
        s["traditions"] = [x["name"] for x in q("SELECT t.name FROM honored_by h JOIN tradition t ON t.id=h.tradition_id WHERE saint_id=? ORDER BY t.id")]
        s["faiths"] = q("SELECT faith, note FROM other_faith WHERE saint_id=?")
        s["topics"] = [x["topic"] for x in q("SELECT topic FROM patron_topic WHERE saint_id=? ORDER BY topic")]
        s["era"] = "" if s["death_year"] is None else next(n for n, top in ERAS if s["death_year"] < top)
        out.append(s)
    return out

# The painted art comes from art/paint.py. Coordinates match art/scenes.py.
ARCH = "M22 372V150Q24 62 130 14Q236 62 238 150V372Z"
DEFS = f'<svg class="defs" aria-hidden="true"><defs><clipPath id="arch"><path d="{ARCH}"/></clipPath></defs></svg>'

def window(s, depth=""):
    """The gilded panel. The emblem holds the place of the portrait."""
    img = lambda name, box: f'<image href="{depth}art/{name}.webp" {box}/>'
    whole = 'x="-4" y="-10" width="268" height="430"'
    if s["image"]:
        inside = f'<image href="{depth}{e(s["image"])}" width="260" height="380" preserveAspectRatio="xMidYMid slice" clip-path="url(#arch)"/>' + img("frame", whole)
    else:
        inside = img("panel-" + s["calling"].lower(), whole) + img("e-" + s["emblem"], 'x="58" y="124" width="144" height="144"')
    return f'<svg class="window" viewBox="-4 -10 268 430" role="img" aria-label="Symbol: {e(s["emblem_label"])}">{inside}</svg>'

def tags(s, full=False):
    """Which churches honor this saint."""
    out = "".join(f'<li>{e(t if full else SHORT.get(t, t))}</li>' for t in s["traditions"])
    out += "".join(f'<li class="faith">{"Also honored in " if full else ""}{e(f["faith"])}</li>' for f in s["faiths"])
    return f'<ul class="tags" aria-label="Honored by">{out}</ul>'

def shared(s):
    east, west = {"Eastern Orthodox", "Oriental Orthodox", "Church of the East"}, {"Catholic", "Anglican", "Lutheran"}
    t = set(s["traditions"])
    return bool(t & east and t & west)

def page(title, desc, body, depth="", extra="", path=""):
    robots = "" if SITE_URL else '<meta name="robots" content="noindex">'
    canon = f'<link rel="canonical" href="{SITE_URL}/{path}">' if SITE_URL else ""
    return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">{robots}{canon}
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta name="theme-color" content="#0d0a0c">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Grenze+Gotisch:wght@400;600&family=Grenze:ital,wght@0,400;0,600;1,400&display=swap">
<link rel="stylesheet" href="{depth}style.css">{extra}</head><body>
{DEFS}{body}
<footer><p>All Saints is a work in progress. The windows will hold AI-made portraits, clearly labeled.</p></footer>
</body></html>'''

def options(values):
    return "".join(f'<option value="{e(v)}">{e(v)}</option>' for v in values)

def date(f):
    return f'{MONTHS[f["month"]-1]} {f["day"]}'

def card(s):
    feasts = json.dumps([[f["month"], f["day"]] for f in s["feasts"]], separators=(",", ":"))
    honored = s["traditions"] + (["Shared by East and West"] if shared(s) else []) + [f["faith"] for f in s["faiths"]]
    data = {"name": s["name"], "honored": "|".join(honored), "patron": "|".join(s["topics"]), "country": s["country"] or "", "calling": s["calling"], "era": s["era"], "year": 9999 if s["death_year"] is None else s["death_year"]}
    attrs = " ".join(f'data-{k}="{e(str(v))}"' for k, v in data.items())
    feast = f'<p class="feast">{date(s["feasts"][0])}</p>' if s["feasts"] else '<p class="feast"></p>'
    return (f'<li class="card" data-slug="{s["slug"]}" {attrs} data-feasts="{feasts}"><a href="saints/{s["slug"]}.html">{window(s)}<h3>{e(s["name"])}</h3>'
            f'<p>{e(s["title"])}</p>{feast}</a>{tags(s)}</li>')

def menu(name, label, values, blank="Any"):
    return f'<label>{label}<select id="{name}"><option value="">{blank}</option>{options(values)}</select></label>'

def home(saints):
    names = {}
    for s in sorted(saints, key=lambda s: s["name"]):
        names.setdefault(s["name"][0].upper(), []).append(s)
    byname = "".join(f'<optgroup label="{l}">' + "".join(f'<option value="{s["slug"]}">{e(s["name"])}</option>' for s in g) + "</optgroup>" for l, g in names.items())
    used = lambda key: sorted({v for s in saints for v in (s[key] if isinstance(s[key], list) else [s[key]]) if v})
    churches = [t for t in TRADITIONS if any(t in s["traditions"] for s in saints)] + ["Shared by East and West"]
    religions = sorted({f["faith"] for s in saints for f in s["faiths"]})
    ld = json.dumps({"@context": "https://schema.org", "@type": "WebSite", "name": "All Saints", "description": "Lives, legends and feast days of the saints"})
    body = f'''<header class="stage"><div class="hero"><h1>All Saints</h1>
<p class="lead-in"><span>Their lives, their legends and their feast days,</span> <span>from every Christian tradition.</span></p>
<form class="menus" onsubmit="return false"><label class="wide">Go to a saint<select id="goto"><option value="">Choose a name</option>{byname}</select></label>
<label>Religion or tradition<select id="honored"><option value="">Any</option><optgroup label="Christian churches">{options(churches)}</optgroup><optgroup label="Other religions">{options(religions)}</optgroup></select></label>
{menu("patron", "Patron of", used("topics"))}{menu("country", "Country", used("country"))}
{menu("calling", "Calling", [c for c in CALLINGS if any(s["calling"] == c for s in saints)])}{menu("era", "Era", [n for n, _ in ERAS if any(s["era"] == n for s in saints)])}{menu("month", "Month of feast", MONTHS)}</form>
<p class="next" id="next" hidden></p></div></header>
<main class="home"><div class="bar"><h2 id="count" aria-live="polite">{len(saints)} saints</h2><button id="clear" type="button" hidden>Clear choices</button>
<label>Order<select id="sort"><option value="">Best known first</option><option value="name">By name</option><option value="year">Oldest first</option></select></label></div>
<ul class="arcade" id="cards">{"".join(card(s) for s in saints)}</ul></main>
<dialog id="popup" aria-label="Saint"><div class="popbar"><button type="button" id="prev">Previous</button><span id="place"></span><button type="button" id="nextsaint">Next</button><button type="button" id="close">Close</button></div><div id="popbody"></div></dialog>
<script src="app.js"></script>'''
    return page("All Saints: lives, legends and feast days", "Discover the saints of every Christian tradition. Browse by feast day, patronage, country, era or church.", body, extra=f'<script type="application/ld+json">{ld}</script>')

def saint_body(s, depth=""):
    """One saint. Used by the popup and by the page search engines read."""
    rows = "".join(f'<tr><th scope="row">{e(f["tradition"])}</th><td>{date(f)}' + (f'<small>{e(f["note"])}</small>' if f["note"] else "") + "</td></tr>" for f in s["feasts"])
    facts = "".join(f"<div><dt>{k}</dt><dd>{e(v)}</dd></div>" for k, v in [("Born", s["born"]), ("Died", s["died"]), ("Lived in", s["place"]), ("Recognized", s["recognized"]), ("Patron of", ", ".join(s["patron"])), ("Symbol", s["emblem_label"]), ("Also known as", s["also_known_as"])] if v)
    dates = "".join(f'<li><b>{e(d["year"])}</b><span>{e(d["event"])}</span></li>' for d in s["dates"])
    src = "".join("<li>" + (f'<a href="{e(x["url"])}" rel="noopener" target="_blank">{e(x["label"])}</a>' if x["url"] else e(x["label"])) + "</li>" for x in s["sources"])
    status = {"draft": "Draft: these facts still need checking against sources.", "from Wikipedia": "Feast days were compared with published calendars. The other facts come from Wikipedia and still need checking.",
              "partly checked": "Some of these facts still need checking against sources.", "checked": ""}[s["fact_status"]]
    oldcal = '<p class="small">Churches that keep the Julian calendar celebrate 13 days later on the civil calendar.</p>' if "Eastern Orthodox" in s["traditions"] else ""
    sect = lambda title, text, cls="": f'<section class="{cls}"><h2>{title}</h2><p>{e(text)}</p></section>' if text else ""
    note = "".join(f'<p class="small">{e(f["faith"])}: {e(f["note"])}</p>' for f in s["faiths"] if f["note"])
    return (f'<div class="saint"><aside class="side">{window(s, depth)}' + (f'<table><caption>Feast days</caption>{rows}</table>{oldcal}' if rows else "") + '</aside>'
            f'<article><h1>{e(s["name"])}</h1><p class="sub">{e(s["title"])}</p><div class="honored"><b>{"Shared by East and West" if shared(s) else "Honored by"}</b>{tags(s, True)}{note}</div>'
            f'<div class="top-facts"><section><h2>At a glance</h2><dl>{facts}</dl></section>' + (f'<section><h2>Key dates</h2><ol class="dates">{dates}</ol></section>' if dates else "") + '</div>'
            f'<p class="hook">{e(s["hook"])}</p><h2>The life</h2>' + "".join(f"<p>{e(p)}</p>" for p in s["story"].split("\n\n"))
            + (f'<blockquote><p>{e(s["quote"])}</p><cite>{e(s["quote_source"])}</cite></blockquote>' if s["quote"] else "")
            + sect("The legend", s["legend"], "legend") + sect("Sacred legacy", s["legacy"])
            + (f'<h2>Sources</h2><ul class="sources">{src}</ul>' if src else "") + (f'<p class="status">{status}</p>' if status else "") + '</article></div>')

def saint_page(s, saints):
    i = saints.index(s)
    prev, nxt = saints[i - 1], saints[(i + 1) % len(saints)]
    ld = {"@context": "https://schema.org", "@type": "Person", "name": "Saint " + s["name"], "description": s["hook"]}
    if s["also_known_as"]:
        ld["alternateName"] = s["also_known_as"].split(", ")
    body = f'''<nav class="top"><a class="mark" href="../index.html">All Saints</a><a href="../index.html#cards">Browse all saints</a></nav>
<main>{saint_body(s, "../")}</main>
<nav class="pager" aria-label="More saints"><a rel="prev" href="{prev["slug"]}.html"><small>Previous</small>{e(prev["name"])}</a><a rel="next" href="{nxt["slug"]}.html"><small>Next</small>{e(nxt["name"])}</a></nav>'''
    title = s["name"] if s["calling"] in ("Angel", "Prophet") else "Saint " + s["name"]
    return page(f"{title}: story, feast day and patronage", s["hook"] + (f' Feast day: {date(s["feasts"][0])}.' if s["feasts"] else ""), body, "../", f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False).replace("<", "\\u003c")}</script>', f'saints/{s["slug"]}.html')

def main():
    shutil.copytree(ROOT / "src" / "art", OUT / "art", dirs_exist_ok=True)
    db = build_db(json.loads((ROOT / "data" / "saints.json").read_text("utf8")))
    saints = load(db)
    db.close()
    (OUT / "saints").mkdir(parents=True, exist_ok=True)
    for f in ("style.css", "app.js"):
        shutil.copy(ROOT / "src" / f, OUT / f)
    (OUT / "index.html").write_text(home(saints), "utf8")
    for s in saints:
        (OUT / "saints" / f'{s["slug"]}.html').write_text(saint_page(s, saints), "utf8")
        # The popup loads this. A script, not JSON, so it also works when the site is opened from a folder.
        (OUT / "saints" / f'{s["slug"]}.js').write_text(f'saintReady({json.dumps(s["slug"])},{json.dumps(saint_body(s), ensure_ascii=False)})', "utf8")
    if SITE_URL:
        urls = [""] + [f'saints/{s["slug"]}.html' for s in saints]
        (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{SITE_URL}/{u}</loc></url>" for u in urls) + "</urlset>", "utf8")
    print(f"Built {len(saints)} saints: data/saints.db and site/index.html")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Build the homepage "What we cover" grid from the vault.

Each tile = one theme hub: icon, English + Chinese title, a one-line intro,
its sub-sections (child pages, or the hub's own H2 headings when it has no
children) newest first, and its most recent update.

Everything except the icon/intro/Chinese title is derived from the vault, so
the grid stays current: CI runs this before `dendron publish export`.

    python3 scripts/build_home_grid.py --json        # print the tile data
    python3 scripts/build_home_grid.py --write       # rewrite the block in vault/root.md
    python3 scripts/build_home_grid.py --check       # exit 1 if root.md is stale

The block lives between <!-- home-grid:start --> and <!-- home-grid:end -->.
"""
import argparse
import datetime as dt
import glob
import html
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
VAULT = os.path.join(ROOT, "vault")
START, END = "<!-- home-grid:start -->", "<!-- home-grid:end -->"

# Curated: order, fallback icon (24x24 stroke path; tiles show the menu emoji from title: when there is one), Chinese title, one-line intro,
# optional display title. Everything else is derived from the vault.
HUBS = [
    ("hong-kong-fire-2025", "M12 3c2 4 6 6 6 11a6 6 0 0 1-12 0c0-3 2-5 3-7 1 2 2 3 3 3 0-3-1-5 0-7z", "宏福苑大火",
     "The Wang Fuk Court fire that killed 168, and the fight over who answers for it."),
    ("press-freedom", "M4 5h13v14H6a2 2 0 0 1-2-2V5z M17 9h3v8a2 2 0 0 1-2 2 M8 9h5 M8 13h5 M8 17h3", "新聞自由淪陷",
     "How one of Asia's freest presses was dismantled in five years."),
    ("faces-of-the-crackdown", "M9 11a3 3 0 1 0 0-6 3 3 0 0 0 0 6z M3 20c0-3.3 2.7-6 6-6s6 2.7 6 6 M16 5.5a3 3 0 0 1 0 5.5 M18 14c2 .8 3 3 3 6", "鎮壓面孔",
     "The people jailed, exiled or tried under the National Security Law."),
    ("hong-kong-47", "M12 4v16 M7 20h10 M5 7h14 M5 7l-3 6a3 3 0 0 0 6 0L5 7 M19 7l-3 6a3 3 0 0 0 6 0l-3-6", "民主派初選案",
     "The largest NSL case: 45 democrats jailed over a 2020 primary election."),
    ("pursued-abroad", "M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18z M3 12h18 M12 3c3 3 3 15 0 18 M12 3c-3 3-3 15 0 18", "跨境追緝",
     "Bounties, wanted lists and the long reach of Hong Kong's police overseas."),
    ("book-censorship", "M4 5a2 2 0 0 1 2-2h12v16H6a2 2 0 0 0-2 2V5z M4 19a2 2 0 0 1 2-2h12", "禁書",
     "Banned books, purged libraries, jailed authors and raided bookshops."),
    ("statues", "M9 21V9l3-5 3 5v12 M6 21h12 M10 13h4", "紀念雕塑",
     "Monuments to Tiananmen and 2019, removed, seized or driven into exile."),
    ("tiananmen-vigil", "M10 10h4v11h-4z M12 3c1.5 1.8 1.5 3.5 0 4.5-1.5-1-1.5-2.7 0-4.5z M7 21h10", "維園六四燭光集會",
     "Thirty years of candlelight in Victoria Park, now banned."),
    ("glory-to-hong-kong", "M9 18V5l10-2v13 M9 18a3 3 0 1 1-6 0 3 3 0 0 1 6 0z M19 16a3 3 0 1 1-6 0 3 3 0 0 1 6 0z", "願榮光歸香港",
     "The 2019 protest anthem, and the first song banned since 1997."),
    ("films", "M4 4h16v16H4z M8 4v16 M16 4v16 M4 8h4 M4 12h4 M4 16h4 M16 8h4 M16 12h4 M16 16h4", "紀錄片與電影",
     "A decade of protest documentaries and features, most unshowable at home."),
    ("culture-under-control", "M4 4h16v16H4z M4 16l5-5 4 4 3-3 4 4 M15 9h.01", "文化審查",
     "How M+ and the cultural institutions police their own programmes."),
    ("cantonese", "M4 5h16v11H9l-5 4V5z M8 9h8 M8 12h5", "粵語",
     "Hong Kong's mother tongue, spoken by nearly all, official to no one."),
    ("history", "M3 21h18 M5 21V10 M9 21V10 M15 21V10 M19 21V10 M3 10h18L12 4z", "香港歷史",
     "How the city's past is retold, sold and kept, and where to explore it."),
    ("sites", "M3 4h18v4H3z M5 8v12h14V8 M10 12h4", "網站典藏",
     "The newsrooms, unions and civil-society sites we have preserved.", "Preserved Sites"),
]
# Styles travel with the markup: the site's Next.js head is rebuilt on hydration,
# which drops <style> injected via header.html, but a <style> in the note body stays.
CSS = (
    ".shko-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:18px;margin:20px 0 28px;line-height:1.45}"
    ".shko-tile{background:#fff;border:1px solid #e3e5e8;border-radius:14px;padding:22px;display:flex;flex-direction:column;gap:12px;box-shadow:0 1px 2px rgba(16,24,40,.04)}"
    ".shko-tile__head{display:flex;gap:14px;align-items:center;color:#17191c!important;text-decoration:none!important}"
    ".shko-tile__head:hover .shko-tile__title{text-decoration:underline}"
    ".shko-tile__icon{flex:none;width:54px;height:54px;border-radius:14px;background:#ecf6e8;color:#2f7d1f;display:flex;align-items:center;justify-content:center}"
    ".shko-tile__emoji{font-size:30px;line-height:1;font-family:'Apple Color Emoji','Segoe UI Emoji','Noto Color Emoji',sans-serif}"
    ".shko-tile__name{display:flex;flex-direction:column;gap:2px;min-width:0}"
    ".shko-tile__title{font-size:18px;font-weight:650;line-height:1.25}"
    ".shko-tile__zh{font-size:15px;color:#5b616b}"
    ".shko-tile__intro{margin:0!important;font-size:15px;color:#3d434b}"
    ".shko-tile__subs{margin:0!important;padding:12px 0 0!important;list-style:none!important;border-top:1px solid #eef0f2;display:flex;flex-direction:column;gap:6px;flex-grow:1}"
    ".shko-tile__subs li{margin:0!important;padding-left:14px;position:relative;font-size:14.5px;line-height:1.4}"
    ".shko-grid .shko-tile__subs li{list-style:none!important}"
    ".shko-grid .shko-tile__subs li::before{content:\"›\"!important;position:absolute!important;left:0!important;top:0!important;color:#9aa1aa!important;margin:0!important}"
    ".shko-grid .shko-tile__subs li.shko-tile__more::before{content:\"\"!important}"
    ".shko-tile__new{display:inline-block;margin-left:6px;padding:1px 7px;border-radius:999px;background:#fff1e8;color:#9a3412;font-size:11.5px;font-weight:600;vertical-align:1px}"
    ".shko-tile__more a{color:#5b616b}"
    ".shko-tile__latest{margin:0!important;font-size:13px;color:#5b616b;display:flex;gap:8px;align-items:baseline}"
    ".shko-tile__latest b{font-weight:500;color:#2b3036}"
    ".shko-tile__dot{flex:none;width:8px;height:8px;border-radius:50%;background:#c4c9cf;transform:translateY(-1px)}"
    ".shko-tile--recent .shko-tile__dot{background:#c2410c}"
    ".shko-tile--recent .shko-tile__latest b{font-weight:600}"
)

RECENT_DAYS = 14  # an orange dot marks collections updated within this many days

SKIP_H2 = re.compile(r"^(sources|references|see also|archives|help preserve|香港中文報道|related|further reading)",
                     re.I)
MAX_SUBS = 4


def read(fname):
    path = os.path.join(VAULT, fname + ".md")
    with open(path, encoding="utf-8") as f:
        text = f.read()
    m = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
    fm, body = (m.group(1), m.group(2)) if m else ("", text)

    def field(k):
        mm = re.search(r"^%s:\s*(.*)$" % k, fm, re.M)
        return mm.group(1).strip().strip("'\"") if mm else ""
    upd = field("updated")
    return {
        "fname": fname,
        "id": field("id"),
        "title": field("title"),
        "updated": int(upd) if upd.isdigit() else 0,
        "body": body,
    }


def clean_title(t):
    """'🔥 Hong Kong Fire 2025' / '✊ Faces|鎮壓面孔' -> English part, no emoji."""
    t = t.split("|")[0]
    t = re.sub(r"^[^\w(]+", "", t, flags=re.U)  # leading emoji / symbols
    return t.strip()


def menu_emoji(t):
    """The emoji the sidebar shows for this hub ('🔥 Hong Kong Fire 2025' -> '🔥'), or ''."""
    m = re.match(r"^([^\w\s(\"']+)\s", t.split("|")[0], flags=re.U)
    return m.group(1) if m else ""


def slug(heading):
    """Dendron (github-slugger) heading anchor."""
    s = heading.strip().lower()
    s = re.sub(r"[^\w\- ]", "", s, flags=re.U)
    return s.replace(" ", "-")


MONTHS = {m: i for i, m in enumerate(
    ["january", "february", "march", "april", "may", "june", "july", "august",
     "september", "october", "november", "december"], 1)}


def heading_date(h):
    """A date a heading carries, e.g. '(December 2026)' or '(2026)', as (y, m)."""
    m = re.search(r"(%s)\s+(20\d\d)" % "|".join(MONTHS), h, re.I)
    if m:
        return (int(m.group(2)), MONTHS[m.group(1).lower()])
    m = re.search(r"\b(20\d\d)\b", h)
    return (int(m.group(1)), 0) if m else None


def url(note, anchor=None):
    return "/notes/%s/%s" % (note["id"], ("#" + anchor) if anchor else "")


def day(ms):
    return dt.datetime.fromtimestamp(ms / 1000, dt.timezone.utc).date() if ms else None


def tile(fname, icon, zh, intro, display=None, today=None):
    hub = read(fname)
    kids = []
    for p in sorted(glob.glob(os.path.join(VAULT, fname + ".*.md"))):
        child = os.path.basename(p)[:-3]
        if child.count(".") != fname.count(".") + 1 or child.endswith(".schema"):
            continue
        kids.append(read(child))
    cap = lambda ms: min(ms, int(dt.datetime.combine(today, dt.time.max, dt.timezone.utc).timestamp() * 1000))

    if kids:
        kids.sort(key=lambda n: n["updated"], reverse=True)
        subs = [{"title": clean_title(k["title"]), "url": url(k), "updated": str(day(cap(k["updated"])))}
                for k in kids]
        newest = max([hub] + kids, key=lambda n: n["updated"])
        latest = {"title": clean_title(newest["title"]) if newest is not hub else None,
                  "url": url(newest), "date": str(day(cap(newest["updated"])))}
        kind = "pages"
    else:
        h2s = [h.strip() for h in re.findall(r"^## (.+)$", hub["body"], re.M)]
        h2s = [h for h in h2s if not SKIP_H2.match(re.sub(r"^[^\w]+", "", h, flags=re.U))]
        subs = [{"title": re.sub(r"[*_`]", "", h.split("|")[0]).strip(), "url": url(hub, slug(h)), "updated": None}
                for h in h2s]
        # A heading counts as "latest" only if it is dated within the past year
        # (a section titled "(2019)" is history, not news).
        recent = (today.year - 1, today.month)
        dated = [(heading_date(s["title"]), s) for s in subs
                 if heading_date(s["title"]) and heading_date(s["title"]) >= recent]
        newest_sec = max(dated, key=lambda x: x[0])[1] if dated else None
        latest = {"title": newest_sec["title"] if newest_sec else None,
                  "url": newest_sec["url"] if newest_sec else url(hub),
                  "date": str(day(cap(hub["updated"])))}
        if newest_sec:  # surface the newest section first
            subs = [newest_sec] + [s for s in subs if s is not newest_sec]
        kind = "sections"
    return {
        "fname": fname, "icon": icon, "emoji": menu_emoji(hub["title"]), "title": display or clean_title(hub["title"]) or fname,
        "recent": (today - dt.date.fromisoformat(latest["date"])).days <= RECENT_DAYS,
        "zh": zh, "intro": intro, "url": url(hub), "kind": kind,
        "count": len(subs), "subs": subs[:MAX_SUBS], "latest": latest,
    }


def build(today=None):
    today = today or dt.datetime.now(dt.timezone.utc).date()
    return [tile(*h, today=today) for h in HUBS]


def fmt_date(iso):
    d = dt.date.fromisoformat(iso)
    return "%d %s %d" % (d.day, d.strftime("%b"), d.year)


def render(tiles):
    """Design A ("Cards", chosen 20 Dec 2026). Styles are emitted inline (CSS above)."""
    e = html.escape
    out = [START, '<style>' + CSS + '</style>', '<div class="shko-grid">']
    for t in tiles:
        lt = t["latest"]
        # The newest sub-section is listed first; tag it when the collection is recent.
        tag_first = t["recent"] and lt["title"] and t["subs"] and t["subs"][0]["title"] == lt["title"]
        subs = "".join('<li><a href="%s">%s</a>%s</li>' % (
            e(s["url"]), e(s["title"]), '<span class="shko-tile__new">latest</span>' if (i == 0 and tag_first) else "")
            for i, s in enumerate(t["subs"]))
        more = t["count"] - len(t["subs"])
        if more > 0:
            subs += '<li class="shko-tile__more"><a href="%s">+ %d more</a></li>' % (e(t["url"]), more)
        # Same emoji as the sidebar menu (from the hub's title:); line icon only as fallback.
        if t["emoji"]:
            icon = '<span class="shko-tile__icon" aria-hidden="true"><span class="shko-tile__emoji">%s</span></span>' % e(t["emoji"])
        else:
            icon = ('<span class="shko-tile__icon"><svg width="30" height="30" viewBox="0 0 24 24" fill="none" '
                    'stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" '
                    'aria-hidden="true"><path d="%s"></path></svg></span>' % e(t["icon"]))
        out.append(
            '<div class="shko-tile%s">'
            '<a class="shko-tile__head" href="%s">'
            '%s'
            '<span class="shko-tile__name"><span class="shko-tile__title">%s</span>'
            '<span class="shko-tile__zh" lang="zh-Hant">%s</span></span></a>'
            '<p class="shko-tile__intro">%s</p>'
            '<ul class="shko-tile__subs">%s</ul>'
            '<p class="shko-tile__latest"><span class="shko-tile__dot" aria-hidden="true"></span>'
            '<span><b>Updated %s</b></span></p>'
            '</div>' % (" shko-tile--recent" if t["recent"] else "", e(t["url"]), icon,
                        e(t["title"]), e(t["zh"]), e(t["intro"]), subs, fmt_date(lt["date"])))
    out += ["</div>", END]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--json", action="store_true")
    g.add_argument("--write", action="store_true")
    g.add_argument("--check", action="store_true")
    a = ap.parse_args()
    tiles = build()
    if a.json:
        print(json.dumps(tiles, ensure_ascii=False, indent=1))
        return
    path = os.path.join(VAULT, "root.md")
    with open(path, encoding="utf-8") as f:
        text = f.read()
    if START not in text or END not in text:
        sys.exit("root.md has no %s … %s block" % (START, END))
    new = text[:text.index(START)] + render(tiles) + text[text.index(END) + len(END):]
    if a.check:
        sys.exit(0 if new == text else 1)
    if new != text:
        with open(path, "w", encoding="utf-8") as f:
            f.write(new)
    print("home grid: %d tiles" % len(tiles))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
build_archive_register.py — generate the list of copies we hold.

Every capture writes a provenance JSON next to its files in the private bucket
(r2:shko/fulltext/<name>/<ts>.json). This script turns those records into:

  reports/archived/register.json   one entry per saved URL (the data)
  reports/archived/README.md       index: totals by month and by source
  reports/archived/YYYY-MM.md      the copies saved that month
  issue #60                        its "latest" section (--issue)

Nothing here is edited by hand, so the list costs the same to maintain at 50 or
5,000 entries. The only hand-kept file is reports/archived/permissions.json:
{"<url or hostname>": "what the owner agreed, when"}.

    python3 scripts/build_archive_register.py --sync --write   # after a sweep
    python3 scripts/build_archive_register.py --add NAME       # one browser capture
    python3 scripts/build_archive_register.py --write          # citations changed
    python3 scripts/build_archive_register.py --issue          # refresh issue #60
    python3 scripts/build_archive_register.py --report         # what is still unsaved

--add takes captures/NAME.{html,txt,png,json} from capture_stealth.py, stores
them privately and makes the tiny thumbnail that is shown publicly.
"""
import argparse
import collections
import datetime as dt
import glob
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import capture_refs  # noqa: E402
import fetch_extract  # noqa: E402

OUT = os.path.join(ROOT, "reports", "archived")
DATA = os.path.join(OUT, "register.json")
PERM = os.path.join(OUT, "permissions.json")
REMOTE = "r2:%s/%s" % (fetch_extract.R2_PRIVATE_BUCKET, fetch_extract.R2_PREFIX)
THUMBS = "archived-thumbs"
SITE = "https://savehkonline.org/notes/"
ISSUE = "60"
MIN_TEXT = 300  # shorter than this and the page was a shell, a teaser or a login wall

# A browser check saved instead of the page, and sites that show only an opening
# paragraph or two without a subscription: neither is a copy of the article.
CHECK_PAGE = re.compile(r"^(verify your browser|just a moment|attention required|access denied|are you a robot)", re.I)
PREVIEW = ("bloomberg.com",)
MIN_PREVIEW = 2500

# Not article copies: licences, tools, catalogues and files under open licences.
SKIP = ("creativecommons.org", "commons.wikimedia.org", "imdb.com", "webrecorder",
        "drive.google.com", "thingiverse.com", "t.me")
# Saved for safety but not listed: posts by individuals, and police wanted lists
# (people first).
SOCIAL = ("police.gov.hk", "facebook.com", "threads.com", "threads.net", "x.com", "twitter.com", "instagram.com")


def host(url):
    return re.sub(r"^www\.", "", url.split("//", 1)[-1].split("/", 1)[0].lower())


def on(url, names):
    h = host(url)
    return any(h == n or h.endswith("." + n) or ("." not in n and n in h) for n in names)


def load(path, default):
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def entry(r):
    e = {"url": r["url"], "title": re.sub(r"\s+", " ", r.get("title") or "").strip(),
         "source": (r.get("sitename") or "").strip() or host(r["url"]),
         "saved": r["captured_at"][:10], "ts": r["captured_at"],
         "sha256": r.get("file_sha256") or r.get("html_sha256"),
         "text_chars": r.get("text_chars") or 0}
    if r.get("file_ext"):
        e["file"] = r["file_ext"].lstrip(".")
    for k in ("screenshot_sha256", "thumb"):
        if r.get(k):
            e[k] = r[k]
    return e


def complete(e):
    if CHECK_PAGE.match(e.get("title") or ""):
        return False
    if on(e["url"], PREVIEW) and e["text_chars"] < MIN_PREVIEW:
        return False
    return bool(e.get("file") or e.get("screenshot_sha256")) or e["text_chars"] >= MIN_TEXT


def merge(reg, e):
    """Newest complete copy wins; a poor re-capture never replaces a good one."""
    old = reg.get(e["url"])
    if old and (complete(old), old["ts"]) >= (complete(e), e["ts"]):
        return
    reg[e["url"]] = e


def sync(reg):
    with tempfile.TemporaryDirectory() as d:
        subprocess.run([fetch_extract._rclone(), "copy", REMOTE, d, "--include", "*.json",
                        "--transfers", "16"], check=True)
        for f in glob.glob(d + "/*/*.json"):
            r = load(f, {})
            if r.get("status") != "ok":
                continue
            if "html_sha256" in r and not r.get("file_ext") and is_mangled(r):
                continue
            merge(reg, entry(r))


def is_mangled(r):
    """PDF/Office files saved as decoded text before 25 Dec 2026: unusable."""
    return not r.get("title") and not r.get("text_chars")


def add(reg, name, with_thumb=True):
    base = os.path.join(ROOT, "captures", name)
    r = load(base + ".json", None)
    if not r or r.get("status") != "ok":
        sys.exit("--add: %s.json is missing or not an ok capture" % base)
    key = "%s/%s" % (capture_refs.name_for(r["url"]),
                     dt.datetime.fromisoformat(r["captured_at"]).strftime("%Y%m%dT%H%M%SZ"))
    if os.path.exists(base + ".png"):
        with open(base + ".png", "rb") as f:
            r["screenshot_sha256"] = hashlib.sha256(f.read()).hexdigest()
    if with_thumb and os.path.exists(base + ".png"):
        thumb = "%s.jpg" % capture_refs.name_for(r["url"])
        with tempfile.TemporaryDirectory() as d:
            t = os.path.join(d, thumb)
            subprocess.run(["convert", base + ".png", "-gravity", "north", "-crop", "1265x1700+0+0",
                            "+repage", "-resize", "110x", "-strip", "-quality", "60", t], check=True)
            fetch_extract.upload_r2(t, "%s/%s" % (THUMBS, thumb))
        r["thumb"] = thumb
    r["r2"] = {"bucket": fetch_extract.R2_PRIVATE_BUCKET,
               "key_prefix": "%s/%s" % (fetch_extract.R2_PREFIX, key)}
    with open(base + ".json", "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=2)
    for ext in (".html", ".txt", ".png", ".json"):  # the record goes last
        if os.path.exists(base + ext):
            fetch_extract.upload_r2(base + ext, r["r2"]["key_prefix"] + ext,
                                    bucket=fetch_extract.R2_PRIVATE_BUCKET)
    merge(reg, entry(r))


def citations():
    """url -> [(page title, page url)] for every vault page that cites it."""
    out = collections.defaultdict(list)
    for p in sorted(glob.glob(os.path.join(ROOT, "vault", "*.md"))):
        with open(p, encoding="utf-8") as f:
            text = f.read()
        i = re.search(r"^id: (\S+)", text, re.M)
        t = re.search(r"^title: (.+)$", text, re.M)
        if not i or not t:
            continue
        title = t.group(1).strip().strip("\"'").split("|")[0].strip()
        for u in capture_refs.collect([p]):
            out[u].append((title, SITE + i.group(1) + "/"))
    return out


def listed(reg):
    return [e for e in reg.values() if complete(e) and not on(e["url"], SKIP + SOCIAL)]


def missing(urls, reg=None):
    reg = {e["url"]: e for e in load(DATA, [])} if reg is None else reg
    return [u for u in urls if not on(u, SKIP + SOCIAL) and not (u in reg and complete(reg[u]))]


def cell(s):
    return re.sub(r"([\[\]|<>*_`])", r"\\\1", s)


def link(label, url):
    return "[%s](%s)" % (cell(label), url.replace("(", "%28").replace(")", "%29").replace("|", "%7C"))


def permission(e, perm):
    return perm.get(e["url"]) or perm.get(host(e["url"])) or ""


def thumb(e):
    if not e.get("thumb"):
        return ""
    return '<img src="%s/%s/%s" width="110" alt="Tiny thumbnail of the saved page"><br>' % (
        fetch_extract.R2_PUBLIC_BASE, THUMBS, e["thumb"])


def row(e, cites, perm):
    seen, pages = set(), []
    for t, u in cites.get(e["url"], []):
        if u not in seen:
            seen.add(u)
            pages.append(link(t, u))
    label = e["title"] or os.path.basename(e["url"].split("?")[0]) or e["url"]
    if e.get("file"):
        label += " (%s)" % e["file"].upper()
    ok = permission(e, perm)
    return "| %s | %s%s | %s | %s | `%s` |" % (
        e["saved"], thumb(e), link(label, e["url"]) + (" ✅ " + cell(ok) if ok else ""),
        cell(host(e["url"])), "<br>".join(pages) or "no longer cited", e["sha256"][:16])


NOTE = "<!-- Generated by scripts/build_archive_register.py. Do not edit by hand. -->\n\n"


def render(reg):
    cites, perm = citations(), load(PERM, {})
    items = sorted(listed(reg), key=lambda e: (e["ts"], e["url"]), reverse=True)
    months = collections.OrderedDict()
    for e in items:
        months.setdefault(e["saved"][:7], []).append(e)
    files = {}
    for m, es in months.items():
        name = dt.date(int(m[:4]), int(m[5:]), 1).strftime("%B %Y")
        files[m + ".md"] = NOTE + "# 🔑 Copies saved in %s\n\n%d pages, newest first. [What this list is, and how to request a copy](README.md)\n\n" % (name, len(es)) + \
            "| Saved | Page | Source | Cited on | Fingerprint |\n|---|---|---|---|---|\n" + \
            "\n".join(row(e, cites, perm) for e in es) + "\n"
    src = collections.Counter(host(e["url"]) for e in items)
    top = ["| %s | %d |" % (cell(h), n) for h, n in src.most_common(25)]
    rest = len(src) - len(top)
    files["README.md"] = NOTE + """# 🔑 Copies we hold

**%d web pages and documents** from %d sources, saved in case the originals disappear. The copyright belongs to the people who published them, so the copies are **not public**: each entry links to the original. We will share a copy here once its owner agrees.

**To request a copy, or to give permission as the owner,** see [issue #%s](https://github.com/China-Digital-Times-CDT/wepreserve/issues/%s).

## By month

| Saved in | Pages |
|---|---|
%s

## By source

| Source | Pages |
|---|---|
%s
%s
## Reading the list

- **Fingerprint** is the first 16 characters of the SHA-256 of the saved file. The full value is in [register.json](register.json). It lets anyone confirm later that a copy has not been altered.
- **✅** marks a copy whose owner has given permission. No mark means permission has not been given.
- Posts by individuals on social media, and police wanted lists, are kept but not listed. Pages that came out empty, or stopped at a login wall, are not listed either.
""" % (len(items), len(src), ISSUE, ISSUE,
       "\n".join("| [%s](%s.md) | %d |" % (m, m, len(es)) for m, es in months.items()),
       "\n".join(top), ("\nand %d more sources.\n" % rest) if rest > 0 else "")
    return files, items


def write(reg):
    os.makedirs(OUT, exist_ok=True)
    data = sorted(reg.values(), key=lambda e: e["url"])
    with open(DATA, "w", encoding="utf-8") as f:
        f.write("[\n" + ",\n".join(json.dumps(e, ensure_ascii=False, sort_keys=True) for e in data) + "\n]\n")
    if not os.path.exists(PERM):
        with open(PERM, "w") as f:
            f.write("{}\n")
    files, items = render(reg)
    for name, text in files.items():
        with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
            f.write(text)
    print("register: %d saved, %d listed, %d monthly file(s)" % (len(reg), len(items), len(files) - 1))


def issue(reg):
    """Rewrite only the generated block of issue #60."""
    _, items = render(reg)
    shots = [e for e in items if e.get("thumb")][:10]
    base = "https://github.com/China-Digital-Times-CDT/wepreserve/blob/main/reports/archived/"
    block = "<!-- latest:start -->\n**[See the full list of copies we hold](%sREADME.md)**, by month and by source.\n\n" % base
    block += "Latest pages saved with a screenshot (the thumbnails are too small to read on purpose):\n\n| Saved | Page as saved | Work | Source |\n|---|---|---|---|\n"
    block += "\n".join("| %s | %s | %s | %s |" % (e["saved"], thumb(e)[:-4], link(e["title"], e["url"]), cell(host(e["url"]))) for e in shots)
    block += "\n<!-- latest:end -->"
    body = subprocess.run(["gh", "issue", "view", ISSUE, "--json", "body", "-q", ".body"], check=True,
                          capture_output=True, text=True, cwd=ROOT).stdout.replace("\r", "")
    new, n = re.subn(r"<!-- latest:start -->.*?<!-- latest:end -->", lambda m: block, body, flags=re.S)
    if n != 1:
        sys.exit("issue #%s has no latest:start/latest:end block" % ISSUE)
    if new.strip() != body.strip():
        subprocess.run(["gh", "issue", "edit", ISSUE, "--body-file", "-"], input=new, check=True, text=True, cwd=ROOT)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--sync", action="store_true")
    ap.add_argument("--add", action="append", metavar="NAME", default=[])
    ap.add_argument("--no-thumb", action="store_true",
                    help="with --add: publish no thumbnail (use when nobody has looked at the page)")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--issue", action="store_true")
    ap.add_argument("--report", action="store_true")
    a = ap.parse_args()
    reg = {e["url"]: e for e in load(DATA, [])}
    if a.sync:
        sync(reg)
    for name in a.add:
        add(reg, name, not a.no_thumb)
    if a.sync or a.add or a.write:
        write(reg)
    if a.issue:
        issue(reg)
    if a.report:
        m = missing(citations(), reg)
        print("cited but not saved: %d" % len(m))
        for u in m:
            print("  " + u)


if __name__ == "__main__":
    main()

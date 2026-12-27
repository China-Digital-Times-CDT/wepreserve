#!/usr/bin/env python3
"""Give every sites.* status pill, and every [archived] mark, its look inline.

The site's Next.js template rebuilds <head> on hydration and drops the
<style> injected from header.html, so a pill styled only by class shows as
plain text. This adds the equivalent inline style to each pill and note,
keeping the classes (the `status:` frontmatter and classes stay the
machine-readable contract; see reports/README.md "Page status stickers").

    python3 scripts/status_pills.py --write   # restyle all pills in vault/
    python3 scripts/status_pills.py --check   # exit 1 if any pill lacks its inline style

The [archived] mark (class shko-archived; see "Copyrighted sources" in the
README) is a solid green highlight, so it stands apart from ordinary links.
The [preserved] mark (class shko-preserved) is the same shape in slate.

Idempotent: re-run after adding or changing a pill or mark.
"""
import argparse
import glob
import os
import re
import sys

VAULT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "vault")

BASE = ("display:inline-block;font-size:.70rem;font-weight:700;line-height:1;letter-spacing:.04em;"
        "text-transform:uppercase;padding:.36em .66em;border-radius:999px;color:#fff;vertical-align:middle;"
        "white-space:nowrap;box-shadow:0 1px 2px rgba(0,0,0,.2);"
        "font-family:system-ui,-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;")
FILL = {"live": "#15803d", "atrisk": "#dc2626", "gone": "#4b5563", "blocked": "#b45309"}
NOTE = "font-size:.82rem;color:#5b616b;margin-left:.55em;font-style:italic;"

ARCHIVED = ("background:#2b861a;color:#fff;padding:.08em .3em;text-decoration:none;border-bottom:0;"
            "white-space:nowrap;font-style:normal;")
# Same shape as [archived], slate instead of green: an open document with a fingerprint.
PRESERVED = ARCHIVED.replace("#2b861a", "#475569")

PILL = re.compile(r'<span class="shko-status shko-status--(live|atrisk|gone|blocked)"(?: style="[^"]*")?>')
NOTE_RE = re.compile(r'<span class="shko-status__note"(?: style="[^"]*")?>')
ARCHIVED_RE = re.compile(r'<(a|span) class="shko-archived"(?: style="[^"]*")?')

PRESERVED_RE = re.compile(r'<a class="shko-preserved"(?: style="[^"]*")?')


def restyle(text):
    text = PRESERVED_RE.sub('<a class="shko-preserved" style="%s"' % PRESERVED, text)
    text = ARCHIVED_RE.sub(lambda m: '<%s class="shko-archived" style="%s"' % (m.group(1), ARCHIVED), text)
    text = PILL.sub(lambda m: '<span class="shko-status shko-status--%s" style="%sbackground:%s;">'
                    % (m.group(1), BASE, FILL[m.group(1)]), text)
    return NOTE_RE.sub('<span class="shko-status__note" style="%s">' % NOTE, text)


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--write", action="store_true")
    g.add_argument("--check", action="store_true")
    a = ap.parse_args()
    stale = []
    for path in sorted(glob.glob(os.path.join(VAULT, "*.md"))):
        with open(path, encoding="utf-8") as f:
            text = f.read()
        if not any(c in text for c in ("shko-status", "shko-archived", "shko-preserved")):
            continue
        new = restyle(text)
        if new != text:
            stale.append(os.path.basename(path))
            if a.write:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(new)
    verb = "restyled" if a.write else "need restyling"
    print("status pills: %d page(s) %s%s" % (len(stale), verb, (": " + ", ".join(stale)) if stale else ""))
    if a.check and stale:
        sys.exit(1)


if __name__ == "__main__":
    main()

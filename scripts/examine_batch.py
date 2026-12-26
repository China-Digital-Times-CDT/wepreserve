#!/usr/bin/env python3
"""Which pages are examined this week, and do their links still work?

Every vault page belongs to one of four fixed groups (from its file name), and
the groups take turns by week, so each page is read closely every four weeks.

  python3 scripts/examine_batch.py                    this week's pages
  python3 scripts/examine_batch.py --date 2027-01-06  another week
  python3 scripts/examine_batch.py --links            also test their outside links

--links must run where outside sites can be reached (not in a cloud session).
A site that refuses automated visits is counted as "refused", never as dead.
"""
import argparse, collections, datetime, glob, os, re, socket, ssl, sys, threading
import urllib.error, urllib.parse, urllib.request, zlib
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
# balanced () inside a URL are kept: .../Statue_(Hong_Kong)
URL = re.compile(r"https?://(?:[^\s()<>\"'\]|]|\([^\s()<>\"']*\))+")
hosts = collections.defaultdict(lambda: threading.Semaphore(3))


class Follow308(urllib.request.HTTPRedirectHandler):
    """Python 3.10 does not follow 308 redirects by itself."""
    def http_error_308(self, req, fp, code, msg, headers):
        return self.http_error_301(req, fp, 301, msg, headers)


opener = urllib.request.build_opener(Follow308)


def pages(day):
    group = day.toordinal() // 7 % 4
    names = sorted(os.path.basename(p) for p in glob.glob(os.path.join(ROOT, "vault", "*.md")))
    return group, len(names), [n for n in names if zlib.crc32(n.encode()) % 4 == group]


def test(url):
    """-> (kind, detail); kind is ok, dead, refused or unsure"""
    parts = urllib.parse.urlsplit(url)
    safe = urllib.parse.urlunsplit(parts._replace(
        path=urllib.parse.quote(parts.path, safe="/%:@!$&'()*+,;=~-._"),
        query=urllib.parse.quote(parts.query, safe="/%:@!$&'()*+,;=~-._?"), fragment=""))
    with hosts[parts.netloc]:
        try:
            req = urllib.request.Request(safe, headers={"User-Agent": UA, "Accept": "*/*"})
            with opener.open(req, timeout=8) as r:
                return "ok", str(r.status)
        except urllib.error.HTTPError as e:
            if e.code in (404, 410):
                return "dead", str(e.code)
            return ("refused" if e.code in (401, 402, 403, 406, 429, 451, 503) else "unsure"), str(e.code)
        except urllib.error.URLError as e:
            if isinstance(e.reason, socket.gaierror):
                return "dead", "site name not found"
            return "unsure", str(e.reason)[:60]
        except (OSError, ssl.SSLError, ValueError) as e:
            return "unsure", type(e).__name__
        except Exception as e:  # malformed reply
            return "unsure", type(e).__name__


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--date", type=datetime.date.fromisoformat, default=datetime.date.today())
    ap.add_argument("--links", action="store_true")
    a = ap.parse_args()
    group, total, names = pages(a.date)
    print(f"# Pages to examine, week of {a.date}: group {group + 1} of 4, {len(names)} of {total} pages\n")
    where = collections.defaultdict(list)
    for n in names:
        text = open(os.path.join(ROOT, "vault", n), encoding="utf-8").read()
        urls = {u.rstrip(".,;:*") for u in URL.findall(text)}
        for u in urls:
            where[u].append(n)
        print(f"- vault/{n} ({len(text) // 1000 + 1}k characters, {len(urls)} links)")
    if not a.links:
        return
    todo = sorted(where)
    with ThreadPoolExecutor(32) as ex:
        res = dict(zip(todo, ex.map(test, todo)))
    count = collections.Counter(k for k, _ in res.values())
    print(f"\n## Links: {len(todo)} tested, " + ", ".join(f"{count[k]} {k}" for k in ("ok", "dead", "refused", "unsure")))
    for kind in ("dead", "unsure"):
        for u in todo:
            if res[u][0] == kind:
                print(f"- {kind} ({res[u][1]}): {u}  [{', '.join(where[u])}]")


if __name__ == "__main__":
    main()

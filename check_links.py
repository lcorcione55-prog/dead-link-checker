#!/usr/bin/env python3
"""Find broken web links in Markdown, HTML and text files."""
import argparse
import os
import re
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

URL = re.compile(r"https?://[^\s<>\"'`\]]+")


def extract_urls(text):
    urls = []
    for url in URL.findall(text):
        url = url.rstrip(".,;:!?*_")
        while url.endswith(")") and url.count(")") > url.count("("):
            url = url[:-1].rstrip(".,;:!?*_")
        urls.append(url)
    return urls


def check(url, timeout=10):
    """Return 'ok', 'broken' or 'unsure', with a reason."""
    for method in ("HEAD", "GET"):
        request = urllib.request.Request(url, method=method, headers={"User-Agent": "dead-link-checker"})
        try:
            with urllib.request.urlopen(request, timeout=timeout):
                return "ok", ""
        except urllib.error.HTTPError as e:
            result = ("broken" if e.code in (404, 410) else "unsure"), f"HTTP {e.code}"
        except Exception as e:
            result = "unsure", str(getattr(e, "reason", e))
    return result


def collect(paths):
    where = {}
    for path in paths:
        files = [path] if os.path.isfile(path) else [
            os.path.join(r, f) for r, _, fs in os.walk(path) if ".git" not in r.split(os.sep)
            for f in fs if f.lower().endswith((".md", ".html", ".htm", ".txt"))]
        for name in files:
            with open(name, encoding="utf-8", errors="replace") as f:
                for url in extract_urls(f.read()):
                    where.setdefault(url, set()).add(name)
    return where


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+")
    args = parser.parse_args()
    for path in args.paths:
        if not os.path.exists(path):
            parser.error(f"not found: {path}")
    where = collect(args.paths)
    with ThreadPoolExecutor(8) as pool:
        results = dict(zip(where, pool.map(check, where)))
    for wanted in ("broken", "unsure"):
        for url, (status, reason) in results.items():
            if status == wanted:
                print(f"{status.upper():7} {url}  ({reason}) in {', '.join(sorted(where[url]))}")
    broken = sum(s == "broken" for s, _ in results.values())
    print(f"\nChecked {len(results)} links, {broken} broken.")
    sys.exit(1 if broken else 0)


if __name__ == "__main__":
    main()

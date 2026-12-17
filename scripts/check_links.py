#!/usr/bin/env python3
"""Open every state reporting link and report the ones that are broken.

Usage:  python3 scripts/check_links.py public/data/state-reporting.json

A link is broken if the page is gone (404 or 410), the site cannot be found, or
it keeps failing. Some government sites refuse automated visits (401, 403, 429)
or are slow; those are listed as "could not check" so a person can open them,
but they do not fail the run. Results go to the GitHub step summary when run in
Actions. Exit code 1 means at least one link is broken.
"""
import json
import os
import socket
import sys
import time
import urllib.error
import urllib.request

TIMEOUT = 25
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; state-link-check)", "Accept": "text/html,application/pdf,*/*"}
GONE = {404, 410}


def open_link(url):
    """Return (status, detail). status is "ok", "broken" or "unchecked"."""
    last = ""
    for attempt in range(2):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=TIMEOUT) as res:
                return "ok", f"HTTP {res.status}"
        except urllib.error.HTTPError as e:
            if e.code in GONE:
                return "broken", f"HTTP {e.code} (page not found)"
            last = f"HTTP {e.code}"
            if e.code in (401, 403, 429):
                return "unchecked", f"{last} (site refused an automated visit)"
        except urllib.error.URLError as e:
            reason = e.reason
            last = "site not found" if isinstance(reason, socket.gaierror) else str(reason)
        except (TimeoutError, socket.timeout):
            last = "timed out"
        except Exception as e:  # noqa: BLE001 - report anything else rather than crash
            last = type(e).__name__
        time.sleep(3 * (attempt + 1))
    return ("broken" if last == "site not found" else "unchecked"), last


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    with open(argv[1], encoding="utf-8") as f:
        data = json.load(f)
    results = {"ok": [], "broken": [], "unchecked": []}
    for code, entry in sorted(data["states"].items()):
        for link in entry.get("links", []):
            status, detail = open_link(link["url"])
            results[status].append((code, link["title"], link["url"], detail))
            print(f"{status.upper():9} {code} {link['url']} {detail}", flush=True)

    total = sum(len(v) for v in results.values())
    lines = [f"## State reporting links: {len(results['ok'])} of {total} opened"]
    for status, heading in (("broken", "Broken: fix or remove"), ("unchecked", "Could not check: open by hand")):
        if results[status]:
            lines += ["", f"### {heading}", ""]
            lines += [f"- {code}: [{title}]({url}) ({detail})" for code, title, url, detail in results[status]]
    for code, title, url, detail in results["broken"]:
        print(f"::warning title=Broken state link::{code}: {url} ({detail})")
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 1 if results["broken"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

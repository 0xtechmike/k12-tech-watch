#!/usr/bin/env python3
"""Publish step for the daily update (no AI involved).

Puts the researched data file in place, sets the update date, and runs every check
against the last published version. Exits non-zero, leaving the site unchanged, if
anything fails.

Usage:
  python3 scripts/prepare_publish.py --new PATH --date YYYY-MM-DD
"""
import argparse
import json
import os
import pathlib
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import check_data  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = "public/data/incidents.json"


def changed_files():
    out = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all"],
                         cwd=ROOT, capture_output=True, text=True, check=True).stdout
    return [line[3:] for line in out.splitlines() if line.strip()]


def comparable(inc):
    """A record without the fields the publish step manages, for change detection."""
    return {k: v for k, v in inc.items() if k not in ("change", "changed_on")}


def mark_changes(new, previous, run_date):
    """Stamp incidents added or changed in this update, for the site's New / Updated tags.

    Done here in plain code by comparing with the last published version, so the tags
    are accurate even when the AI dates a timeline entry by when the news happened.
    """
    old = {i.get("id"): i for i in previous.get("incidents", []) if isinstance(i, dict)}
    for inc in new.get("incidents", []):
        if not isinstance(inc, dict):
            continue
        before = old.get(inc.get("id"))
        if before is None:
            inc["change"], inc["changed_on"] = "new", run_date
        elif comparable(before) != comparable(inc):
            inc["change"], inc["changed_on"] = "updated", run_date
        else:  # unchanged: keep whatever the last published version said
            for k in ("change", "changed_on"):
                if k in before:
                    inc[k] = before[k]
                else:
                    inc.pop(k, None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--new", required=True, help="researched incidents.json")
    ap.add_argument("--date", required=True, help="run date, YYYY-MM-DD")
    args = ap.parse_args()

    if not check_data.is_iso_date(args.date):
        print(f"FAIL: run date must be YYYY-MM-DD, got {args.date!r}")
        return 1

    target = ROOT / DATA
    previous = json.loads(target.read_text(encoding="utf-8"))
    try:
        new = json.loads(pathlib.Path(args.new).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        print(f"FAIL: cannot read the researched data: {e}")
        return 1

    if isinstance(new, dict):
        new["generated"] = args.date  # the publish step, not the AI, records the update date
        mark_changes(new, previous, args.date)
    target.write_text(json.dumps(new, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    others = [f for f in changed_files() if f != DATA]
    if others:
        print("FAIL: only the incident data file may change. Also changed:")
        for f in others:
            print(" -", f)
        return 1

    problems = check_data.check(new, previous)
    if problems:
        print(f"FAIL: {len(problems)} problem(s); nothing will be published")
        for p in problems:
            print(" -", p)
        return 1
    print(f"OK: {len(new['incidents'])} incidents ready to publish for {args.date}")

    # Possible duplicates don't stop publishing; they are flagged for the maintainer's review.
    warnings = check_data.possible_duplicates(new, previous)
    for w in warnings:
        print(f"::warning title=Possible duplicate::{w}")
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as f:
            f.write("## Possible duplicates to review\n\n")
            f.write("".join(f"- {w}\n" for w in warnings) if warnings else "None found.\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())

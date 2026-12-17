#!/usr/bin/env python3
"""Check EdTech Security Watcher incident data before it is published.

Usage:
  python3 scripts/check_data.py public/data/incidents.json [--previous PATH]

--previous is the last published version of the file. When given, every incident ID in it
must still be present (incidents are never deleted; withdrawn ones stay, marked "withdrawn").

Exits 0 when the data passes, 1 with a list of problems when it does not. Uses only the
Python standard library, so it runs anywhere without installing anything.
"""
import json
import pathlib
import re
import sys
from datetime import date
from urllib.parse import urlparse

STATUSES = {"LIVE", "RESEARCHING", "ADDRESSING", "RESOLVED"}
REQUIRED = [
    "id", "title", "status", "sector", "region", "scope", "states", "k12_relevant", "severity", "severity_why",
    "started", "date_text", "added", "last_updated", "status_note", "briefing", "facts",
    "stated_cause", "affected", "reporting", "next_steps", "draft_comms", "updates", "sources",
]
SCOPES = {"state", "national", "worldwide"}
US_STATES = set("""AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY
NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY PR GU VI AS MP""".split())
DATE_FIELDS = ["started", "added", "last_updated", "resolved_on"]
ID_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*-\d{4}-\d{2}-\d{2}$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

# Redirect, proxy and link-shortener hosts: links must point at the real page.
BLOCKED_HOSTS = {
    "tollbit.theregister.com", "stspg.io", "bit.ly", "t.co", "tinyurl.com", "ow.ly", "lnkd.in",
    "buff.ly", "rebrand.ly", "news.google.com", "l.facebook.com", "lm.facebook.com", "out.reddit.com",
}

# Text that looks like a credential. Any match fails the run.
CREDENTIAL_PATTERNS = [
    ("Anthropic API key", re.compile(r"sk-ant-[A-Za-z0-9_-]{8,}")),
    ("OpenAI-style API key", re.compile(r"\bsk-[A-Za-z0-9]{20,}")),
    ("GitHub token", re.compile(r"\b(?:ghp|ghs|gho|ghu|ghr)_[A-Za-z0-9]{20,}")),
    ("GitHub fine-grained token", re.compile(r"github_pat_[A-Za-z0-9_]{20,}")),
    ("AWS access key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("password assignment", re.compile(r"(?i)\bpass(?:word|wd)\s*[:=]\s*\S+")),
    ("token assignment", re.compile(r"(?i)\b(?:api[_-]?key|secret|token)\s*[:=]\s*[A-Za-z0-9_\-]{12,}")),
    ("Social Security number", re.compile(r"\b\d{3}-\d{2}-\d{4}\b")),
]

# Contact details inside draft communications.
URL_IN_TEXT = re.compile(
    r"(?i)\b(?:https?://)?((?:[a-z0-9-]+\.)+(?:com|org|net|gov|edu|us|io|ai|co|info|biz|me|app|dev|uk|ca|au))\b(?:/[^\s\])]*)?")
EMAIL_IN_TEXT = re.compile(r"(?i)\b[a-z0-9._%+-]+@((?:[a-z0-9-]+\.)+[a-z]{2,})\b")
PHONE_IN_TEXT = re.compile(r"(?:\+?1[\s.-]?)?\(?\b\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}\b|\b1-8\d{2}-[A-Z0-9]{3}-[A-Z0-9]{4}\b")


def base_domain(host):
    """Last two labels of a host name, e.g. newsroom.collegeboard.org -> collegeboard.org."""
    parts = host.lower().strip(".").split(".")
    return ".".join(parts[-2:]) if len(parts) >= 2 else host.lower()


def is_iso_date(value):
    if not isinstance(value, str) or not DATE_RE.match(value):
        return False
    try:
        date.fromisoformat(value)
        return True
    except ValueError:
        return False


def check_url(url, where, problems):
    if not isinstance(url, str):
        problems.append(f"{where}: link is not text")
        return None
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        problems.append(f"{where}: link must start with http:// or https:// ({url[:80]})")
        return None
    host = parsed.hostname or ""
    if host in BLOCKED_HOSTS:
        problems.append(f"{where}: redirect or proxy link not allowed ({host})")
    return host


def walk_strings(value, path="$"):
    if isinstance(value, str):
        yield path, value
    elif isinstance(value, dict):
        for k, v in value.items():
            yield from walk_strings(v, f"{path}.{k}")
    elif isinstance(value, list):
        for n, v in enumerate(value):
            yield from walk_strings(v, f"{path}[{n}]")


def check_incident(inc, n, problems):
    where = f"incident {inc.get('id', f'#{n}')}"
    iid = inc.get("id")
    if not isinstance(iid, str) or not ID_RE.match(iid):
        problems.append(f"{where}: ID must look like organization-YYYY-MM-DD")

    if "withdrawn" in inc:
        w = inc["withdrawn"]
        if not (isinstance(w, dict) and is_iso_date(w.get("date")) and isinstance(w.get("reason"), str) and w["reason"].strip()):
            problems.append(f"{where}: withdrawn needs a date (YYYY-MM-DD) and a reason")
        return  # withdrawn records only need their ID and withdrawal notice

    for field in REQUIRED:
        if field not in inc or inc[field] in (None, ""):
            problems.append(f"{where}: missing {field}")

    if inc.get("status") not in STATUSES:
        problems.append(f"{where}: status must be one of {sorted(STATUSES)}")
    sev = inc.get("severity")
    if not (isinstance(sev, int) and not isinstance(sev, bool) and 1 <= sev <= 5):
        problems.append(f"{where}: severity must be a whole number from 1 to 5")
    elif not str(inc.get("severity_why", "")).startswith(f"{sev} "):
        problems.append(f"{where}: severity reason must start with its level, e.g. '{sev} ...'")
    if not isinstance(inc.get("k12_relevant"), bool):
        problems.append(f"{where}: k12_relevant must be true or false")

    scope, states = inc.get("scope"), inc.get("states")
    if scope not in SCOPES:
        problems.append(f"{where}: scope must be state, national or worldwide")
    if not isinstance(states, list) or any(s not in US_STATES for s in states):
        problems.append(f"{where}: states must be a list of two-letter state codes, such as [\"NY\"]")
    elif scope == "state" and not states:
        problems.append(f"{where}: incidents with scope 'state' must list at least one state")

    for field in DATE_FIELDS:
        if field in inc and inc[field] is not None and not is_iso_date(inc[field]):
            problems.append(f"{where}: {field} must be a date written YYYY-MM-DD")
    if inc.get("status") == "RESOLVED" and not inc.get("resolved_on"):
        problems.append(f"{where}: resolved incidents need resolved_on")

    updates = inc.get("updates") or []
    if not updates:
        problems.append(f"{where}: needs at least one timeline entry")
    for u in updates:
        if not is_iso_date(u.get("date")) or not str(u.get("text", "")).strip():
            problems.append(f"{where}: each timeline entry needs a YYYY-MM-DD date and text")
    dates = [u.get("date") for u in updates if is_iso_date(u.get("date"))]
    if dates and inc.get("last_updated") != max(dates):
        problems.append(f"{where}: last_updated must equal the newest timeline date ({max(dates)})")

    sources = inc.get("sources") or []
    if not sources:
        problems.append(f"{where}: needs at least one source")
    source_domains = set()
    for s in sources:
        if not str(s.get("title", "")).strip():
            problems.append(f"{where}: every source needs a title")
        host = check_url(s.get("url"), f"{where} source", problems)
        if host:
            source_domains.add(base_domain(host))

    reporting = inc.get("reporting")
    if not isinstance(reporting, dict) or "summary" not in reporting or not isinstance(reporting.get("items"), list):
        problems.append(f"{where}: reporting needs a summary and a list of items")
    else:
        for item in reporting["items"]:
            if not str(item.get("jurisdiction", "")).strip():
                problems.append(f"{where}: every reporting note needs a jurisdiction label")
            if "source" in item:
                check_url(item["source"].get("url"), f"{where} reporting source", problems)

    drafts = inc.get("draft_comms") or []
    if inc.get("k12_relevant") is True:
        if not any(d.get("audience") == "Staff" for d in drafts):
            problems.append(f"{where}: K-12-relevant incidents need a staff draft")
        if not any(d.get("audience") == "Community" for d in drafts):
            problems.append(f"{where}: K-12-relevant incidents need a community draft")
        if isinstance(reporting, dict) and not reporting.get("items"):
            problems.append(f"{where}: K-12-relevant incidents need reporting notes")
    for d in drafts:
        if d.get("audience") not in ("Staff", "Community", "Board"):
            problems.append(f"{where}: draft audience must be Staff, Community or Board")
        body = f"{d.get('title', '')}\n{d.get('body', '')}"
        for m in EMAIL_IN_TEXT.finditer(body):
            problems.append(f"{where}: draft contains an email address ({m.group(0)}); use a [placeholder]")
        for m in URL_IN_TEXT.finditer(body):
            if base_domain(m.group(1)) not in source_domains:
                problems.append(f"{where}: draft links to {m.group(1)}, which is not a cited source's site; use a [placeholder]")
        for m in PHONE_IN_TEXT.finditer(body):
            problems.append(f"{where}: draft contains a phone number ({m.group(0)}); use a [placeholder]")


# ---------------------------------------------------------------- possible duplicates
# Not a publishing rule: two incidents can legitimately involve the same organization
# (two separate outages a week apart). These are warnings for the maintainer to review.

DUPLICATE_WINDOW_DAYS = 14
TITLE_OVERLAP = 0.5
STOPWORDS = set("""a an and the of for to in on at by with from after over under into is are was
were be been its it this that as or new says say reported report reports incident incidents
outage outages breach breaches attack attacks cyberattack security issue issues data
service services school schools district districts public""".split())


def org_key(incident_id):
    """The organization part of an ID: 'microsoft-365-2026-11-12' -> 'microsoft-365'."""
    return re.sub(r"-\d{4}-\d{2}-\d{2}$", "", str(incident_id))


def title_words(title):
    return {w for w in re.findall(r"[a-z0-9]+", str(title).lower()) if w not in STOPWORDS and len(w) > 2}


def days_apart(a, b):
    try:
        return abs((date.fromisoformat(a) - date.fromisoformat(b)).days)
    except (TypeError, ValueError):
        return None


def possible_duplicates(data, previous):
    """Warn about incidents added in this update that may repeat one already tracked.

    A new incident is flagged when an existing one (or another new one) has the same
    organization in its ID and is still open or started within two weeks, or has a
    closely matching title and started within two weeks.
    """
    old_ids = {i.get("id") for i in (previous or {}).get("incidents", []) if isinstance(i, dict)}
    live = [i for i in data.get("incidents", []) if isinstance(i, dict) and "withdrawn" not in i]
    warnings = []
    for new in (i for i in live if i.get("id") not in old_ids):
        for other in live:
            if other is new or (other.get("id") not in old_ids and other.get("id", "") > new.get("id", "")):
                continue  # compare each pair of new incidents once
            gap = days_apart(new.get("started"), other.get("started"))
            near = gap is not None and gap <= DUPLICATE_WINDOW_DAYS
            reasons = []
            if org_key(new.get("id")) == org_key(other.get("id")) and (near or other.get("status") != "RESOLVED"):
                reasons.append("same organization")
            a, b = title_words(new.get("title")), title_words(other.get("title"))
            if a and b and near and len(a & b) / len(a | b) >= TITLE_OVERLAP:
                reasons.append("similar title")
            if reasons:
                warnings.append(f"New incident {new.get('id')} may duplicate {other.get('id')} "
                                f"({' and '.join(reasons)}; started {gap if gap is not None else '?'} days apart). "
                                "If it is the same event, merge it into the existing incident.")
    return warnings


def check(data, previous=None):
    problems = []
    if not isinstance(data, dict) or not isinstance(data.get("incidents"), list):
        return ["data must be an object with an 'incidents' list"]
    if "status_definitions" in data:
        problems.append("status definitions belong in the site code, not the data file")
    if "watch" in data:
        problems.append("the private watch list must not be in the public data file")
    if not is_iso_date(data.get("generated")):
        problems.append("generated must be a date written YYYY-MM-DD")

    seen = set()
    for n, inc in enumerate(data["incidents"]):
        if not isinstance(inc, dict):
            problems.append(f"incident #{n}: not an object")
            continue
        if inc.get("id") in seen:
            problems.append(f"incident {inc.get('id')}: duplicate ID")
        seen.add(inc.get("id"))
        check_incident(inc, n, problems)

    for path, text in walk_strings(data):
        for label, pattern in CREDENTIAL_PATTERNS:
            if pattern.search(text):
                problems.append(f"{path}: text looks like a {label}; remove it")

    if previous is not None:
        old_ids = {i.get("id") for i in previous.get("incidents", []) if isinstance(i, dict)}
        for missing in sorted(old_ids - seen):
            problems.append(f"incident {missing}: was published before and is now missing (withdraw it instead of deleting it)")
    return problems


# ---------------------------------------------------------------- state reporting links

LINK_KINDS = {"education", "cyber", "attorney_general"}
MAX_STATE_LINKS = 4
MAX_NOTE_CHARS = 260


# Official state agency sites that do not use .gov or .us. Add one only after confirming it is the agency's own site.
OFFICIAL_NON_GOV = {"myfloridalegal.com", "gadoe.org", "mdek12.org"}


def is_government_host(host):
    """State and federal agency sites: *.gov (including pr.gov), the older *.us state domains, or a named exception."""
    return host.endswith(".gov") or host.endswith(".us") or base_domain(host) in OFFICIAL_NON_GOV


def check_state_links(data):
    """Check public/data/state-reporting.json, the hand-maintained list of state reporting pages."""
    problems = []
    if not isinstance(data, dict) or not isinstance(data.get("states"), dict):
        return ["state links: top level must be an object with a 'states' object"]
    if not is_iso_date(data.get("checked")):
        problems.append("state links: 'checked' must be a YYYY-MM-DD date")
    for code, entry in data["states"].items():
        where = f"state links {code}"
        if code not in US_STATES:
            problems.append(f"{where}: unknown state code")
        links = entry.get("links") if isinstance(entry, dict) else None
        if not isinstance(links, list):
            problems.append(f"{where}: 'links' must be a list")
            continue
        if len(links) > MAX_STATE_LINKS:
            problems.append(f"{where}: at most {MAX_STATE_LINKS} links")
        for n, link in enumerate(links):
            lw = f"{where} link {n + 1}"
            if not isinstance(link, dict):
                problems.append(f"{lw}: must be an object")
                continue
            if link.get("kind") not in LINK_KINDS:
                problems.append(f"{lw}: kind must be one of {sorted(LINK_KINDS)}")
            for field in ("agency", "title", "url"):
                if not isinstance(link.get(field), str) or not link[field].strip():
                    problems.append(f"{lw}: missing {field}")
            url = link.get("url")
            if isinstance(url, str) and url:
                host = check_url(url, lw, problems)
                if host is not None and urlparse(url).scheme != "https":
                    problems.append(f"{lw}: link must use https")
                if host and not is_government_host(host):
                    problems.append(f"{lw}: link must be an official government site (.gov or .us), not {host}")
            note = link.get("note", "")
            if not isinstance(note, str) or len(note) > MAX_NOTE_CHARS:
                problems.append(f"{lw}: note must be text of at most {MAX_NOTE_CHARS} characters")
        for path, text in walk_strings(entry, where):
            if EMAIL_IN_TEXT.search(text) or PHONE_IN_TEXT.search(text):
                problems.append(f"{path}: no email addresses or phone numbers; link to the official page instead")
    return problems


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    try:
        data = json.loads(pathlib.Path(argv[1]).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        print(f"FAIL: cannot read {argv[1]}: {e}")
        return 1
    if "--state-links" in argv:
        problems = check_state_links(data)
        if problems:
            print(f"FAIL: {len(problems)} problem(s)")
            for p in problems:
                print(" -", p)
            return 1
        print(f"OK: reporting links for {len(data['states'])} states passed all checks")
        return 0
    previous = None
    if "--previous" in argv:
        prev_path = argv[argv.index("--previous") + 1]
        try:
            previous = json.loads(pathlib.Path(prev_path).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as e:
            print(f"FAIL: cannot read previous version {prev_path}: {e}")
            return 1
    problems = check(data, previous)
    if problems:
        print(f"FAIL: {len(problems)} problem(s)")
        for p in problems:
            print(" -", p)
        return 1
    print(f"OK: {len(data['incidents'])} incidents passed all checks")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

#!/usr/bin/env python3
"""Tests for check_data.py: the launch data passes, and one broken copy per rule fails.

Run:  python3 -m unittest scripts/test_check_data.py
"""
import copy
import json
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import check_data  # noqa: E402

DATA = json.loads((pathlib.Path(__file__).resolve().parent.parent / "public" / "data" / "incidents.json").read_text())


def first_k12(d):
    return next(i for i in d["incidents"] if i["k12_relevant"])


class CheckData(unittest.TestCase):
    def assertFailsWith(self, data, fragment, previous=None):
        problems = check_data.check(data, previous)
        self.assertTrue(any(fragment in p for p in problems), f"expected '{fragment}' in {problems}")

    def broken(self):
        return copy.deepcopy(DATA)

    def test_launch_data_passes(self):
        self.assertEqual(check_data.check(DATA, previous=DATA), [])

    def test_missing_source(self):
        d = self.broken(); d["incidents"][0]["sources"] = []
        self.assertFailsWith(d, "needs at least one source")

    def test_missing_field(self):
        d = self.broken(); del d["incidents"][0]["briefing"]
        self.assertFailsWith(d, "missing briefing")

    def test_bad_status(self):
        d = self.broken(); d["incidents"][0]["status"] = "OPEN"
        self.assertFailsWith(d, "status must be one of")

    def test_bad_severity(self):
        d = self.broken(); d["incidents"][0]["severity"] = 7
        self.assertFailsWith(d, "severity must be a whole number")

    def test_javascript_link(self):
        d = self.broken(); d["incidents"][0]["sources"][0]["url"] = "javascript:alert(1)"
        self.assertFailsWith(d, "must start with http")

    def test_redirect_link(self):
        d = self.broken(); d["incidents"][0]["sources"][0]["url"] = "https://tollbit.theregister.com/x"
        self.assertFailsWith(d, "redirect or proxy link")

    def test_draft_unofficial_link(self):
        d = self.broken(); i = first_k12(d)
        i["draft_comms"][0]["body"] += "\nReset your password at college-board-help.com/reset"
        self.assertFailsWith(d, "not a cited source's site")

    def test_draft_official_link_allowed(self):
        d = self.broken(); i = next(x for x in d["incidents"] if x["id"].startswith("college-board"))
        i["draft_comms"][0]["body"] += "\nOfficial updates: newsroom.collegeboard.org/securityupdate"
        self.assertEqual(check_data.check(d), [])

    def test_draft_phone_number(self):
        d = self.broken(); i = first_k12(d)
        i["draft_comms"][0]["body"] += "\nCall support at 888-555-0142."
        self.assertFailsWith(d, "phone number")

    def test_draft_email(self):
        d = self.broken(); i = first_k12(d)
        i["draft_comms"][0]["body"] += "\nWrite to help@example.com"
        self.assertFailsWith(d, "email address")

    def test_deleted_incident(self):
        d = self.broken(); d["incidents"].pop(0)
        self.assertFailsWith(d, "was published before and is now missing", previous=DATA)

    def test_withdrawn_incident_allowed(self):
        d = self.broken(); i = d["incidents"][0]
        d["incidents"][0] = {"id": i["id"], "withdrawn": {"date": "2026-12-20", "reason": "Reported event was a hoax."}}
        self.assertEqual(check_data.check(d, previous=DATA), [])

    def test_bad_id(self):
        d = self.broken(); d["incidents"][0]["id"] = "Microsoft 365 outage"
        self.assertFailsWith(d, "ID must look like")

    def test_duplicate_id(self):
        d = self.broken(); d["incidents"][1]["id"] = d["incidents"][0]["id"]
        self.assertFailsWith(d, "duplicate ID")

    def test_api_key(self):
        d = self.broken(); d["incidents"][0]["facts"].append("key " + "sk-" + "ant-" + "api03-" + "x" * 16)  # built at run time so the file holds no key-shaped text
        self.assertFailsWith(d, "Anthropic API key")

    def test_github_token(self):
        d = self.broken(); d["incidents"][0]["briefing"] += " ghp_" + "a" * 36
        self.assertFailsWith(d, "GitHub token")

    def test_password(self):
        d = self.broken(); d["incidents"][0]["facts"].append("password: Summer2026!")
        self.assertFailsWith(d, "password assignment")

    def test_bad_date(self):
        d = self.broken(); d["incidents"][0]["started"] = "Dec. 4"
        self.assertFailsWith(d, "started must be a date")

    def test_last_updated_mismatch(self):
        d = self.broken(); d["incidents"][0]["last_updated"] = "2026-01-01"
        self.assertFailsWith(d, "last_updated must equal")

    def test_resolved_without_date(self):
        d = self.broken(); i = next(x for x in d["incidents"] if x["status"] == "RESOLVED")
        i["resolved_on"] = None
        self.assertFailsWith(d, "resolved incidents need resolved_on")

    def test_no_duplicate_warnings_for_launch_data(self):
        self.assertEqual(check_data.possible_duplicates(DATA, DATA), [])

    def _new_copy(self, d, src_id, new_id, **changes):
        src = next(x for x in d["incidents"] if x["id"] == src_id)
        dup = copy.deepcopy(src); dup.update(id=new_id, **changes)
        d["incidents"].append(dup)
        return dup

    def test_duplicate_same_organization(self):
        d = self.broken()
        self._new_copy(d, "turnitin-2026-11-23", "turnitin-2026-11-25", started="2026-11-25",
                       title="Turnitin notifies institutions of exposure")
        w = check_data.possible_duplicates(d, DATA)
        self.assertTrue(any("turnitin-2026-11-25" in x and "same organization" in x for x in w), w)

    def test_duplicate_similar_title_different_id(self):
        d = self.broken()
        self._new_copy(d, "college-board-2026-11-27", "collegeboard-2026-11-28", started="2026-11-28")
        w = check_data.possible_duplicates(d, DATA)
        self.assertTrue(any("collegeboard-2026-11-28" in x and "similar title" in x for x in w), w)

    def test_separate_resolved_event_not_flagged(self):
        d = self.broken()
        self._new_copy(d, "apple-2026-11-17", "apple-2026-12-16", started="2026-12-16",
                       title="Apple Music outage", status="LIVE")
        self.assertEqual(check_data.possible_duplicates(d, DATA), [])

    def test_bad_scope(self):
        d = self.broken(); d["incidents"][0]["scope"] = "regional"
        self.assertFailsWith(d, "scope must be")

    def test_state_scope_needs_state(self):
        d = self.broken(); i = next(x for x in d["incidents"] if x["scope"] == "state")
        i["states"] = []
        self.assertFailsWith(d, "must list at least one state")

    def test_bad_state_code(self):
        d = self.broken(); i = next(x for x in d["incidents"] if x["scope"] == "state")
        i["states"] = ["New York"]
        self.assertFailsWith(d, "two-letter state codes")

    def test_k12_without_community_draft(self):
        d = self.broken(); i = first_k12(d)
        i["draft_comms"] = [x for x in i["draft_comms"] if x["audience"] != "Community"]
        self.assertFailsWith(d, "need a community draft")

    def test_draft_unknown_audience(self):
        d = self.broken(); first_k12(d)["draft_comms"][0]["audience"] = "Families"
        self.assertFailsWith(d, "draft audience must be")

    def test_k12_without_staff_draft(self):
        d = self.broken(); first_k12(d)["draft_comms"] = []
        self.assertFailsWith(d, "need a staff draft")

    def test_status_definitions_in_data(self):
        d = self.broken(); d["status_definitions"] = {"LIVE": "x"}
        self.assertFailsWith(d, "status definitions belong in the site code")

    def test_watch_list_in_data(self):
        d = self.broken(); d["watch"] = []
        self.assertFailsWith(d, "watch list")

    def test_unreadable_file(self):
        path = pathlib.Path(__file__).resolve().parent / "_broken_test.json"
        path.write_text("{not json")
        try:
            self.assertEqual(check_data.main(["check_data.py", str(path)]), 1)
        finally:
            path.unlink()

STATE_LINKS = json.loads((pathlib.Path(__file__).resolve().parent.parent / "public" / "data" / "state-reporting.json").read_text())


class CheckStateLinks(unittest.TestCase):
    def broken(self):
        d = copy.deepcopy(STATE_LINKS)
        return d, d["states"]["NY"]["links"][0]

    def assertFailsWith(self, data, fragment):
        problems = check_data.check_state_links(data)
        self.assertTrue(any(fragment in p for p in problems), f"expected '{fragment}' in {problems}")

    def test_published_links_pass(self):
        self.assertEqual(check_data.check_state_links(STATE_LINKS), [])

    def test_new_york_has_education_link(self):
        kinds = [l["kind"] for l in STATE_LINKS["states"]["NY"]["links"]]
        self.assertIn("education", kinds)

    def test_non_government_site(self):
        d, link = self.broken(); link["url"] = "https://example.com/report"
        self.assertFailsWith(d, "official government site")

    def test_plain_http(self):
        d, link = self.broken(); link["url"] = "http://www.nysed.gov/report"
        self.assertFailsWith(d, "must use https")

    def test_unknown_kind(self):
        d, link = self.broken(); link["kind"] = "vendor"
        self.assertFailsWith(d, "kind must be one of")

    def test_unknown_state(self):
        d = copy.deepcopy(STATE_LINKS); d["states"]["ZZ"] = {"links": []}
        self.assertFailsWith(d, "unknown state code")

    def test_phone_number_in_note(self):
        d, link = self.broken(); link["note"] = "Call 518-555-0100 to report."
        self.assertFailsWith(d, "no email addresses or phone numbers")


if __name__ == "__main__":
    unittest.main()

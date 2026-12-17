#!/usr/bin/env python3
"""Build the launch data for Technology Security Watcher for Education: public/data/incidents.json.

The launch records below were written by hand from the maintainer's private tracker,
then reviewed against the incident-records spec:
  - only incidents that meet the inclusion criteria
  - clean IDs (<organization>-<YYYY-MM-DD>) and titles
  - dated timelines, with last_updated set to the newest timeline date
  - severity rated against the rubric, with the level named in the reason
  - jurisdiction-labeled reporting guidance and a staff draft for every K-12-relevant incident
  - credible sources only (no redirect, proxy or leak-site links)
  - nothing specific to any one district's internal systems, and no personal information

This script does not read the private tracker. Run:  python3 scripts/migrate.py
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "public" / "data" / "incidents.json"
LAUNCH_DATE = "2026-12-16"
NOT_KNOWN = "Not yet known"


# ---------------------------------------------------------------- helpers

def src(title, url):
    return {"title": title, "url": url}


def upd(date, text):
    return {"date": date, "text": text}


def r_item(jurisdiction, text, source=None):
    item = {"jurisdiction": jurisdiction, "text": text}
    if source:
        item["source"] = source
    return item


STATE_VARIES = r_item(
    "State",
    "Student-data privacy and breach-notification laws vary by state, and so do vendor-contract terms. "
    "Check your state's requirements and your contract, and confirm with counsel.",
)
NY_EXAMPLE = r_item(
    "New York (example)",
    "Education Law 2-d and Part 121 of the Commissioner's regulations require third-party contractors to notify "
    "the district of a breach of student data, and set timelines for the district to report to the NYSED Chief "
    "Privacy Officer and notify affected parents.",
    src("NYSED Data Privacy and Security", "https://www.nysed.gov/data-privacy-security"),
)
FERPA = r_item(
    "Federal",
    "FERPA governs disclosure of student education records. The U.S. Department of Education's Student Privacy "
    "Policy Office publishes guidance on responding to data breaches.",
    src("U.S. Department of Education Student Privacy", "https://studentprivacy.ed.gov/"),
)
CISA_REPORT = r_item(
    "Federal",
    "Reporting a cyber incident to CISA is voluntary for school districts. CISA and the FBI can assist with response.",
    src("CISA: Report an incident", "https://www.cisa.gov/report"),
)
IC3_REPORT = r_item(
    "Federal",
    "Ransomware, extortion and threat emails can be reported to the FBI's Internet Crime Complaint Center or local field office.",
    src("FBI IC3", "https://www.ic3.gov/"),
)


def reporting_vendor(vendor):
    return {
        "summary": f"{vendor} is the breached organization. If your district uses {vendor} under a contract or "
                   "data-privacy agreement and student or staff data may be involved, vendor-breach notification "
                   "duties may apply. Requirements vary by state; confirm with counsel.",
        "items": [STATE_VARIES, NY_EXAMPLE, FERPA],
    }


def reporting_district_attack():
    return {
        "summary": "This incident is at another district. Districts that suffer a similar attack may have state "
                   "reporting and notification duties, which vary by state; confirm with counsel and your cyber insurer.",
        "items": [STATE_VARIES, CISA_REPORT, IC3_REPORT],
    }


def reporting_outage():
    return {
        "summary": "Service outages without data exposure don't usually involve breach notification. If district "
                   "data may have been exposed, review your state's requirements and confirm with counsel.",
        "items": [STATE_VARIES],
    }


def reporting_vulnerability():
    return {
        "summary": "A vulnerability alone does not trigger notification. If a server was compromised and student or "
                   "staff data may have been accessed, state breach-notification and student-data laws may apply. "
                   "Requirements vary by state; confirm with counsel and your cyber insurer.",
        "items": [STATE_VARIES, CISA_REPORT, NY_EXAMPLE],
    }


def staff_draft_nearby_attack(event_line):
    return {
        "audience": "Staff",
        "title": "Staff reminder after recent school cyberattacks",
        "body": (
            "Subject: A reminder about cybersecurity\n\n"
            "Hello,\n\n"
            f"{event_line} Attacks on schools often start with a phishing email or a stolen password.\n\n"
            "Please help protect our schools:\n"
            "- Be cautious with unexpected emails that ask you to sign in, open a file or approve a sign-in request.\n"
            "- Never approve a multi-factor prompt you did not start.\n"
            "- Report anything suspicious to [help desk contact] right away. Reporting a mistake quickly matters more than avoiding it.\n\n"
            "If we ever have a technology disruption, we will share instructions through [backup communication channel].\n\n"
            "[Name], [Title]"
        ),
    }


def community_draft_nearby_attack():
    return {
        "audience": "Community",
        "title": "Community notice: how we protect district systems (after recent school cyberattacks)",
        "body": (
            "Subject: How we protect student and family information\n\n"
            "Dear families and community members,\n\n"
            "You may have seen news about cyberattacks that disrupted several school districts, in some cases closing schools "
            "for days. [District name] has not been affected. We want to share what we do to protect student and family "
            "information and keep schools running:\n"
            "- [Summary of protections, for example: multi-factor sign-in for staff, regular backups kept offline, ongoing staff training.]\n"
            "- We have plans to keep schools open and communicate with you if our systems are ever disrupted.\n\n"
            "How you can help:\n"
            "- Be cautious of unexpected emails, texts or calls that claim to be from the district and ask for passwords, payments or personal information.\n"
            "- If you are unsure whether a message is from us, contact [school office contact] directly.\n\n"
            "If we ever have a technology disruption, we will share updates through [backup communication channel].\n\n"
            "[Name], [Title]"
        ),
    }


def community_draft_resolved_outage(service, window, effect):
    return {
        "audience": "Community",
        "title": f"Community notice: {service} disruption (resolved; use if families noticed it)",
        "body": (
            f"Subject: {service} disruption (resolved)\n\n"
            "Dear families and community members,\n\n"
            f"{service} had a service disruption {window}. {effect} The provider reports that service has been restored "
            "and has not reported any effect on student or family information.\n\n"
            "If you still have trouble, please contact [school office or help desk contact].\n\n"
            "[Name], [Title]"
        ),
    }


def staff_draft_resolved_outage(service, window):
    return {
        "audience": "Staff",
        "title": f"Staff note: {service} disruption (resolved)",
        "body": (
            f"Subject: {service} disruption (resolved)\n\n"
            "Hello,\n\n"
            f"{service} had a service disruption {window}. The provider reports that service has been restored. "
            "If you still see errors or missing information, please contact [help desk contact] so we can check.\n\n"
            "[Name], [Title]"
        ),
    }


# Where each incident applies, for the board's state filter.
# "state" incidents list the two-letter codes of the states involved; national and
# worldwide incidents show up under every state.
STATE_CODES = {"Indiana": "IN", "Ohio": "OH", "Pennsylvania": "PA", "Tennessee": "TN", "Connecticut": "CT", "New York": "NY"}
NATIONAL_IDS = {"college-board-2026-11-27", "cisa-fbi-ai-attack-frameworks-2026-11-13", "school-threat-hoaxes-2026-12-02"}


def scope_for(rec):
    if rec["region"] in STATE_CODES:
        return "state", [STATE_CODES[rec["region"]]]
    if rec["id"] in NATIONAL_IDS:
        return "national", []
    return "worldwide", []


def record(**kw):
    base = {
        "id": None, "title": None, "status": None, "sector": None, "region": None, "scope": None, "states": [],
        "k12_relevant": False, "severity": None, "severity_why": None,
        "started": None, "date_text": None, "added": None, "last_updated": None, "resolved_on": None,
        "status_note": None, "briefing": None, "facts": [], "stated_cause": NOT_KNOWN,
        "affected": NOT_KNOWN, "reporting": None, "next_steps": [], "draft_comms": [],
        "updates": [], "sources": [],
    }
    base.update(kw)
    base["scope"], base["states"] = scope_for(base)
    dates = sorted(u["date"] for u in base["updates"])
    base["last_updated"] = dates[-1]
    base["added"] = base["added"] or dates[0]
    if base["reporting"] is None:
        base["reporting"] = {"summary": NOT_KNOWN, "items": []}
    return base


I = []

# ================================================================ edtech vendors

I.append(record(
    id="college-board-2026-11-27",
    title="College Board security incident: accounts and CSS Profile",
    status="LIVE", sector="Edtech / testing", region="U.S. and worldwide", k12_relevant=True,
    severity=5,
    severity_why="5 Critical: College Board confirms attackers could view basic account information for some users of a "
                 "testing platform used by nearly every high school, and the CSS Profile financial-aid application remains down.",
    started="2026-11-27", date_text="Disclosed Nov. 27, 2026; ongoing",
    status_note="Partly restored. Account creation is back; CSS Profile and IDOC are still unavailable, with restoration "
                "expected over \"the next several weeks\" (College Board).",
    briefing="On Nov. 27, College Board reported unauthorized activity affecting some user accounts. Attackers reached the "
             "systems used to create accounts and to submit CSS Profile financial-aid applications. Account creation has "
             "been restored, but CSS Profile and IDOC remain down. The Dec. 5 SAT went ahead, and College Board says it has "
             "no evidence that scores or test content were accessed.",
    facts=[
        "Attackers could see basic account information for \"a subset of users\" and in some cases start password resets (College Board).",
        "Student account creation was restored Dec. 11; education-professional account creation on Dec. 10 (College Board).",
        "The one-time sign-in code is optional for students and required for education professionals as of Dec. 10 (College Board).",
        "About 300,000 students took the Dec. 5 SAT; scores are due Dec. 18 (College Board).",
        "The number of affected users, and whether information beyond basic account details was affected, have not been disclosed.",
    ],
    stated_cause="College Board: unauthorized activity. Its preliminary assessment, not yet confirmed, is that sophisticated AI tools were used.",
    affected="Account-creation systems, some user accounts (basic account information), CSS Profile and IDOC.",
    reporting=reporting_vendor("College Board"),
    next_steps=[
        "Ask counseling staff to handle CSS Profile deadline questions and refer families to each college's financial-aid office.",
        "Warn staff and students that password-reset messages linking anywhere other than CollegeBoard.org are phishing.",
        "Remind staff never to collect students' College Board passwords or sign-in codes.",
        "Point families to College Board's official update page rather than social media.",
    ],
    draft_comms=[
        {"audience": "Staff", "title": "Staff reminder: College Board security incident", "body": (
            "Subject: Reminder about the College Board security incident\n\n"
            "Hello,\n\n"
            "College Board has reported unauthorized activity affecting some user accounts. Account creation has been restored, "
            "but the CSS Profile financial-aid application is still unavailable, and College Board expects some functions to "
            "take several weeks to return.\n\n"
            "What we need from you:\n"
            "- Do not ask students for College Board passwords or sign-in codes.\n"
            "- Treat any password-reset message that links anywhere other than CollegeBoard.org as phishing, and report it to [help desk contact].\n"
            "- Refer CSS Profile deadline questions to [counseling office].\n"
            "- Point families to College Board's official update page rather than social media.\n\n"
            "[Name], [Title]")},
        {"audience": "Community", "title": "Community notice: College Board security incident", "body": (
            "Subject: Information about the College Board security incident\n\n"
            "Dear families and community members,\n\n"
            "College Board, which runs the SAT and AP programs, has reported unauthorized activity affecting some user accounts. "
            "New accounts can be created again, but the CSS Profile financial-aid application is still unavailable. Please contact "
            "each college directly about CSS Profile deadlines.\n\n"
            "Safety tips:\n"
            "- Reset passwords only at CollegeBoard.org using \"Forgot Password.\"\n"
            "- College Board says it will never ask for your previous password or Social Security number.\n"
            "- Be cautious of any password-reset message that links somewhere else.\n\n"
            "Official updates: newsroom.collegeboard.org/securityupdate. Questions can go to [counseling office contact].\n\n"
            "[Name], [Title]")},
    ],
    updates=[
        upd("2026-11-27", "College Board discloses unauthorized activity; new accounts and CSS Profile unavailable."),
        upd("2026-12-05", "The Dec. 5 SAT proceeds with about 300,000 test takers; College Board says no evidence scores or test content were accessed."),
        upd("2026-12-10", "Education-professional account creation restored; sign-in code required for professionals, optional for students."),
        upd("2026-12-11", "Student account creation restored on all College Board sites. CSS Profile and IDOC still unavailable."),
        upd("2026-12-15", "No new College Board update since Dec. 11. Remaining professional account functions were targeted for the week of Dec. 14."),
    ],
    sources=[src("College Board security update", "https://newsroom.collegeboard.org/securityupdate"),
             src("Malwarebytes", "https://www.malwarebytes.com/blog/news/2026/11/hackers-trigger-password-resets-in-college-board-breach")],
))

I.append(record(
    id="turnitin-2026-11-23",
    title="Turnitin data breach: Similarity, SimCheck, iThenticate and Feedback Studio",
    status="ADDRESSING", sector="Edtech / academic integrity", region="U.S. and worldwide", k12_relevant=True,
    severity=4,
    severity_why="4 High: likely exposure of names and email addresses at an academic-integrity platform widely used in "
                 "secondary schools; per-institution findings are still arriving.",
    started="2026-11-23", date_text="Access Oct. 1 to Nov. 23, 2026; disclosed Nov. 23, confirmed Nov. 30",
    status_note="Contained. Forensic work continues, and institutions are receiving individual findings from Turnitin's outside firm, Kroll.",
    briefing="Turnitin says attackers exploited software flaws and had access to some customer-facing systems from Oct. 1 to "
             "Nov. 23, 2026. Names and email addresses of a subset of users may have been exposed. Turnitin says it has no "
             "indication that student papers were accessed, and that the service is safe to use. Institution-specific "
             "findings are being sent by Kroll.",
    facts=[
        "Affected products: Turnitin Similarity, SimCheck, iThenticate and Feedback Studio. Turnitin says Gradescope, ExamSoft, LiftUpp and ProctorExam were not affected by this breach.",
        "Turnitin says it does not collect government ID or financial information in these systems.",
        "Kroll began sending institution-specific findings on Dec. 10, from notice@mail.krollnotifications.com (Turnitin).",
        "Institutions have until Jan. 8, 2027 to opt in to having Turnitin notify affected individuals on their behalf (Turnitin).",
        "Separately, Turnitin took its ExamSoft portals offline Dec. 9 after Microsoft disclosed the NemesIIS .NET flaw, and is investigating unauthorized activity there. Turnitin has not linked the two incidents.",
    ],
    stated_cause="Turnitin: attackers exploited software flaws. Turnitin has not named the flaws.",
    affected="Names and email addresses of a subset of users of four Turnitin products. Number affected not disclosed.",
    reporting=reporting_vendor("Turnitin"),
    next_steps=[
        "Check whether your district or individual teachers use Turnitin.",
        "Look for a Kroll notice addressed to your institution in the inbox where vendor notices arrive, and route it to your data privacy officer.",
        "Decide by Jan. 8, 2027 whether to have Turnitin notify affected individuals for you.",
        "Warn staff about phishing that mentions Turnitin or similarity reports.",
    ],
    draft_comms=[
        {"audience": "Staff", "title": "Staff advisory: Turnitin security incident", "body": (
            "Subject: Turnitin security incident: what to know\n\n"
            "Hello,\n\n"
            "Turnitin has reported that attackers had access to some of its systems between Oct. 1 and Nov. 23. Names and email "
            "addresses may have been exposed. Turnitin says it has no indication that student papers were accessed, and the "
            "service is safe to use.\n\n"
            "What to do:\n"
            "- Keep using Turnitin as normal unless we tell you otherwise.\n"
            "- Be wary of messages about Turnitin or \"similarity reports\" that ask you to sign in, click a link or open a file. Sign in only through [LMS name] or turnitin.com.\n"
            "- Forward any message that looks like a breach notice to [technology department contact] rather than acting on it.\n"
            "- Please do not tell students or families their information was exposed. We will share confirmed information when we have it.\n\n"
            "[Name], [Title]")},
        {"audience": "Community", "title": "Community notice: Turnitin security incident (use if families ask)", "body": (
            "Subject: Turnitin security incident\n\n"
            "Dear families and community members,\n\n"
            "Turnitin, a service [some of our teachers / our district] use to review student writing, has reported that attackers "
            "had access to some of its systems between Oct. 1 and Nov. 23. Turnitin says names and email addresses may have "
            "been exposed and that it has no indication student papers were accessed.\n\n"
            "We are reviewing the information Turnitin has provided and will contact you directly if we learn that your "
            "child's information was involved.\n\n"
            "In the meantime, be cautious of emails about Turnitin that ask you or your child to sign in, click a link or "
            "share personal information. Questions can go to [technology department or school office contact].\n\n"
            "[Name], [Title]")},
    ],
    updates=[
        upd("2026-11-23", "Turnitin discloses unauthorized access to customer-facing systems."),
        upd("2026-11-30", "Turnitin CEO letter confirms access from Oct. 1 to Nov. 23 and possible exposure of names and email addresses."),
        upd("2026-12-10", "Turnitin says impacted customers are receiving institution-specific information from Kroll."),
        upd("2026-12-15", "No new Turnitin update since Dec. 10; Turnitin's Dec. 14 target for institution findings has passed."),
    ],
    sources=[src("Turnitin: Letter to customers", "https://helpcenter.turnitin.com/hc/en-us/articles/50603173309197-Letter-from-Turnitin-CEO-Chris-Caren-to-customers-on-30-November-2026"),
             src("SecurityWeek", "https://www.securityweek.com/plagiarism-checker-turnitin-investigating-cyberattack/"),
             src("eSecurity Planet", "https://www.esecurityplanet.com/threats/news-turnitin-breach-user-names-email-addresses/")],
))

# ================================================================ vulnerabilities and advisories

I.append(record(
    id="microsoft-nemesiis-2026-12-09",
    title="NemesIIS: critical ASP.NET and IIS flaw (CVE-2026-142748) under active attack",
    status="LIVE", sector="Critical vulnerability", region="Worldwide", k12_relevant=True,
    severity=5,
    severity_why="5 Critical: an actively exploited flaw in IIS, Exchange and SharePoint servers, which many districts run, "
                 "that is being used to deploy ransomware. It needs patching within 48 hours.",
    started="2026-12-09", date_text="Disclosed Dec. 8, 2026; exploited from Dec. 9; ongoing",
    status_note="Patch available since Dec. 8. Exploitation and ransomware deployment continue. Windows Server 2012 R2 receives no fix.",
    briefing="A critical flaw in ASP.NET on the .NET Framework, nicknamed NemesIIS, lets attackers take over web servers running "
             "IIS, including Exchange and SharePoint servers. Attackers began exploiting it within hours of Microsoft's Dec. 8 "
             "fix, and security firms have since seen it used to install ransomware. CISA has urged immediate patching. Any "
             "district running these servers on the internet, directly or through a hosted vendor, should patch, reboot and "
             "check for signs of compromise.",
    facts=[
        "CVE-2026-142748 (CVSS 9.8) affects ASP.NET on .NET Framework 3.5 and 4.x, including default IIS, Exchange and SharePoint. ASP.NET Core and .NET 5+ are not affected (Microsoft).",
        "CISA issued an alert on Dec. 10 urging immediate patching.",
        "Microsoft says it directly observed the ARTEX AI attack framework in many exploitation attempts. The pattern is scan, exploit, reconnaissance, then web shells or theft of machine keys.",
        "A full reboot is required after patching, and machine keys should be replaced if a server was compromised (Microsoft).",
        "Sophos reports two ransomware strains (Weaxor and .sorry) deployed through the flaw, in one case about 22 hours from exploit to encryption.",
        "Huntress counts at least 3,395 affected servers at about 3,066 organizations as of Dec. 12.",
        "Windows Server 2012 R2 receives no fix (Sophos).",
        "No education-sector victims have been publicly named.",
    ],
    stated_cause="Microsoft: a vulnerability in ASP.NET on the .NET Framework, fixed in the Dec. 8 update. Reported to Microsoft by Searchlight Cyber and OpenAI.",
    affected="Internet-facing servers running ASP.NET on .NET Framework 3.5/4.x, including IIS, Exchange Server and SharePoint Server.",
    reporting=reporting_vulnerability(),
    next_steps=[
        "Apply Microsoft's Dec. 8 .NET Framework update to every internet-facing IIS, Exchange and SharePoint server, then fully reboot.",
        "Check those servers for web shells and unexpected administrator accounts, using Microsoft's published guidance.",
        "Replace ASP.NET machine keys on any server that may have been compromised.",
        "Isolate or retire any Windows Server 2012 R2 system running IIS, since it receives no fix.",
        "Ask vendors that host district-facing web applications to confirm in writing that they have patched.",
    ],
    draft_comms=[
        {"audience": "Board", "title": "Superintendent and board brief: NemesIIS vulnerability", "body": (
            "Subject: Brief: critical Microsoft server vulnerability\n\n"
            "A critical flaw in Microsoft web-server software (nicknamed NemesIIS) is being actively exploited worldwide, "
            "including to install ransomware. Microsoft released a fix on Dec. 8, and CISA has urged immediate patching.\n\n"
            "Our status:\n"
            "- Affected servers identified: [number / none]\n"
            "- Patched and rebooted: [date]\n"
            "- Signs of compromise found: [none / under review]\n"
            "- Hosted vendors confirmed patched: [list or pending]\n\n"
            "Next update: [date].\n\n"
            "[Name], [Title]")},
        {"audience": "Staff", "title": "Staff note: possible brief service interruptions for security updates", "body": (
            "Subject: Security updates to district servers\n\n"
            "Hello,\n\n"
            "We are applying urgent security updates to some district servers in response to a widespread Microsoft "
            "vulnerability. You may notice brief interruptions to [affected services] on [date/time]. No action is needed "
            "from you. Please report anything unusual to [help desk contact].\n\n"
            "[Name], [Title]")},
        {"audience": "Community", "title": "Community notice: scheduled security maintenance (use if public services will be interrupted)", "body": (
            "Subject: Brief interruptions to [affected services] for security updates\n\n"
            "Dear families and community members,\n\n"
            "We are applying urgent security updates to some district systems in response to a widespread Microsoft "
            "vulnerability affecting organizations worldwide. You may notice brief interruptions to [affected services, such as "
            "the district website or parent portal] on [date/time]. [We have found no sign that district systems were "
            "compromised. / We are reviewing our systems and will share any confirmed information.]\n\n"
            "No action is needed from you. Questions can go to [school office or help desk contact].\n\n"
            "[Name], [Title]")},
    ],
    updates=[
        upd("2026-12-09", "Exploitation reported within hours of Microsoft's Dec. 8 disclosure (WatchTowr, GreyNoise via SecurityWeek)."),
        upd("2026-12-10", "CISA alert urges immediate patching."),
        upd("2026-12-11", "Microsoft publishes detection and mitigation guidance; says ARTEX was observed in many attacks."),
        upd("2026-12-13", "Palo Alto Unit 42 reports \"Sorry\" ransomware deployed through the flaw on Exchange servers."),
        upd("2026-12-14", "Sophos reports Weaxor and .sorry ransomware; Huntress counts at least 3,395 affected servers."),
    ],
    sources=[src("Microsoft Security Blog", "https://www.microsoft.com/en-us/security/blog/2026/12/11/critical-asp-net-iis-vulnerabilities-exploitation-mitigation-microsoft-defender-guidance/"),
             src("CISA alert", "https://www.cisa.gov/news-events/alerts/2026/12/10/critical-vulnerabilities-impacting-aspnet-and-net-framework-require-immediate-patching"),
             src("Sophos", "https://www.sophos.com/en-us/blog/nemesiis-leads-to-multiple-strains-of-ransomware"),
             src("Palo Alto Networks Unit 42", "https://unit42.paloaltonetworks.com/nemesiis-cve-2026-142748/"),
             src("SecurityWeek", "https://www.securityweek.com/microsoft-nemesiis-vulnerability-exploited-within-hours-of-disclosure/")],
))

I.append(record(
    id="cisa-fbi-ai-attack-frameworks-2026-11-13",
    title="FBI and CISA warnings: AI tools used to automate cyberattacks",
    status="ADDRESSING", sector="Government advisory", region="U.S.", k12_relevant=False,
    severity=2,
    severity_why="2 Low: federal guidance with an indirect effect on schools. The named targets are government and critical "
                 "infrastructure, not education, but the same tools were used against the NemesIIS flaw.",
    started="2026-11-13", date_text="Advisories from Nov. 13 to Dec. 5, 2026",
    status_note="Guidance published. Agencies continue to report attacks using these tools.",
    briefing="Since mid-November, the FBI and CISA have warned that attackers are using AI-driven attack frameworks, such as "
             "ARTEX, to scan for and exploit systems at machine speed. The agencies recommend reducing internet-facing "
             "systems, limiting privileges, and being able to cut off compromised accounts quickly. Microsoft has since "
             "seen ARTEX used against the NemesIIS server flaw.",
    facts=[
        "Nov. 13: FBI FLASH alert on ARTEX, an open-source AI penetration-testing tool released in July and abused within weeks; GitHub removed it Oct. 8, but copies spread (FBI).",
        "Nov. 30: CISA alert names ARTEX, Cairn, PentAGI, HexStrike and Cyber Strike AI, and reports incidents at state, local, tribal and territorial governments and critical infrastructure.",
        "Dec. 2: FBI \"Countershift\" guidance lists six shifts defenders face, such as deciding in advance who can act in an emergency and cutting off compromised accounts quickly.",
        "Dec. 5: FBI public service announcement says these campaigns have targeted government, law enforcement and critical infrastructure since at least October.",
        "No education-sector targeting has been named.",
    ],
    stated_cause="FBI and CISA: criminal and state-aligned actors adopting AI attack frameworks.",
    affected="Internet-facing systems generally. Named targets are government and critical infrastructure.",
    reporting={"summary": "This is guidance, not an incident. If a district is attacked, report as described in the related incident entries.",
               "items": [CISA_REPORT]},
    next_steps=[
        "Review the FBI Countershift guidance with your team.",
        "Reduce internet-facing systems and confirm multi-factor authentication on all remote access.",
        "Decide in advance who may disable accounts or disconnect systems during an incident.",
        "Require human approval before AI tools that read untrusted content can take actions in district systems.",
    ],
    updates=[
        upd("2026-11-13", "FBI FLASH alert on the ARTEX AI tool."),
        upd("2026-11-30", "CISA alert on agentic offensive frameworks."),
        upd("2026-12-02", "FBI publishes Countershift guidance."),
        upd("2026-12-05", "FBI public service announcement on autonomous AI attack frameworks."),
        upd("2026-12-11", "Microsoft reports ARTEX used in NemesIIS exploitation."),
    ],
    sources=[src("CISA alert (Nov. 30)", "https://www.cisa.gov/news-events/alerts/2026/11/30/defending-against-malicious-use-agentic-offensive-frameworks"),
             src("FBI IC3 PSA (Dec. 5)", "https://www.ic3.gov/PSA/2026/PSA261205"),
             src("FBI Countershift", "https://www.fbi.gov/investigate/cyber/countershift"),
             src("FBI FLASH alert (PDF)", "https://www.ic3.gov/CSA/2026/261113.pdf")],
))

I.append(record(
    id="school-threat-hoaxes-2026-12-02",
    title="Wave of bomb-threat and swatting hoaxes against schools",
    status="LIVE", sector="School threats", region="U.S. (several states)", k12_relevant=True,
    severity=3,
    severity_why="3 Moderate: an ongoing campaign aimed at schools in several states. Every threat so far has been a hoax, "
                 "but each forced evacuations or closures.",
    started="2026-12-02", date_text="Dec. 2 to Dec. 14, 2026; ongoing",
    status_note="Continuing. On Dec. 14, Louisiana officials said numerous school systems statewide received the same or similar call.",
    briefing="Since early December, schools in several states have received emailed or phoned bomb threats and \"swatting\" "
             "calls. Police have found no explosives in any case, but schools have evacuated or closed. Threats have "
             "included emailed messages to Islamic schools and mosques and phoned threats to public schools. Districts "
             "should be ready to assess and respond to a threat with law enforcement.",
    facts=[
        "Dec. 2–3: emailed threats against North Carolina mosques closed two Islamic schools. Police called them not credible. FBI Charlotte reported an increase in swatting.",
        "Dec. 4: five Passaic County, N.J., schools received hoax bomb threats. The sheriff's office rated all five low risk.",
        "Dec. 9–10: emailed bomb threats reached 54 mosques and Islamic schools in several states. Philadelphia police found no credible threat.",
        "Dec. 14: phoned threats evacuated schools in Dixon, Ill. (police called it swatting) and Cameron Parish, La. The Louisiana sheriff's office said numerous school systems statewide received the same or similar call.",
        "Senders have claimed affiliation with groups. These claims are unverified.",
    ],
    stated_cause="Police in each case: hoax threats. Senders and callers have not been identified.",
    affected="School operations: evacuations, closures and police response. No injuries or devices reported.",
    reporting={"summary": "Threats against schools are reported to local law enforcement. State rules on reporting school "
                          "safety incidents vary; follow your district's emergency plan.",
               "items": [IC3_REPORT, r_item("State", "School-safety incident reporting rules vary by state. Check your state education agency's requirements.")]},
    next_steps=[
        "Review your threat-assessment and evacuation procedures with building leaders and local police.",
        "Make sure front-office staff know how to handle a phoned threat and what to record.",
        "Preserve threatening emails with full message headers for law enforcement.",
        "Prepare family messages in advance so you can send them quickly.",
    ],
    draft_comms=[
        {"audience": "Community", "title": "Community notice: threat received (template)", "body": (
            "Subject: Update on today's [school name] threat\n\n"
            "Dear families and community members,\n\n"
            "This morning, [school name] received a [phoned / emailed] threat. We followed our safety procedures and "
            "[evacuated / held students in place] while [police department] searched the building. Police found nothing "
            "dangerous and have determined the threat was a hoax. [Classes resumed at time / Students were dismissed at time.]\n\n"
            "Similar hoax threats have been made against schools in several states. We take every threat seriously and will "
            "keep working closely with law enforcement.\n\n"
            "[Name], [Title]")},
        {"audience": "Staff", "title": "Staff reminder: handling a phoned or emailed threat", "body": (
            "Subject: Reminder: what to do if you receive a threat\n\n"
            "Hello,\n\n"
            "Schools in several states have recently received hoax bomb threats and swatting calls. If you receive a threat:\n"
            "- By phone: stay calm, keep the caller talking, and note the exact words, time, caller's voice and background sounds. Call [emergency contact] immediately after.\n"
            "- By email: do not reply or delete it. Forward it to [contact] and notify [building administrator].\n"
            "- Follow [emergency plan reference] and the directions of administrators and police.\n\n"
            "[Name], [Title]")},
    ],
    updates=[
        upd("2026-12-02", "Emailed threats against North Carolina mosques; two Islamic schools close Dec. 3."),
        upd("2026-12-04", "Hoax threats at five Passaic County, N.J., schools."),
        upd("2026-12-09", "Emailed bomb threats reach 54 mosques and Islamic schools in several states."),
        upd("2026-12-14", "Phoned threats evacuate schools in Dixon, Ill., and Cameron Parish, La.; similar calls reported across Louisiana."),
    ],
    sources=[src("Shaw Local (Dixon, Ill.)", "https://www.shawlocal.com/sauk-valley/2026/12/15/no-bombs-found-at-dixon-high-school-police-working-to-trace-anonymous-caller-who-made-threat/"),
             src("American Press (Cameron Parish, La.)", "https://americanpress.com/2026/12/14/grand-lake-schools-evacuate-after-threats/"),
             src("Miami Herald via Yahoo (North Carolina)", "https://www.yahoo.com/news/us/articles/very-scary-unsettling-emailed-bomb-220216522.html"),
             src("NorthJersey via Yahoo (Passaic County)", "https://www.yahoo.com/news/articles/officials-investigate-clear-bomb-threats-210817062.html")],
))

# ================================================================ school districts
# Each district below has publicly confirmed its incident or been reported by established local news.

NEARBY_STAFF = staff_draft_nearby_attack(
    "Several school districts have recently had their networks disrupted by cyberattacks, in some cases closing schools for days.")
NEARBY_COMMUNITY = community_draft_nearby_attack()


def district(id, title, status, region, started, date_text, status_note, briefing, facts, cause, affected, updates, sources, extra_steps=()):
    return record(
        id=id, title=title, status=status, sector="K-12 district", region=region, k12_relevant=True,
        severity=3,
        severity_why="3 Moderate: one district's systems disrupted; other districts are not directly affected, but it shows "
                     "attackers are actively targeting schools.",
        started=started, date_text=date_text, status_note=status_note, briefing=briefing, facts=facts,
        stated_cause=cause, affected=affected, reporting=reporting_district_attack(),
        next_steps=[
            "Confirm you have offline copies of emergency contacts, bell schedules and dismissal plans.",
            "Test restoring from backups that attackers can't reach or change.",
            "Review your incident-response plan, including who contacts your cyber insurer and law enforcement.",
            *extra_steps,
        ],
        draft_comms=[NEARBY_STAFF, NEARBY_COMMUNITY], updates=updates, sources=sources,
    )


I.append(district(
    "silver-creek-school-corporation-2026-12-14", "Silver Creek School Corporation (Ind.): cyber incident moves classes to e-learning",
    "LIVE", "Indiana", "2026-12-14", "From about Dec. 14, 2026; ongoing",
    "Students on e-learning days; recovery \"making headway,\" with no return date stated (district, via WLKY).",
    "Silver Creek School Corporation in Sellersburg, Ind., moved students to e-learning after what it called a "
    "\"cybersecurity incident.\" The district's technology director said Windows devices on the network could be affected, "
    "while Chromebooks, its cloud student information system, Google tools and phones were not.",
    ["Students were on e-learning for a second day on Dec. 15 (WLKY).",
     "The district said Chromebooks were safe to use at home, and that it does not store Social Security numbers (WLKY)."],
    "The district said: \"a cybersecurity incident.\" Cause not stated.",
    "District network and Windows devices. Chromebooks, cloud student information system, Google tools and phones unaffected.",
    [upd("2026-12-14", "District moves to e-learning after a cybersecurity incident."),
     upd("2026-12-15", "Second e-learning day; district says recovery is making headway.")],
    [src("WLKY", "https://www.wlky.com/article/silver-creek-schools-second-e-learning-day-cybersecurity-incident/74703107")],
    ["Note which services kept running here (cloud SIS, Chromebooks, Google tools) and consider which of yours would keep running if your network went down."],
))

I.append(district(
    "worthington-city-schools-2026-12-10", "Worthington City Schools (Ohio): network disruption after suspicious activity",
    "LIVE", "Ohio", "2026-12-10", "From Dec. 10, 2026; ongoing as of last report",
    "As of Dec. 12, internet was down and staff email limited; the district said school would resume as scheduled (district, via Yahoo News).",
    "Worthington City Schools in Ohio detected \"suspicious activity\" on Dec. 10 and is investigating with an outside firm. "
    "Internet access was down, staff email was limited, and family portals may have been unavailable. The district has not said whether it was a cyberattack.",
    ["The district is working with a third-party firm (Yahoo News)."],
    "The district said: \"suspicious activity\" detected. Has not said whether it is a cyberattack.",
    "Internet access, staff email and possibly family portals.",
    [upd("2026-12-10", "District detects suspicious activity."),
     upd("2026-12-12", "District reports internet down and limited staff email; investigation with a third party continues.")],
    [src("Yahoo News", "https://www.yahoo.com/news/us/articles/worthington-latest-school-district-facing-202617010.html")],
))

I.append(district(
    "upper-arlington-schools-2026-12-08", "Upper Arlington Schools (Ohio): cyber incident cuts phones and internet",
    "LIVE", "Ohio", "2026-12-08", "From about Dec. 8, 2026; ongoing",
    "\"Slow but steady progress,\" with no restoration date (district, via WOSU).",
    "Upper Arlington Schools in Ohio lost district phones and many online services in what its superintendent called a cyber "
    "incident that may be related to a cyberattack. Classes continued with adjustments, and fire alarms and door security kept working.",
    ["Each building received a temporary cell phone number from Dec. 10 (WOSU).",
     "The city added police at schools on Dec. 9 at the district's request (DysruptionHub, citing the district).",
     "The district says it will tell families if student or staff data was affected."],
    "Superintendent: a cyber incident that may be related to a cyberattack. How it started was not stated.",
    "District phones and many online services. Fire alarms and door security unaffected.",
    [upd("2026-12-08", "Phones and online services go down."),
     upd("2026-12-10", "Temporary cell numbers set up for each building; district reports slow but steady progress.")],
    [src("WOSU", "https://www.wosu.org/higher-education-and-k-12-education/2026-12-10/ongoing-network-disruption-affects-phones-online-services-at-upper-arlington-schools")],
    ["Check that you have a backup way to reach each building if district phones go down."],
))

I.append(district(
    "jennings-county-school-corporation-2026-12-06", "Jennings County School Corporation (Ind.): cyberattack closes schools",
    "ADDRESSING", "Indiana", "2026-12-06", "Dec. 6, 2026 (night); recovering",
    "Heat, lights and classroom internet restored by Dec. 10; some systems still being restored with no date given.",
    "A cyberattack on Jennings County School Corporation in Indiana knocked out heating and lighting controls, phones, staff "
    "email, student accounts and classroom internet, closing schools Dec. 7–8. The superintendent said hackers caused the "
    "disruption and that no loss of critical information had been found.",
    ["Schools closed Dec. 7 and 8 (Seymour Tribune).",
     "Some staff and student passwords were changed (Tom's Hardware).",
     "Heat, lights and classroom internet were restored by Dec. 10; some classes were still working on paper (Seymour Tribune).",
     "No ransomware group has claimed the attack."],
    "Superintendent: hackers caused the disruption. How the attack began was not stated.",
    "Building heating and lighting controls, phones, staff email, student accounts and classroom internet.",
    [upd("2026-12-06", "Attack disrupts district systems overnight."),
     upd("2026-12-07", "Schools closed Dec. 7–8."),
     upd("2026-12-10", "Heat, lights and classroom internet restored."),
     upd("2026-12-12", "Superintendent says hackers caused the disruption; no loss of critical information found.")],
    [src("Seymour Tribune", "https://tribtown.com/2026/12/12/hack-triggered-jennings-county-school-closure-superintendent-says/"),
     src("Tom's Hardware", "https://www.tomshardware.com/tech-industry/cyber-security/indiana-school-district-closes-for-two-days-after-cyberattack-knocks-out-heating-and-wi-fi-and-another-school-followed-shortly-after")],
    ["Check whether building controls (heating, lighting, door access) share a network with staff and student devices."],
))

I.append(district(
    "highlands-school-district-2026-12-04", "Highlands School District (Pa.): computers encrypted, remote instruction",
    "LIVE", "Pennsylvania", "2026-12-04", "From about Dec. 4, 2026; ongoing",
    "Remote instruction for nearly a week; in-person classes targeted to resume Dec. 16 (district, via WPXI).",
    "Highlands School District in Natrona Heights, Pa., closed schools and then moved to remote instruction after malicious "
    "software encrypted several district computers. The district is investigating with outside consultants and has not yet "
    "said whether data was stolen.",
    ["The district first described a \"complex technology issue\" (WPXI).",
     "After-school activities were canceled during the disruption (WPXI).",
     "The district says families will be notified if personal information was accessed.",
     "No ransomware group has claimed the attack."],
    "The district said malicious software encrypted several district computers.",
    "District network, computers and software; internet access.",
    [upd("2026-12-04", "District reports a technology issue; schools close."),
     upd("2026-12-10", "Remote learning extended through the end of the week."),
     upd("2026-12-14", "District targets a return to in-person classes on Dec. 16.")],
    [src("WPXI (Dec. 14)", "https://www.wpxi.com/news/local/highland-school-district-hopes-resume-in-person-classes-wednesday-after-cyberattack/PHTC7DLUFNFSNEA76BVMYBNLW4/"),
     src("WPXI (Dec. 10)", "https://www.wpxi.com/news/local/highlands-school-district-extends-remote-learning-through-end-week-amid-ongoing-technology-issue/ESSQPNRQ7FDTVORJZ5ZQRNEC3Y/")],
))

I.append(district(
    "jackson-madison-county-schools-2026-11-30", "Jackson-Madison County Schools (Tenn.): ransomware attack",
    "ADDRESSING", "Tennessee", "2026-11-30", "From about Nov. 30, 2026; investigation ongoing",
    "Investigation ongoing; the school board declined further comment on Dec. 11 until it is complete.",
    "Jackson-Madison County Schools in Tennessee had its technology disrupted for several days in what the school board chair "
    "called a ransom attack. Servers were unplugged, and state investigators and the district's insurer were contacted. A "
    "ransomware group has claimed it stole data; the district has not confirmed that claim.",
    ["The district says about 13,000 students plus staff were affected by the disruption (WBBJ).",
     "The Tennessee Bureau of Investigation and the district's insurer were contacted (WBBJ).",
     "The Interlock ransomware group claimed on Dec. 4 that it stole personal data. This claim is unverified, and the district has not confirmed or denied it.",
     "On Dec. 11, the school board declined further comment until the investigation is complete (WBBJ)."],
    "School board chair: a ransom attack.",
    "District technology systems. Whether data was stolen is not confirmed.",
    [upd("2026-11-30", "District technology disrupted."),
     upd("2026-12-04", "Board chair calls it a ransom attack; Interlock group claims data theft (unverified)."),
     upd("2026-12-11", "Board declines further comment until the investigation is complete.")],
    [src("WBBJ (Dec. 11)", "https://www.wbbjtv.com/2026/12/11/jackson-madison-co-school-board-meets-asked-update-recent-cyber-security-incident/"),
     src("WBBJ (Dec. 5)", "https://www.wbbjtv.com/2026/12/05/jmcss-cybersecurity-incident-enters-day-4-referred-ransom/")],
))

I.append(district(
    "waterbury-public-schools-2026-11-25", "Waterbury Public Schools (Conn.): attempted ransomware attack",
    "ADDRESSING", "Connecticut", "2026-11-25", "From Nov. 25, 2026; forensics ongoing",
    "Recovering. City officials said forensic work could take about a month.",
    "Waterbury Public Schools in Connecticut shut down systems after an attempted ransomware attack. City officials said about "
    "1,500 accounts, roughly 42% of the total, were accessed, and emails in them may have been viewed. School-day impact was limited.",
    ["About 1,500 accounts (about 42%) were accessed (city officials, via WFSB).",
     "The entry point is unknown (city officials).",
     "Forensics may take about a month (city officials)."],
    "City officials: attempted ransomware. Entry point unknown.",
    "District systems and about 1,500 accounts; emails in those accounts may have been viewed.",
    [upd("2026-11-25", "Systems shut down after attempted ransomware."),
     upd("2026-12-01", "City officials release details: about 1,500 accounts accessed; forensics could take about a month.")],
    [src("WFSB", "https://www.wfsb.com/2026/12/01/waterbury-leaders-release-more-details-school-district-cybersecurity-incident/")],
))

# ================================================================ cloud and AI platform outages

I.append(record(
    id="microsoft-azure-2026-12-13",
    title="Microsoft Azure storage outage disrupts dependent services, including PowerSchool",
    status="ADDRESSING", sector="Cloud", region="Many regions worldwide", k12_relevant=True,
    severity=3,
    severity_why="3 Moderate: an outage at a major cloud provider made a widely used student information system intermittently "
                 "unavailable, but over a weekend.",
    started="2026-12-13", date_text="Dec. 13, 2026, 17:20 UTC (12:20 p.m. ET) to Dec. 14, 04:30 UTC (11:30 p.m. ET Dec. 13)",
    status_note="Mitigated. Microsoft's preliminary post-incident review is expected about Dec. 17.",
    briefing="A Microsoft Azure storage failure caused about 11 hours of errors and slowdowns across Azure services in many regions "
             "on Dec. 13. Services built on Azure were affected, including intermittent availability of the PowerSchool student "
             "information system. Microsoft says there is no evidence of a cyberattack.",
    facts=[
        "Affected Azure services included Virtual Machines, SQL Database, Cosmos DB, Key Vault, Service Bus, Backup and Web Apps (Azure status, tracking ID YG6T-SK8).",
        "PowerSchool reported intermittent availability of its student information system during the outage (PowerSchool status).",
        "Microsoft halted deployments and is investigating a suspected recent software or configuration change (Azure status).",
    ],
    stated_cause="Microsoft: failures in a host agent with signs of memory corruption; \"no evidence that this incident was caused by a cybersecurity event.\"",
    affected="Azure Storage and a dozen dependent Azure services; downstream vendor platforms, including PowerSchool SIS.",
    reporting=reporting_outage(),
    next_steps=[
        "If staff reported student information system problems on Dec. 13, note them in your incident log.",
        "Bookmark your key vendors' status pages so you can check them before opening support tickets.",
        "Read Microsoft's post-incident review when it is published.",
    ],
    draft_comms=[staff_draft_resolved_outage("Our student information system", "on Saturday, Dec. 13, caused by a Microsoft Azure cloud outage"),
                 community_draft_resolved_outage("Our student information system", "on Saturday, Dec. 13, caused by a Microsoft Azure cloud outage",
                                                 "The parent portal and mobile app may have been slow or unavailable during that time.")],
    updates=[
        upd("2026-12-13", "Azure storage failures begin at 17:20 UTC; PowerSchool reports intermittent availability."),
        upd("2026-12-14", "Microsoft reports mitigation at 04:30 UTC; preliminary review due within 72 hours."),
        upd("2026-12-15", "Preliminary post-incident review not yet published."),
    ],
    sources=[src("Azure status history", "https://azure.status.microsoft/status/history/"),
             src("PowerSchool status", "https://status.powerschool.com/")],
))

I.append(record(
    id="microsoft-365-2026-12-14",
    title="Microsoft 365 outage in West Europe: Teams, SharePoint and OneDrive",
    status="RESOLVED", sector="Cloud / SaaS", region="West Europe (U.S. impact not confirmed)", k12_relevant=False,
    severity=1,
    severity_why="1 FYI: a Sunday outage concentrated in Europe, with no confirmed U.S. impact.",
    started="2026-12-14", resolved_on="2026-12-14",
    date_text="Dec. 14, 2026, 11:05–16:00 UTC (6:05–11:00 a.m. ET); resolved 17:34 UTC",
    status_note="Resolved. Microsoft's post-incident review is pending (incident MO1591835).",
    briefing="Teams, SharePoint Online, OneDrive for Business, Office for the web, the Microsoft 365 admin center and Microsoft "
             "Graph failed for requests routed through West Europe. Microsoft rerouted traffic to fix it. Outlook and Exchange "
             "Online were not listed as affected.",
    facts=["Defender for Office 365 data was delayed more than two hours (Microsoft).",
           "Microsoft did not link this outage to the Dec. 13 Azure storage outage."],
    stated_cause="Microsoft: first an Azure Front Door routing issue, then \"an Azure DNS network level issue in West Europe.\"",
    affected="Teams, SharePoint Online, OneDrive for Business, Office for the web, Microsoft 365 admin center and Microsoft Graph.",
    reporting=reporting_outage(),
    next_steps=["No action expected for U.S. districts. Check Service Health in your Microsoft 365 admin center if users reported problems."],
    updates=[upd("2026-12-14", "Outage begins 11:05 UTC; resolved 17:34 UTC after rerouting.")],
    sources=[src("TechCrunch", "https://techcrunch.com/2026/12/14/microsoft-is-investigating-a-new-outage-affecting-microsoft-365-services-including-teams/")],
))

I.append(record(
    id="meta-2026-12-13",
    title="Meta outage: Instagram, Facebook and WhatsApp",
    status="RESOLVED", sector="Communication platforms", region="Worldwide", k12_relevant=False,
    severity=1, severity_why="1 FYI: a short consumer social-media outage on a weekend evening, with no expected school impact.",
    started="2026-12-13", resolved_on="2026-12-14", date_text="Dec. 13, 2026 (evening ET)",
    status_note="Resolved.",
    briefing="Instagram, Facebook and WhatsApp were unavailable or degraded for tens of thousands of users on the evening of Dec. 13. "
             "Meta said an internal technical issue caused it and that it was not a cyberattack.",
    facts=["WhatsApp Business Platform was also disrupted late Dec. 13 (Reuters)."],
    stated_cause="Meta spokesperson: \"a technical issue in an internal system disrupted some of our services. This was not a cyber attack.\"",
    affected="Instagram, Facebook, WhatsApp and the WhatsApp Business Platform.",
    reporting=reporting_outage(),
    next_steps=["No action expected. If your district posts emergency updates on social media, keep a second channel ready."],
    updates=[upd("2026-12-13", "Services degraded worldwide in the evening."),
             upd("2026-12-14", "Meta says services recovered and the outage was not a cyberattack.")],
    sources=[src("Reuters via Yahoo", "https://www.yahoo.com/news/us/articles/metas-instagram-facebook-whatsapp-down-045937046.html")],
))

I.append(record(
    id="openai-2026-12-10",
    title="OpenAI outage: ChatGPT and Codex web",
    status="RESOLVED", sector="AI platforms", region="Worldwide", k12_relevant=False,
    severity=1, severity_why="1 FYI: a one-hour outage before the school day.",
    started="2026-12-10", resolved_on="2026-12-10", date_text="Dec. 10, 2026, 4:32–5:40 a.m. ET",
    status_note="Resolved.",
    briefing="ChatGPT conversations failed to load on the web for about an hour early on Dec. 10. OpenAI did not state a cause.",
    stated_cause="Not stated by OpenAI.",
    affected="ChatGPT web and Codex web.",
    reporting=reporting_outage(),
    next_steps=["No action expected."],
    updates=[upd("2026-12-10", "Outage from 4:32 to 5:40 a.m. ET; resolved.")],
    sources=[src("OpenAI status", "https://status.openai.com/")],
))

I.append(record(
    id="anthropic-2026-12-07",
    title="Anthropic outage: Claude apps and API",
    status="RESOLVED", sector="AI platforms", region="Worldwide", k12_relevant=False,
    severity=1, severity_why="1 FYI: a 53-minute overnight outage on a weekend.",
    started="2026-12-07", resolved_on="2026-12-07", date_text="Dec. 7, 2026, 2:16–3:09 a.m. ET",
    status_note="Resolved.",
    briefing="Claude returned errors across several models for 53 minutes overnight on Dec. 7. Anthropic said it identified the cause but did not describe it publicly.",
    stated_cause="Anthropic: cause identified, not described publicly.",
    affected="claude.ai, the Claude API and Claude Code.",
    reporting=reporting_outage(),
    next_steps=["No action expected."],
    updates=[upd("2026-12-07", "Errors from 2:16 to 3:09 a.m. ET; resolved.")],
    sources=[src("Anthropic status", "https://status.anthropic.com/")],
))

I.append(record(
    id="openai-2026-12-06",
    title="OpenAI outage: ChatGPT conversations and sign-in",
    status="RESOLVED", sector="AI platforms", region="Worldwide", k12_relevant=False,
    severity=1, severity_why="1 FYI: a Saturday-evening outage, with no expected school impact.",
    started="2026-12-06", resolved_on="2026-12-07",
    date_text="Dec. 6, 2026, 5:08 p.m. to 9:58 p.m. ET (22:08–02:58 UTC)",
    status_note="Resolved.",
    briefing="Some ChatGPT conversations failed, and sign-in was delayed because multi-factor push notifications were late or "
             "failed. Service was degraded for about five hours in total. OpenAI did not state a root cause.",
    stated_cause="Not stated by OpenAI.",
    affected="ChatGPT conversations and sign-in (multi-factor push notifications).",
    reporting=reporting_outage(),
    next_steps=["No action expected."],
    updates=[upd("2026-12-06", "Elevated errors, then delayed sign-in, from 5:08 p.m. ET."),
             upd("2026-12-07", "Resolved by 02:58 UTC (9:58 p.m. ET Dec. 6).")],
    sources=[src("OpenAI status", "https://status.openai.com/")],
))

I.append(record(
    id="apple-2026-11-17",
    title="Apple outage: iCloud sign-in, Apple Pay and App Store",
    status="RESOLVED", sector="Cloud / identity", region="Worldwide", k12_relevant=True,
    severity=2, severity_why="2 Low: indirect effect on schools. Managed iPads and app installs may have failed during a same-day outage.",
    started="2026-11-17", resolved_on="2026-11-17", date_text="Nov. 17, 2026; restored the same day",
    status_note="Resolved.",
    briefing="Several Apple services, including iCloud sign-in, Apple Pay and the App Store, were disrupted on Nov. 17. Apple "
             "said an internal software update caused it and ruled out a cyberattack.",
    stated_cause="Apple: an internal software update. Cyberattack ruled out.",
    affected="iCloud sign-in, Apple Pay and the App Store.",
    reporting=reporting_outage(),
    next_steps=["No action needed now. If app deployments to managed iPads failed on Nov. 17, retry them."],
    draft_comms=[staff_draft_resolved_outage("Apple iCloud and the App Store", "on Nov. 17"),
                 community_draft_resolved_outage("Apple iCloud and the App Store", "on Nov. 17",
                                                 "Some school-managed iPads may have been unable to download or update apps during that time.")],
    updates=[upd("2026-11-17", "Services disrupted and restored the same day; Apple cites an internal software update.")],
    sources=[src("Fortune", "https://fortune.com/2026/12/01/us-system-outages-microsoft-faa-chase-nsa-ai-patching/")],
))

I.append(record(
    id="microsoft-365-2026-11-12",
    title="Microsoft 365 outage: Outlook, Exchange Online, Teams and Copilot",
    status="RESOLVED", sector="Cloud / SaaS", region="Worldwide", k12_relevant=True,
    severity=4, severity_why="4 High: core school email and collaboration tools were down for hours during school hours.",
    started="2026-11-12", resolved_on="2026-11-14", date_text="Nov. 12 to Nov. 14, 2026",
    status_note="Resolved. Microsoft's final post-incident report was released Nov. 20.",
    briefing="Outlook, Exchange Online, Teams and Copilot had widespread outages starting Nov. 12. Customer impact ended Nov. 13, "
             "and the incident was resolved Nov. 14 once the mail backlog cleared. Microsoft's final report traced it to a "
             "defect in a July server update, and said it was not related to a cyberattack.",
    facts=["Microsoft's final report (Nov. 20): a latent defect from a July gateway-server update was triggered by Teams failover traffic, about 14% of capacity in maintenance, and peak load.",
           "Microsoft said the outage was \"not related to cyber or AI / agents.\""],
    stated_cause="Microsoft: a latent connection-processing defect from a July gateway-server update.",
    affected="Outlook, Exchange Online, Teams and Copilot.",
    reporting=reporting_outage(),
    next_steps=["Review the post-incident report (incidents MO1550821 and EX1550543) in your Microsoft 365 admin center under Service health > History.",
                "Confirm staff know your backup communication channel when email and Teams are down."],
    draft_comms=[staff_draft_resolved_outage("Microsoft Outlook and Teams", "from Nov. 12 to Nov. 13"),
                 community_draft_resolved_outage("Microsoft Outlook and Teams", "from Nov. 12 to Nov. 13",
                                                 "Some district emails and online class meetings may have been delayed or unavailable during that time.")],
    updates=[upd("2026-11-12", "Widespread outages begin."),
             upd("2026-11-13", "Customer impact ends."),
             upd("2026-11-14", "Resolved after the mail backlog clears."),
             upd("2026-11-20", "Microsoft publishes its final post-incident report.")],
    sources=[src("Fortune", "https://fortune.com/2026/12/01/us-system-outages-microsoft-faa-chase-nsa-ai-patching/")],
))


def main():
    ids = [i["id"] for i in I]
    assert len(ids) == len(set(ids)), "duplicate IDs"
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"generated": LAUNCH_DATE, "incidents": I}, indent=2, ensure_ascii=False) + "\n")
    from collections import Counter
    print(f"{len(I)} incidents -> {OUT.relative_to(ROOT)}", dict(Counter(i["status"] for i in I)))


if __name__ == "__main__":
    main()

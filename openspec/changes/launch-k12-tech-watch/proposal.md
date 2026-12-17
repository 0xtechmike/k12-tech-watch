# Proposal: Launch Technology Security Watcher for Education

## Summary

School technology leaders usually learn about vendor breaches, cloud outages and threats against schools from scattered sources: vendor status pages, news stories, agency advisories and peer email lists. Often staff and families have already heard by then. No single place quickly answers three questions:

1. **Does this affect schools?**
2. **What should I do?**
3. **What do I tell people?**

**Technology Security Watcher for Education** is a free public website that answers them. It is updated automatically every morning before the school day. Each entry:

- explains what happened in plain language
- rates how serious it is for schools
- lists next steps
- notes possible reporting obligations
- offers draft messages for staff and for families and the wider community

It grew out of a private tracker that one district technology director has kept since November 2026. This change turns that tracker into a shared resource.

## How it works

1. **Research.** Every morning, an AI research assistant (Anthropic's Claude) searches public sources for new and changed incidents. It updates the site's data file.
2. **Check.** An automated check, which involves no AI, verifies the update: every entry has a status, a severity and a credible source, and the update contains no credentials and no unofficial links in draft messages. If any check fails, nothing is published and yesterday's information stays up.
3. **Publish.** The website refreshes on its own. Every day's update is saved as one change that can be viewed and undone. The maintainer reviews each day's changes after they are published.

## What changes

- **A public website** with a status board. Each incident has one status, which can change as the facts change:

  | Status | Meaning |
  |---|---|
  | **Live** | Impact is happening now |
  | **Researching** | Reported, but scope or cause is unclear and impact is not ongoing |
  | **Addressing** | Contained or understood; recovery or notification under way |
  | **Resolved** | No open action remains for school districts; the incident moves to the archive |

- **A detail page for every incident.** Each page has:
  - a briefing
  - a severity rating with its reason
  - key facts
  - the stated cause, and who stated it
  - the systems or data affected
  - possible state or federal reporting
  - next steps
  - draft communications that can be copied
  - a dated timeline
  - sources
- **Clear editorial standards** published on the site:
  - a five-level severity rubric
  - criteria for what gets tracked
  - sourcing and attribution rules
  - a corrections policy, with a way to report an error
  - a statement that entries are AI-researched and published without review beforehand
- **A daily automated update** that runs before 7 a.m. Eastern, with strict limits on what it can change.
- **Launch data.** The maintainer's existing tracker entries are carried over, after being reviewed against the new inclusion criteria, made general for any district, and cleaned of anything internal.
- **Open licensing.** The code is free to reuse (MIT license) and the content can be shared with credit (CC BY 4.0), so other districts and organizations can reuse it.

## What it is not

- **Not legal advice.** Reporting notes point to laws that may apply and tell readers to confirm with counsel.
- **Not an official source.** It is independent of any school district, government agency or vendor, and it accepts no sponsorship.
- **Not reviewed before publishing.** Entries are published automatically and reviewed afterward. Readers should check the linked sources before acting.

## Out of scope for this change

- Accounts, logins, comments or subscriptions
- A server or database (the site stays a set of static files)
- Any one district's internal systems, contracts or planned actions
- Organizations outside K-12 as a target audience
- Items listed under Future work below

## Risks to privacy and public trust

- **Personal information.** The site is public and written by AI. No automated check can reliably catch a person's name in text. Mitigations:
  - strict writing rules
  - naming organizations only
  - naming a school district only when the incident is publicly confirmed
  - a daily review by the maintainer
  - a removal process that also clears the site's history
- **Inaccurate or manipulated content.** A web page could contain false claims or hidden instructions aimed at the AI. Mitigations:
  - every new entry needs a credible source
  - the AI cannot change the website itself and has no access to any passwords or keys
  - draft messages may contain only placeholder or official links
  - an automated check runs before anything is published
- **Credentials.** The AI service key is stored only in GitHub's encrypted settings. The research step cannot read it. GitHub secret scanning is turned on.
- **Public history.** Everything saved to the project is public forever, including these planning documents. Nothing internal is kept in the project.

## Capabilities

### New capabilities
- `incident-records`: what an incident contains, statuses, the severity rubric, inclusion criteria, sourcing, privacy, corrections, and rules for draft messages and reporting notes
- `status-board`: the home page, with a morning briefing, incidents grouped by status, sorting, search, filters, "new and updated" markers, a stale-data warning and the archive
- `incident-detail`: the page for one incident
- `daily-update`: the automated morning research, check and publish cycle
- `site-info`: the About page, editorial policies, disclaimer, contact and corrections channel, licensing, visitor privacy and accessibility

### Modified capabilities
None. This is the project's first set of specifications.

## Impact

- **New public GitHub repository** for the project, which the maintainer creates. The website is served by Netlify, and only the published site folder is visible to visitors.
- **Scheduled GitHub job** using an Anthropic API key. Expected cost is a few dollars a month, with a monthly spending cap set in the Anthropic console.
- **Existing prototype** (site page, data file, migration script, daily instructions, workflow) is revised to meet these specifications.

## Future work

- An RSS feed or an email digest
- Separate pages per incident, for better link previews in email and Teams and for search engines
- A state-by-state reference for student-data breach reporting
- A print-friendly view of draft messages
- A public list of open questions, written generally
- Community contributors, with review before publishing
- A custom web address

# Spec Delta

## Purpose

Defines what an incident record contains and the editorial rules every record follows. It covers statuses, severity, what gets tracked, sourcing, privacy, corrections, draft communications and reporting guidance, so readers can trust that entries are consistent.

## ADDED Requirements

### Requirement: Record contents
Each incident SHALL have:
- an ID, title and status
- sector, region, scope and a K-12-relevant flag
- severity with a reason
- start date and a date description
- last-updated date and status note
- a briefing, key facts, the stated cause, and the systems or data affected
- reporting guidance, next steps and draft communications
- a dated timeline and sources

A field with nothing known SHALL say "Not yet known" rather than be left out.

#### Scenario: New incident with gaps
- **WHEN** an incident is added before its cause is known
- **THEN** every field is present, and the stated cause reads "Not yet known"

### Requirement: Where an incident applies
Each incident SHALL have a scope of state, national or worldwide. State-scoped incidents SHALL list the two-letter codes of the states involved; national and worldwide incidents SHALL list none.

#### Scenario: One district's attack
- **WHEN** a district in Ohio reports a cyberattack
- **THEN** its scope is "state" and its states list is ["OH"]

#### Scenario: Global outage
- **WHEN** a cloud service fails worldwide
- **THEN** its scope is "worldwide" and it appears under every state in the board's state filter

### Requirement: Stable IDs
Each incident ID SHALL be the organization name and start date, in lowercase with hyphens (for example `college-board-2026-11-27`). IDs SHALL be unique and SHALL NOT change after publication, so shared links keep working.

#### Scenario: Title edited later
- **WHEN** an incident's title is reworded
- **THEN** its ID and link stay the same

### Requirement: Clean titles
Titles SHALL name the organization and the affected service in plain words. They SHALL NOT be cut off mid-word or leave a bracket unclosed.

#### Scenario: Long service list
- **WHEN** an outage affects many services
- **THEN** the title names the main ones, for example "Microsoft 365 — Teams, SharePoint and OneDrive", and the full list goes in "Systems or data affected"

### Requirement: Status definitions
Each incident SHALL have one status:
- **LIVE:** impact is happening now.
- **RESEARCHING:** reported, but scope or cause is unclear and impact is not ongoing.
- **ADDRESSING:** contained or understood; recovery, investigation or notification is under way.
- **RESOLVED:** no open action remains for school districts.

If impact is ongoing, the status SHALL be LIVE even when the cause is unclear.

#### Scenario: Outage with unknown cause
- **WHEN** a platform is down and the vendor has not given a cause
- **THEN** the status is LIVE

#### Scenario: Service restored
- **WHEN** a vendor reports full restoration of an outage
- **THEN** the status becomes RESOLVED, with a timeline entry citing the announcement

#### Scenario: Breach investigation finishes
- **WHEN** a breached vendor completes its investigation and its notices to affected institutions
- **THEN** the status becomes RESOLVED, even though no service was ever down

### Requirement: Status changes in either direction
An incident MAY enter at any status and MAY move in either direction as facts change. Every status change SHALL add a timeline entry giving the reason.

#### Scenario: Live to addressing
- **WHEN** a district reports its network is back but forensics continue
- **THEN** the status moves from LIVE to ADDRESSING, with a timeline entry

#### Scenario: Resolved incident reopens
- **WHEN** a resolved incident has new impact, such as newly disclosed data loss
- **THEN** it returns to an active status, and the timeline records why

### Requirement: Quiet incidents are archived
An ADDRESSING or RESEARCHING incident with no new public information for 30 days SHALL move to RESOLVED.

#### Scenario: No news for a month
- **WHEN** 30 days pass with no update on an addressing incident
- **THEN** it becomes RESOLVED, with the timeline note "No further public updates; archived."

### Requirement: Severity rubric
Severity SHALL be rated for a typical U.S. school district:
- **5 Critical:** confirmed data exposure at a widely used K-12 vendor, or an exploited flaw common in schools needing action within 48 hours.
- **4 High:** likely data exposure, or a core school platform down for hours during school.
- **3 Moderate:** K-12 relevant, limited or unconfirmed school impact.
- **2 Low:** indirect effect on schools.
- **1 FYI:** no expected school impact.

#### Scenario: Reason names the criterion
- **WHEN** an incident is rated 4
- **THEN** its reason states which High criterion applies, for example "multi-hour outage of a widely used student information system during school hours"

#### Scenario: One district's ransomware
- **WHEN** a single district suffers ransomware with no shared vendor involved
- **THEN** it is rated 3 or lower, with the reason stating that other districts are not directly affected

### Requirement: What gets tracked
An incident SHALL be marked K-12 relevant when it affects any of the following: a school, district or state education agency; a product widely used by schools; a threat campaign aimed at schools; or an advisory naming the education sector. Other incidents SHALL be tracked only if they disrupt widely used internet infrastructure (cloud, identity, email, DNS, major AI or communication platforms) or are nationally significant cyberattacks.

#### Scenario: Retail outage
- **WHEN** a retailer's online store goes down
- **THEN** it is not tracked

#### Scenario: Cloud outage hits a school vendor
- **WHEN** a cloud outage makes a student information system unavailable
- **THEN** it is tracked and marked K-12 relevant

#### Scenario: Same event reported twice
- **WHEN** a second report describes an incident already tracked
- **THEN** the existing incident is updated, and no new incident is added

### Requirement: Credible sources
Every incident SHALL cite at least one primary source (the organization, a government agency or a status page) or an established news outlet. Aggregators and blogs MAY supplement those sources but SHALL NOT be the only source. Links SHALL be the page's real address, not a redirect or proxy link.

#### Scenario: Only a blog reports it
- **WHEN** the only report of an incident is an unknown blog
- **THEN** the incident is not added until a credible source confirms it

### Requirement: Attributed claims
Causes and claims SHALL name who stated them. Speculation SHALL be labeled. Ransomware groups' statements SHALL be described as claims.

#### Scenario: Ransomware group claims theft
- **WHEN** a criminal group claims it stole a district's data
- **THEN** the record says the group claims it, and states whether the district has confirmed or denied it

### Requirement: No personal information
Records SHALL NOT contain personal information about any individual. That includes:
- student names, ID numbers, grades, IEP or 504 details, health, discipline, photos or family details
- sensitive staff information

Organizations and official spokespeople acting in their role MAY be named.

#### Scenario: Article names a student
- **WHEN** a source article names a student affected by a breach
- **THEN** the record refers only to "a student", or leaves the detail out

### Requirement: Naming affected districts
A school district SHALL be named only after it, a government agency or an established news outlet has publicly confirmed the incident. Records SHALL NOT link to criminal leak sites or stolen data.

#### Scenario: Unconfirmed claim on a leak site
- **WHEN** a district appears only on a ransomware group's leak site
- **THEN** it is not named, and the leak site is not linked

### Requirement: General to every district
Records SHALL be written for any school district. They SHALL NOT include one district's internal systems, contracts, decisions or to-do items.

#### Scenario: Private tracker item
- **WHEN** a launch-data item reads like one district's task, such as "confirm our servers are patched"
- **THEN** the public record gives the general advice, "Confirm internet-facing servers are patched", or the item is left out

### Requirement: Corrections and removals
The daily update SHALL NOT delete incidents. Corrections SHALL be made in place, with a dated timeline entry beginning "Correction:". The maintainer MAY withdraw an incident that proves false or out of scope. The maintainer MAY remove personal information completely, including from the project's history.

#### Scenario: Fact corrected
- **WHEN** a reported number turns out to be wrong
- **THEN** it is fixed, and the timeline shows "Correction:" with the date and source

#### Scenario: Incident withdrawn
- **WHEN** the maintainer withdraws a hoax incident
- **THEN** it leaves the board and the archive, and its link shows "Withdrawn on [date]: [reason]"

### Requirement: Safe draft communications
Draft communications SHALL be labeled by audience (Staff, Community or Board). They SHALL use bracketed placeholders, such as [Name] and [Title], for district details. Web addresses, email addresses and phone numbers SHALL appear only as placeholders or on a domain the incident already cites as a source.

#### Scenario: Unofficial support number
- **WHEN** a web page urges readers to call a support number not on the vendor's official site
- **THEN** the draft uses "[vendor support contact]" instead of that number

#### Scenario: Staff and community drafts
- **WHEN** a K-12-relevant incident is added
- **THEN** it has a staff draft and a community draft for families and the wider school community, each with a subject line, body and signature placeholder

### Requirement: Reporting guidance for every state
Reporting guidance SHALL do all of the following:
- label each note with its jurisdiction (Federal, or a named state)
- cite a source for any deadline or agency it names
- say that requirements vary by state and contract
- tell readers to confirm with counsel

It SHALL NOT state that a reader must or need not report.

#### Scenario: National vendor breach
- **WHEN** a vendor used in many states may have exposed student data
- **THEN** the guidance explains that student-data and breach laws vary by state, gives an example such as "New York (Ed Law 2-d)" with its source, and advises checking the vendor contract and counsel

### Requirement: Consistent dates
Dates SHALL be stored as YYYY-MM-DD. Any time given SHALL include its time zone.

#### Scenario: Outage window in UTC
- **WHEN** a vendor reports an outage from 11:05 to 16:00 UTC
- **THEN** the record keeps that window and also gives it in Eastern time

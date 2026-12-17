# Spec Delta

## Purpose

The home page of EdTech Security Watcher. It shows every active incident under its status, so a school technology leader can see at a glance what is happening, what changed since yesterday, and what to read first.

## ADDED Requirements

### Requirement: Status groups
The home page SHALL show one full-width list of active incidents, grouped as Live now, Being researched and Being addressed, in that order. Each group SHALL show its count and a one-line definition of the status, and its rows SHALL each begin with a severity tag showing the level number and label. Status and severity SHALL be shown by text as well as color.

#### Scenario: Board loads
- **WHEN** a visitor opens the home page
- **THEN** they see three labeled groups with counts, each holding a row for every incident in that status

#### Scenario: Empty group
- **WHEN** no incident is in Researching
- **THEN** that group says "Nothing is being researched right now."

### Requirement: Incident rows
Each row SHALL show:
- the severity tag, with the level number and label
- the title and the first lines of the briefing
- where the incident applies (a state, national or worldwide) and the sector
- a "K-12 relevant" tag when it applies
- the start date and the last-updated date

Selecting anywhere on a row SHALL open that incident's detail page.

#### Scenario: Open a row
- **WHEN** a visitor selects a row by mouse, touch or keyboard
- **THEN** the incident's detail page opens

### Requirement: Row order
Rows in each group SHALL be sorted by severity, highest first, then by start date, newest first.

#### Scenario: Two live incidents
- **WHEN** Live holds a severity-4 incident from last week and a severity-3 incident from today
- **THEN** the severity-4 incident appears first

### Requirement: New and updated markers
Rows for incidents added in the latest update SHALL show a "New today" tag. Rows for incidents changed in the latest update SHALL show an "Updated today" tag. The board SHALL offer a "Changed today" filter.

#### Scenario: Morning check
- **WHEN** a visitor applies "Changed today"
- **THEN** only incidents added or changed in the latest update remain

### Requirement: Search and filters
The page SHALL offer:
- a "Your state" filter, with a one-click "Show New York" shortcut, that shows the chosen state's incidents plus every national and worldwide incident; the choice is remembered in the visitor's browser and can be shared as a link (`?state=NY`)
- a text search across title, briefing, sector, region and affected systems
- a "K-12 relevant only" filter
- a "Severity 3 and above" filter

Filters SHALL combine, and SHALL update the board and archive without reloading the page.

#### Scenario: Choose a state
- **WHEN** a visitor chooses New York
- **THEN** New York incidents and all national and worldwide incidents remain, and incidents tied only to other states are hidden

#### Scenario: Search a vendor
- **WHEN** a visitor types "Turnitin"
- **THEN** only incidents that mention Turnitin remain in the groups and the archive

#### Scenario: Nothing matches
- **WHEN** a search matches no incidents
- **THEN** each group says that nothing is there right now

### Requirement: Resolved archive
Resolved incidents SHALL NOT appear in the status groups. They SHALL be listed in a collapsed archive at the bottom of the board, opened with a "Show resolved incidents ([count])" button, sorted by the date they were resolved, newest first, and each SHALL link to its detail page. A "See resolved incidents" shortcut beside the result count SHALL open the archive and move to it.

#### Scenario: Incident resolves
- **WHEN** an incident becomes Resolved in the daily update
- **THEN** once the site refreshes, it is gone from its group and at the top of the archive

#### Scenario: Find old incidents
- **WHEN** a visitor selects "See resolved incidents" near the top of the board
- **THEN** the archive opens and the page moves to it

### Requirement: Last-updated notice and stale-data warning
The page SHALL show the date of the latest update. If that update is more than 2 days old, a banner SHALL warn that the information may be out of date.

#### Scenario: Update stopped running
- **WHEN** a visitor opens the site 3 days after the last update
- **THEN** a banner reads "This page has not been updated since [date]. Information may be out of date."

### Requirement: Safe display of AI-written content
All incident text on the board SHALL be shown as plain text, never as markup or script.

#### Scenario: Data contains markup
- **WHEN** an incident title contains `<script>alert(1)</script>`
- **THEN** the card shows those characters literally, and no script runs

### Requirement: Morning briefing
The top of the home page SHALL give a one-line headline of how many incidents are live and being addressed, worded for the chosen state when one is set (for example, "For New York schools: 3 live incidents and 3 being addressed."). Beside it, a "Read these first" list SHALL link every active incident rated severity 4 or 5 that was added to the tracker in the past 7 days, counted from the briefing date. Older urgent incidents stay in their status group.

#### Scenario: Urgent incident
- **WHEN** a severity-5 incident was added two days ago and is live
- **THEN** it is listed under "Read these first" with its severity tag

#### Scenario: Older urgent incident
- **WHEN** a severity-5 incident was added three weeks ago and is still live
- **THEN** it is not under "Read these first", and it still appears in Live now

#### Scenario: Quiet week
- **WHEN** nothing rated 4 or 5 was added in the past 7 days
- **THEN** the list says so instead of disappearing

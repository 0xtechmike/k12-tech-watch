# Spec Delta

## Purpose

The home page of K-12 Tech Watch. It shows every active incident under its status, so a school technology leader can see at a glance what is happening, what changed since yesterday, and what to read first.

## ADDED Requirements

### Requirement: Status columns
The home page SHALL show columns for Live, Researching and Addressing, in that order. Each column SHALL show its count and a one-line definition of the status. Status SHALL be shown by text as well as color.

#### Scenario: Board loads
- **WHEN** a visitor opens the home page
- **THEN** they see three labeled columns with counts, each holding a card for every incident in that status

#### Scenario: Empty column
- **WHEN** no incident is in Researching
- **THEN** that column says "Nothing here right now"

### Requirement: Incident cards
Each card SHALL show:
- the title and the first lines of the briefing
- the severity as "[number] · [label]"
- the sector
- a "K-12 relevant" tag when it applies
- the start date and the last-updated date

Selecting a card SHALL open that incident's detail page.

#### Scenario: Open a card
- **WHEN** a visitor selects a card by mouse, touch or keyboard
- **THEN** the incident's detail page opens

### Requirement: Card order
Cards in each column SHALL be sorted by severity, highest first, then by start date, newest first.

#### Scenario: Two live incidents
- **WHEN** Live holds a severity-4 incident from last week and a severity-3 incident from today
- **THEN** the severity-4 incident appears first

### Requirement: New and updated markers
Cards for incidents added in the latest update SHALL show a "New" tag. Cards for incidents changed in the latest update SHALL show an "Updated" tag. The board SHALL offer a "Changed in last update" filter.

#### Scenario: Morning check
- **WHEN** a visitor applies "Changed in last update"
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
- **THEN** only incidents that mention Turnitin remain in the columns and the archive

#### Scenario: Nothing matches
- **WHEN** a search matches no incidents
- **THEN** each column says "Nothing here right now"

### Requirement: Resolved archive
Resolved incidents SHALL NOT appear in the columns. They SHALL be listed in a collapsed "Resolved / archive" section, sorted by the date they were resolved, newest first, and each SHALL link to its detail page.

#### Scenario: Incident resolves
- **WHEN** an incident becomes Resolved in the daily update
- **THEN** once the site refreshes, it is gone from its column and at the top of the archive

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

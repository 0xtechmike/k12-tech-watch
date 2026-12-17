# Spec Delta

## Purpose

The page for a single incident. It gives a school technology leader everything needed to understand the incident, act on it and communicate about it in one place, with a link that can be shared with colleagues.

## ADDED Requirements

### Requirement: Page header and summary
The detail page SHALL open with a large severity tag, the status, where the incident applies, the sector, the title and the status note. Beside it, an "At a glance" block SHALL show the severity as "[n] of 5 ([label])" with its reason, when it happened, the region, the last-updated date, and "On this page" links to Next steps, Draft communications, reporting, Timeline and Sources.

#### Scenario: Jump to drafts
- **WHEN** a visitor selects "Draft communications" under "On this page"
- **THEN** the page scrolls to the drafts and moves keyboard focus to that heading

### Requirement: Sections in a fixed order
Actions come before background. The detail page SHALL show these sections in this order:

1. Briefing
2. Next steps
3. Draft communications
4. State or federal reporting
5. Facts
6. Stated cause
7. Systems or data affected
8. Timeline
9. Sources

#### Scenario: Full record
- **WHEN** a visitor opens an incident with every field filled in
- **THEN** all sections appear in the order above

#### Scenario: Section not yet available
- **WHEN** an incident has no draft communications yet
- **THEN** the section still appears, with a short note that drafts are added when an incident is likely to affect schools

### Requirement: Shareable link
Each incident SHALL have its own link that opens straight to its detail page. The browser tab title SHALL name the incident. The page SHALL offer a way back to the board.

#### Scenario: Link shared by email
- **WHEN** a colleague opens a shared incident link
- **THEN** that incident's detail page loads directly, with its title in the browser tab

#### Scenario: Back to the board
- **WHEN** the visitor returns to the board
- **THEN** the tab title returns to "EdTech Security Watcher"

#### Scenario: Unknown link
- **WHEN** a link names an incident that does not exist
- **THEN** the page says the incident was not found, and offers a link back to the board

#### Scenario: Withdrawn incident
- **WHEN** a link names a withdrawn incident
- **THEN** the page shows "Withdrawn on [date]: [reason]", and nothing else from the record

### Requirement: Copyable draft communications
Each draft SHALL show its audience, its title, its full text and a copy button. The button SHALL copy the text exactly as shown, line breaks included.

#### Scenario: Copy a staff draft
- **WHEN** a visitor selects "Copy draft"
- **THEN** the full text is on their clipboard, and the button briefly reads "Copied"

#### Scenario: Copying blocked by the browser
- **WHEN** the browser does not allow copying
- **THEN** the button reads "Select the text to copy", and the text stays selectable

### Requirement: Timeline by date
The timeline SHALL list updates by date, newest first.

#### Scenario: Several updates
- **WHEN** an incident has updates from Dec. 1, Dec. 5 and Dec. 10
- **THEN** the Dec. 10 update is at the top

### Requirement: Safe source links
Sources SHALL appear as named links that open in a new tab. Only web addresses starting with http or https SHALL be clickable. Any other address SHALL be shown as plain text.

#### Scenario: Unsafe link in data
- **WHEN** a source address begins with `javascript:`
- **THEN** it appears as plain text, is not a link, and nothing runs

### Requirement: Safe display of AI-written content
All incident text on the detail page, draft communications included, SHALL be shown as plain text, never as markup or script.

#### Scenario: Draft contains HTML
- **WHEN** a draft contains `<img src=x onerror=alert(1)>`
- **THEN** the page shows those characters literally, and nothing runs

### Requirement: Your state's reporting links
When a visitor has chosen a state, each incident's reporting section SHALL list that state's official pages for reporting a school data breach or cyber incident, each with its agency and a one-sentence note. The links come from `public/data/state-reporting.json`, which people maintain and the daily AI step cannot edit, and SHALL be https pages on .gov or .us sites. With no state chosen, the section SHALL invite the visitor to choose one; with no links on file for the state, it SHALL say so.

#### Scenario: New York visitor
- **WHEN** a visitor who chose New York opens an incident
- **THEN** the reporting section links NYSED's data incident reporting page and the DHSES cyber incident reporting page

#### Scenario: State not yet covered
- **WHEN** a visitor's state has no links on file
- **THEN** the section says no official page has been found yet and points to the correction form


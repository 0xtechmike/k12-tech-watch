# Spec Delta

## Purpose

The site-wide information that makes EdTech Security Watcher trustworthy and reusable. It covers who runs the site, how entries are produced, its editorial policies, how to report errors, licensing, visitor privacy, accessibility and protections for visitors.

## ADDED Requirements

### Requirement: Disclaimer on every page
Every page SHALL say in its footer, in one short line, that entries are written by AI from public sources, are published before a person reviews them, and should be checked against their sources before acting. The footer SHALL link to the About page, which carries the full policies, and SHALL credit the publisher, TechMinded Inc, with a link to its website.

#### Scenario: Any page
- **WHEN** a visitor views the board or any detail page
- **THEN** the disclaimer and a link to the About page appear in the footer

### Requirement: Notes beside drafts and reporting
Each incident page SHALL note beside its drafts that they are templates to review before sending, and beside its reporting notes that they are general information, not legal advice.

#### Scenario: Reporting section
- **WHEN** a visitor reads an incident's reporting notes
- **THEN** a note beside them says they are not legal advice

### Requirement: About page with editorial policies
An About page SHALL cover:
- who maintains the site, by role
- the statement that it is independent and accepts no sponsorship
- how and when it is updated
- the AI disclosure
- the status definitions, severity rubric and inclusion criteria
- the sourcing rules and corrections policy

The policy text SHALL match the incident-records rules.

#### Scenario: Reader checks the method
- **WHEN** a reader wants to know what "4 · High" means
- **THEN** the About page shows the full severity rubric

#### Scenario: Reader checks independence
- **WHEN** a reader opens the About page
- **THEN** it states that the site is not an official publication of any school district, agency or vendor

### Requirement: Report a correction or suggest an incident
Every page SHALL link to "Report a correction or suggest an incident". The form SHALL warn: "Do not include student or staff personal information. Submissions are public."

#### Scenario: Reader spots an error
- **WHEN** a reader selects the link
- **THEN** they reach a short public form for corrections or suggestions, which shows the personal-information warning

### Requirement: Open licensing
The website code SHALL be licensed MIT. Original written content SHALL be licensed CC BY 4.0. Quoted material SHALL be credited to its owners. The license SHALL be stated on the About page and in the project.

#### Scenario: Another district reuses a draft
- **WHEN** a district wants to adapt a draft message
- **THEN** the About page tells them they may, with credit

### Requirement: Visitor privacy
The site SHALL NOT use cookies, analytics, trackers or third-party scripts, fonts or images. The About page SHALL say so.

#### Scenario: Page load
- **WHEN** a visitor loads any page
- **THEN** the browser contacts only the site itself until the visitor follows an outside link

### Requirement: Accessibility
The site SHALL meet WCAG 2.1 Level AA in light and dark mode:
- text and status labels SHALL meet 4.5:1 contrast
- every control SHALL work by keyboard with a visible focus outline
- at 360 pixels wide, nothing SHALL scroll sideways

#### Scenario: Keyboard only
- **WHEN** a visitor uses only the keyboard
- **THEN** they can search, filter, open an incident, copy a draft and return to the board

#### Scenario: Dark mode
- **WHEN** the visitor's device uses dark mode
- **THEN** every status label still meets 4.5:1 contrast

#### Scenario: Phone
- **WHEN** the site is viewed 360 pixels wide
- **THEN** the columns stack, and nothing scrolls sideways

### Requirement: Only the site is published
Visitors SHALL be able to reach only the website's own files. Planning documents, scripts and automation settings SHALL NOT be served.

#### Scenario: Probing for internal files
- **WHEN** a visitor requests a script or workflow file by its path on the site
- **THEN** the site returns "not found"

### Requirement: Browser security protections
The site SHALL send headers that do the following:
- allow scripts and data only from the site itself
- block other sites from embedding it
- stop browsers from guessing file types
- send no referrer information to outside links

#### Scenario: Injected outside script
- **WHEN** a page somehow contains a script tag pointing to another site
- **THEN** the browser refuses to load it

### Requirement: QR code for presenting
On screens wider than a phone, the header SHALL show a QR code, stored on the site itself, that opens https://edtechsecuritywatcher.netlify.app/, so people can scan the site when it is shown on a projector. It SHALL be dark on white in both light and dark modes, and hidden on phone-sized screens.

#### Scenario: Shown on a projector
- **WHEN** a presenter shows the board on a large screen
- **THEN** a person can scan the header QR code with a phone to open the site

#### Scenario: Visiting on a phone
- **WHEN** a visitor opens the site on a phone
- **THEN** the QR code is hidden

### Requirement: Light and dark theme switch
The header SHALL offer a "Dark mode" switch on every page. Until a visitor uses it, the site SHALL follow the device's light or dark setting. A visitor's choice SHALL be remembered in their browser, apply on every page, and be applied before the page draws so the wrong theme never flashes. Printing SHALL always use the light theme.

#### Scenario: Turn on dark mode
- **WHEN** a visitor on a light-mode device turns on "Dark mode"
- **THEN** the site switches to dark, and stays dark on later visits and on the About page

#### Scenario: No choice made
- **WHEN** a visitor has never used the switch
- **THEN** the site matches their device's setting

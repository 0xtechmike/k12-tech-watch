# Tasks

## 1. Launch data

- [x] 1.1 Remove the `watch` list from `migrate.py` output. Verify the data file has no `watch` key and no text starting "District:".
- [x] 1.2 Apply the inclusion criteria in `migrate.py`. Verify that every remaining incident is K-12 relevant or major internet infrastructure, and that no retail, travel or banking-only outage remains.
- [x] 1.3 Generate IDs as `<organization>-<YYYY-MM-DD>` and write clean titles. Verify that every ID matches the pattern and is unique, and that no title ends mid-word or has an unclosed bracket.
- [x] 1.4 Rebuild timelines from the dated notes in the private tracker, and set each last-updated date to the newest timeline date. Verify that `last_updated` equals the newest timeline date for every incident, and that each active incident has more than one timeline entry where the tracker has the history.
- [x] 1.5 Re-rate severity against the rubric. Verify that each reason names its rubric level, and list the ratings for the maintainer to review.
- [x] 1.6 Add jurisdiction-labeled reporting guidance and a staff draft (with placeholders, and no unofficial links or phone numbers) to every K-12-relevant incident. Verify by count: zero K-12-relevant incidents are missing either.
- [x] 1.7 Replace redirect and proxy links, and add a primary or established-news source to any active incident with only aggregator sources. Verify against the check-script rules in 2.1.
- [x] 1.8 Remove district-specific wording, using a private list of the maintainer's district and system names kept outside the repository. Verify that a search for each term finds nothing in `public/` or `openspec/`.
- [x] 1.9 Normalize dates to YYYY-MM-DD, with times carrying a zone. Verify with the date checks in 2.1.

## 2. Automated safety checks and the daily workflow

- [x] 2.1 Write `scripts/check_data.py` with every rule in design Decision 5. Verify that it passes the launch data and fails one deliberately broken copy per rule (at least 10 cases).
- [x] 2.2 Rewrite `.github/workflows/daily.yml` into a research job and a publish job (design Decision 4), with the 10:00 UTC schedule, concurrency group, 30-minute limit, maximum turns and bot commit identity. Verify by reading it against the daily-update spec, requirement by requirement.
- [x] 2.3 Add a publish-job step that fails if any file other than the data file changed. Verify by running the publish steps locally against a test copy with an extra changed file, and confirming the step fails.
- [x] 2.4 Rewrite `scripts/daily_prompt.md` to be self-contained (design Decision 6). Verify that every incident-records and daily-update requirement maps to a line in the prompt.
- [x] 2.5 Move the status definitions out of the data file and into `app.js`. Verify that the check script rejects a data file that contains them.

## 3. Website

- [x] 3.1 Move the site into `public/`, split the script into `app.js` and the styles into `styles.css`, and update `netlify.toml` with the publish folder and the headers from design Decision 3. Verify that the page works locally with the Content-Security-Policy applied, and that the browser console shows no policy errors.
- [x] 3.2 Fix the prototype gaps in design Decision 10, except contrast. Verify each one against its spec scenario.
- [x] 3.3 Add the New/Updated tags, the "Changed in last update" filter, the stale-data banner and the withdrawn-incident view. Verify with test data that triggers each one.
- [x] 3.4 Add `about.html` with the policies, independence statement, AI disclosure, licensing and visitor-privacy text, and add the site-wide footer. Verify that the About text matches the incident-records rules and that the footer is on every page.
- [x] 3.5 Fix the color contrast for light and dark modes. Verify that every status label and all text measure at least 4.5:1.
- [x] 3.6 Run an automated browser test of every status-board, incident-detail and site-info scenario, listed by name. Verify that each passes with no console errors.
- [x] 3.7 Run the safety test: load data with script and image markup in a title, a briefing and a draft, plus a `javascript:` source link. Verify that the markup shows as plain text, nothing runs, and the link isn't clickable.
- [x] 3.8 Run an accessibility check (axe) in light and dark mode, then do a keyboard-only pass at desktop size and at 360 pixels wide. Verify zero serious or critical issues, and that every keyboard scenario works.

## 4. Pre-publication review

- [x] 4.1 Initialize git locally, with no remote yet, and confirm the private tracker file is ignored. Verify that `git status` doesn't list it.
- [x] 4.2 Scan every file to be committed, including `openspec/`, `.agents/` and `.claude/`, for personal information, district names and credential patterns. Verify that the scan finds nothing, and record the terms searched.
- [ ] 4.3 Add `README.md` (with the removal runbook), `LICENSE` (MIT for code, with a CC BY 4.0 notice for content), and GitHub issue forms for corrections and suggestions that carry the personal-information warning. Remove `SPEC.md`. Verify that the files render correctly on GitHub after task 5.2.
- [x] 4.4 The maintainer reviews the launch data and the About page. Verify with the maintainer's sign-off.

## 5. Repository and hosting

- [ ] 5.1 The maintainer creates an empty public GitHub repository for the project. Verify that it can be reached for pushing.
- [x] 5.2 Commit and push. Verify that the files appear on GitHub and that the private tracker file does not.
- [ ] 5.3 The maintainer turns on secret scanning and push protection, adds the `ANTHROPIC_API_KEY` secret, and sets a monthly spending cap in the Anthropic console. Verify each setting on its settings page.
- [ ] 5.4 The maintainer connects the repository to Netlify, with publish folder `public/` and no build command. Verify that the Netlify address shows the board, and that requesting `/scripts/check_data.py` returns "not found".
- [ ] 5.5 Check the live headers. Verify that the deployed site sends the Content-Security-Policy, nosniff and referrer headers.
- [ ] 5.6 Confirm that GitHub's failure emails reach the maintainer. Verify by running a deliberately failing manual run and checking that the email arrives.

## 6. First runs

- [ ] 6.1 Start the daily update by hand. Verify that both jobs succeed, that one dated change touches only the data file, and that the site shows the new date.
- [ ] 6.2 Review the first run's changes for accuracy, sources, attribution, personal information and draft links. Verify with the maintainer's sign-off, or with a revert and a prompt fix.
- [ ] 6.3 Watch seven scheduled runs. Verify that each run finished before 7 a.m. Eastern and passed review, or record each failure and its fix.
- [ ] 6.4 Retire the maintainer's previous tracking process. Verify that the old scheduled job is disabled and no longer runs.

## Workflow follow-up

- Archive this change with `/openspec-archive-change` once every task is checked off.

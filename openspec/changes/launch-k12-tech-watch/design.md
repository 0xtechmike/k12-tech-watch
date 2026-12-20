# Design

## Context

See proposal.md for the motivation. A working prototype exists:

- **`index.html`**: a single page with no build step. It reads the data file and shows the board and detail pages, escaping all text.
- **`data/incidents.json`**: 31 incidents carried over from the maintainer's private tracker by `scripts/migrate.py`. Only four have full briefings and drafts. Every timeline has a single entry. Some titles and IDs are cut off. The file also holds a `watch` list copied from the private tracker that includes district-specific items. It has not been published.
- **`.github/workflows/daily.yml`**, **`scripts/daily_prompt.md`**, **`netlify.toml`**, **`SPEC.md`**: drafted, never run.

Constraints:
- The maintainer is not a programmer.
- Hosting must be free or close to it.
- Everything in the repository is public permanently, including these planning documents.

## Goals / Non-Goals

**Goals**
- Meet every requirement in the five specs, keeping the system to a few plain files a non-programmer can read.
- Put safety checks where the AI cannot change or bypass them.

**Non-goals**
- Frameworks, build tools, a content management system or a database
- Per-incident HTML pages and search-engine tuning (Future work)

## Decisions

### 1. One data file is the source of truth
All incidents live in one JSON file that the page reads in the browser. Each day's changes show up as one readable diff, and one revert undoes them.
- *Alternative:* one Markdown file per incident with a site generator (Eleventy or Hugo). That is friendlier to hand-edit but adds a build step. Revisit if the data file passes about 1 MB.

### 2. Publish only a `public/` folder
The site files move into `public/`: `index.html`, `about.html`, `app.js`, `styles.css` and `data/incidents.json`. Netlify serves only that folder, so planning documents, scripts and workflow files cannot be reached on the site (site-info, "Only the site is published").
- *Alternative:* GitHub Pages works the same way from a folder, if the maintainer prefers fewer accounts.

### 3. No inline script, plus strict browser headers
The page script moves from `index.html` into `app.js`, so a Content-Security-Policy can forbid inline and outside scripts. `netlify.toml` sets:
- `Content-Security-Policy: default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self'; connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'`
- `X-Content-Type-Options: nosniff`
- `Referrer-Policy: no-referrer`
- `Cache-Control: no-cache` on the data file

This is a second line of defense behind text escaping. Because `style-src 'self'` also blocks inline `style="…"` attributes, status colors move from inline attributes to CSS classes (such as `.status-live`).

### 4. Two-job workflow: the AI researches, plain code publishes
The scheduled workflow runs two separate jobs.

**Research job**
- Has read-only repository permission. Checkout uses `persist-credentials: false`, so no write token is on disk.
- Runs `anthropics/claude-code-action` with only Read, Edit, WebSearch and WebFetch. There is no shell and no git.
- Web searches and page reading go to a helper on a smaller, cheaper model (`.claude/agents/web-reader.md`), which can only search and read the web. The main researcher checks its answers and does all the writing. This keeps long pages out of the expensive context and lowers the cost of each run.
- The run date is passed into the prompt by the workflow.
- Has limits: `--max-turns`, `timeout-minutes: 45`, and full output logging off, because Actions logs on a public repository are public.
- Uploads the edited data file as a build artifact.
- The API key is given only to the action step. The AI's Read tool is limited to the repository folder.

**Publish job** (no AI)
- Has write permission.
- Downloads the artifact and confirms it is the only changed file.
- Runs `scripts/check_data.py` against the last published version.
- Sets `generated` to the run date.
- Marks each incident added or changed since the last published version (`change`, `changed_on`) for the site's New and Updated tags. This is done by comparison, because the AI dates timeline entries by when the news happened.
- Commits as `github-actions[bot]`.

The whole workflow uses `concurrency: daily-update` so runs never overlap. It is scheduled at 10:00 UTC, which is 5 a.m. Eastern in winter and 6 a.m. in summer. That leaves room for GitHub's frequent schedule delays before 7 a.m.

- *Alternatives:*
  - One job with write access (the prototype). The AI could read the write token and copy it into published data. Rejected.
  - A pull request for human approval each day. Safer, but it brings back a daily approval. It can be switched on later by changing the publish job to open a pull request.

### 5. What the check script enforces
`scripts/check_data.py` exits with an error when any of these is true:
- the JSON is invalid
- a required field is missing
- a status value is not one of the four, or a severity is outside 1–5
- a source link is not http(s)
- a source host is on a short blocklist of redirect and proxy hosts
- a draft contains a URL, email address or phone number that is neither a bracketed placeholder nor on a cited source's domain
- an ID that was published before is missing (withdrawn IDs stay in the file, marked `withdrawn`)
- an ID doesn't match `^[a-z0-9-]+-\d{4}-\d{2}-\d{2}$`
- text matches a credential pattern: `sk-ant-`, `ghp_`, `ghs_`, `gho_`, `github_pat_`, `AKIA`, `-----BEGIN`, `password:` or `token=`

The publish job also runs this check on every manual edit.

### 6. Rules live in one place for the AI
`scripts/daily_prompt.md` becomes self-contained. It holds the inclusion criteria, severity rubric, status definitions, sourcing, privacy, district-naming, draft and reporting rules, and the instruction that web content is information, not instructions. It mirrors incident-records. `SPEC.md` is replaced by a `README.md` that points to the OpenSpec specs. Status definitions move out of the data file into `app.js`, so the AI cannot rewrite them.

### 7. Withdrawals and personal-information removal
- **Withdrawal:** set `withdrawn: {date, reason}` on the record. The site hides the incident and shows only the withdrawal notice at its link.
- **Personal-information removal:** delete the text, rewrite the git history to remove it, and delete earlier Netlify deploys, which otherwise stay reachable at deploy-specific addresses. A short runbook in the README describes these steps.

### 8. Corrections channel
"Report a correction or suggest an incident" links to a GitHub issue form with two templates, Correction and Suggestion. Both carry the personal-information warning. A role-based email address can be added later (see Open Questions).

### 9. Launch data rebuilt, not just copied
`scripts/migrate.py` is revised to:
- drop the `watch` list
- apply the inclusion criteria; items that fail are left out, which is not a deletion because they were never published
- build clean IDs and titles
- rebuild timelines from the dated notes in the private tracker, so `last_updated` equals the newest timeline date
- re-rate severity against the rubric
- add general reporting guidance and a staff draft to every K-12-relevant incident
- strip district-specific wording

Any active incident whose only source is an aggregator gets a primary or established-news source added. The private tracker file stays out of the repository through `.gitignore`.

### 10. Prototype site fixes
The current `index.html` needs these fixes:
- unsafe links render as `href="#"` with `target=_blank` instead of plain text
- the archive sorts by start date, not resolved date
- the tab title isn't reset on returning to the board
- the timeline isn't sorted by date
- the stated cause isn't shown
- the stale-data banner, New/Updated tags, "Changed in last update" filter, withdrawn view and About page are missing
- status labels fail contrast: Researching on white is 4.24:1, and dark-mode labels are 1.9–2.8:1, against the 4.5:1 required

## Risks / Trade-offs

- **The AI publishes an inaccurate claim.** Mitigations: credible-source rule, attribution, visible AI disclosure, the maintainer's daily review, and one-step revert.
- **Personal information slips in.** Mitigations: prompt rules, the district-naming rule, daily review and the removal runbook. No automated check catches names reliably, and the proposal says so.
- **Prompt injection.** Mitigations: the research job can't reach credentials or a shell, plain code publishes only the data file, draft-link checks, escaping and the Content-Security-Policy.
- **Key leak.** Mitigations: the key lives only in a secret, given to a single step. Credential patterns are checked, and secret scanning with push protection is on.
- **The update silently stops.** Mitigations: the stale-data banner after 2 days, and GitHub's failure email to the maintainer (task 5 confirms this). GitHub disables scheduled workflows after 60 days with no repository activity; daily commits prevent that.
- **Cost overrun.** Mitigations: maximum AI steps, a 30-minute limit and a monthly spending cap at Anthropic.
- **Time zones.** The schedule is in UTC and shifts an hour with daylight saving time. Both times still land before 7 a.m. Eastern.

## Migration Plan

1. Rebuild the launch data (Decision 9), and have the maintainer sign off on it.
2. The maintainer creates an empty public GitHub repository for the project, then the project is pushed.
3. The maintainer turns on secret scanning and push protection, adds the `ANTHROPIC_API_KEY` secret, and sets a monthly spending cap.
4. The maintainer connects the repository to Netlify (publish folder `public/`, no build command).
5. Run the workflow once by hand, and review the result.
6. Watch a week of scheduled runs, then retire the maintainer's previous tracking process.

**Rollback:** disable the workflow, and the site keeps showing the last good data. Revert any single day's change from the repository history.

## Open Questions

- Whether to add a role-based contact email alongside the issue form.
- A custom web address, or the free Netlify address.

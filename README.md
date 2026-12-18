# EdTech Security Watcher

A free daily briefing on technology outages, data breaches and security risks that affect schools, written for school technology leaders. Each entry explains what happened in plain language, rates how serious it is for schools, lists next steps, notes possible reporting obligations, and offers draft messages for staff and families.

**Live site: https://edtechsecuritywatcher.netlify.app/**

Read [About and policies](https://edtechsecuritywatcher.netlify.app/about.html) for how entries are produced, what gets tracked, the severity rubric and the corrections policy.

## Report a correction or suggest an incident

[Open a correction or suggestion](../../issues/new/choose). Issues are public: do not include personal information about students, staff or families.

## How it works

1. **Research (AI).** Every morning a GitHub Actions job runs Claude with web search, following [`scripts/daily_prompt.md`](scripts/daily_prompt.md). It can read the project and the web and edit only `public/data/incidents.json`. It has no shell, no git credentials and no access to secrets.
2. **Check and publish (no AI).** A second job runs [`scripts/prepare_publish.py`](scripts/prepare_publish.py), which applies every rule in [`scripts/check_data.py`](scripts/check_data.py) and confirms that nothing else changed. Only then does it commit the day's update. If anything fails, nothing is published.
3. **Serve.** Netlify serves only the `public/` folder. The page builds everything from the data file as plain text, and strict security headers in [`netlify.toml`](netlify.toml) block outside scripts other than Google Tag Manager, which counts visits.

The requirements are written as specifications in [`openspec/`](openspec/).

## Project layout

| Path | What it is |
|---|---|
| `public/` | The website: `index.html`, `about.html`, `app.js`, `styles.css` and `data/incidents.json` |
| `scripts/daily_prompt.md` | The AI's daily instructions and editorial rules |
| `scripts/check_data.py` | Automated checks run before every publish |
| `scripts/prepare_publish.py` | The publish step: checks, sets the update date and marks new or updated entries |
| `scripts/migrate.py` | Builds the launch data (one-time) |
| `.github/workflows/daily.yml` | The scheduled research and publish jobs |
| `openspec/` | Specifications and planning documents |

## Run the checks yourself

You need Python 3.11 or later; nothing to install.

```bash
python3 scripts/check_data.py public/data/incidents.json
python3 -m unittest scripts/test_check_data.py
```

To preview the site, serve the `public/` folder, for example `python3 -m http.server -d public 8000`, then open http://localhost:8000.

## Maintainer runbook

**Undo a bad daily update.** Find the "Daily update YYYY-MM-DD" commit in the history and revert it on GitHub (or `git revert <commit>`). Netlify republishes automatically.

**Correct an entry.** Edit the record in `public/data/incidents.json`, add a timeline entry beginning "Correction:", run the checks, and commit.

**Withdraw an entry.** Replace the record with only its ID and a withdrawal notice. Keep the ID so its link still works:

```json
{ "id": "example-org-2026-12-01", "withdrawn": { "date": "2026-12-20", "reason": "The reported incident was a hoax." } }
```

**Keep state reporting links current.** `public/data/state-reporting.json` lists each state's official pages for reporting a school data breach or cyber incident. People maintain it; the daily AI step cannot edit it. After changing it, run `python3 scripts/check_data.py public/data/state-reporting.json --state-links` and update `checked` to the date you reviewed the links. A GitHub Actions workflow ("Check state reporting links") opens every link on the first of each month and whenever the file changes; a broken link fails the run, and its summary lists links to fix or to open by hand. Research notes on each state are in `scripts/state_reporting_review.md`.

**Review each daily run.** Open the run in GitHub (Actions, then "Daily update") and read its summary page: the AI's research notes, then "Possible duplicates to review". A possible duplicate does not stop publishing. If it is the same event, merge it: copy any new facts, timeline entries and sources into the original incident, then withdraw the duplicate with the reason "Duplicate of [original ID]."

**Remove personal information completely.** If personal information was ever published:
1. Remove it from the data file and commit.
2. Rewrite the repository history to remove it from earlier commits (GitHub's guide: "Removing sensitive data from a repository"), then force-push.
3. In Netlify, delete earlier deploys, which stay reachable at their own deploy addresses.
4. Ask GitHub Support to clear cached views if needed.
5. Follow your own district's privacy-incident procedures.

**Pause the daily update.** In GitHub, open Actions, then "Daily update", and select "Disable workflow". The site keeps showing the last good data, with a warning banner after two days.

## License

The code is released under the [MIT License](LICENSE). Original written content, including draft messages, is licensed under [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/). Quoted material belongs to its owners.

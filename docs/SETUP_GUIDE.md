# Setup and Editing Guide

This guide covers:

1. What is in the package, and what you need installed
2. Previewing and rebuilding on your computer
3. Putting the project on GitHub
4. Publishing on Netlify
5. Editing heatmap entries
6. Editing portfolio text
7. The Decap CMS editor (`/admin`): what is done and what you need to finish
8. Known issues

---

## 1. What is in the package

| Path | What it is |
| --- | --- |
| `site/index.html` | The portfolio website. |
| `site/heatmap.html` | The competition heatmap. |
| `site/admin/` | The editor page for Decap CMS (`/admin`). |
| `content/heatmap/` | One JSON file per competition entry (79 files). |
| `content/site/` | Portfolio text and facts, one JSON file per section. (`src/content.js` is an old copy; the build does not read it.) |
| `src/portfolio-template.html` | Layout and styling of the portfolio page. |
| `src/build.py` | Builds `site/index.html`. |
| `src/build_heatmap.py` | Builds `site/heatmap.html` from `content/heatmap/`. |
| `netlify.toml` | Netlify build settings. |
| `qa/check.py` | Optional browser check. |
| `LICENSE` | MIT licence. |

**Dependencies:** none for the website itself. The build scripts need **Python 3.10+** and use only the standard library. The browser check needs Playwright, and only if you choose to run it.

## 2. Install what you need

| Tool | Why | Check |
| --- | --- | --- |
| Python 3.10+ | Builds the pages | `python3 --version` |
| Git | Sends the project to GitHub | `git --version` |
| GitHub account | Hosts the code and the editor login | github.com |
| Netlify account (free) | Publishes the site | netlify.com |

**Windows:** install Python from python.org and tick "Add Python to PATH". Use `python` instead of `python3`.
**macOS:** `python3` is usually installed already.

## 3. Preview and rebuild on your computer

**3.1.** Unzip the package into a folder, for example `Documents/portfolio-site`.

**3.2.** Open a terminal in that folder. On Windows, open the folder in File Explorer, click the address bar, type `cmd` and press Enter.

**3.3.** Build both pages:

```bash
python3 src/build.py
python3 src/build_heatmap.py
```

You should see `built site/index.html` and `wrote site/heatmap.html entries: 79`.

**3.4.** Preview:

```bash
cd site
python3 -m http.server 8000
```

Open <http://localhost:8000/> in your browser. Press `Ctrl+C` in the terminal to stop.

**3.5.** Open the Competitions page (press `4`, or click *Competitions*). Click **View as heatmap ↗** (Figure 1). It opens the heatmap. Click **← Back to Portfolio** (Figure 2, item 1) to return.

![Competitions heading with the View as heatmap link](screenshots/01-portfolio-view-as-heatmap.png)

*Figure 1. (1) The Competitions heading row. (2) The **View as heatmap** link.*

![Heatmap page with callouts](screenshots/02-heatmap-page.png)

*Figure 2. (1) **Back to Portfolio**. (2) Year/Month, Heatmap/Calendar and the navigation arrows. (3) The heatmap grid. (4) The legend.*

**3.6.** Click any coloured square. The day detail box lists everything on that day, with a link to each competition page. Click the same square again to clear the selection.

![Day detail box](screenshots/03-heatmap-day-detail.png)

*Figure 3. (1) The selected day. (2) The day detail box.*

## 4. Put the project on GitHub

**4.1.** On github.com, click **+ → New repository**. Name it `portfolio-site`. Choose **Private** for now. Do not tick "Add a README", because the package already has one.

**4.2.** From the project folder, run:

```bash
git init
git add .
git commit -m "Initial portfolio and heatmap"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/portfolio-site.git
git push -u origin main
```

Replace `YOUR-USERNAME` with your GitHub username. Git will ask you to sign in.

**4.3.** Refresh the repository page. You should see `site/`, `src/`, `content/`, `docs/`, `netlify.toml`, `README.md` and `LICENSE`.

## 5. Publish on Netlify

Netlify's screens change from time to time, so match the labels on your screen to these steps.

1. Log in to Netlify and choose **Add new site → Import an existing project**.
2. Connect GitHub and pick the `portfolio-site` repository.
3. Leave the build settings as they are. Netlify reads them from `netlify.toml`: the build command runs both build scripts, and the publish folder is `site`.
4. Click **Deploy**.

Netlify gives you an address, such as `https://something.netlify.app`. The portfolio is at `/`, and the heatmap is at `/heatmap.html`.

**Every push to GitHub redeploys the site.**

**Check that the build works:** open the deploy log. You should see `built site/index.html` and `wrote site/heatmap.html`. If the log says `python3: command not found`, tell me and I will change the build.

## 6. Edit heatmap entries

Each competition is one file in `content/heatmap/`, named after its `id` (for example `buildathon.json`).

**To change an entry:** open its file, edit the values, save, rebuild with `python3 src/build_heatmap.py`.

**To add an entry:** copy an existing file, rename it to a new `id` (lowercase, dashes, no spaces), change the values, rebuild.

**To delete an entry:** delete its file, rebuild.

**Fields:**

| Field | Meaning |
| --- | --- |
| `id` | Unique short name. Also the file name. |
| `name`, `org` | Competition name and organiser. |
| `cat` | Category: aptitude, bots, coding, manual, ml, probability or quant. |
| `date` | Registration or entry date, `YYYY-MM-DD`. |
| `status` | `registered`, `open`, `pending` (awaiting result), `out` (result out) or `not-qualified` (did not qualify; the entry is removed from the page). |
| `played` | `true` if you took part. |
| `events`, `results`, `waiting`, `submits` | Lists of `{ "date": "YYYY-MM-DD", "label": "..." }`. |
| `url`, `urlLabel` | Link shown in the day box. Write the label without the arrow. |
| `hidden` | `true` hides the entry from the heatmap. Hidden entries must have a `redReason` (why they are hidden). |
| `redReason` | Why it is hidden. Not published. |

**Reviewing hidden entries in the editor:** in `/admin`, open **Competition heatmap** and use the **Hidden only** / **Visible only** buttons above the entry list to filter. The magnifying-glass search at the top of the admin searches every collection, so you can type a name (e.g. `codevita`) instead of scrolling. If scrolling still feels sluggish, use those two controls rather than scrolling the full list — the full list renders every entry, which is the slow part.

**Privacy:** the heatmap page embeds the entries it shows. Hidden entries are filtered out of the page, but their names and links are still in the repository files. Keep the repository private unless you are happy for those to be public.

## 7. Edit portfolio text

Portfolio text is in `content/site/`, one JSON file per section (e.g. `competitions/sig.json`, `achievement-sets/sig.json`, `profile.json`). Edit with the editor at `/admin`, or open the files directly.

| Field | What it controls |
| --- | --- |
| `achievements` | The headline numbers on About. |
| `achievementSets` | One entry per competition result. Drives the ticker and the reels. |
| `projects` | Projects: links, bullets, stack. |
| `competitions` | One menu entry per competition, in list order. |
| `pendingCompetitions` | Events without final details. **Not shown on the site.** |
| `skills` | The Skills list. |

Keep the commas and quotation marks as they are. A missing comma stops the whole page from loading. After editing, run `python3 src/build.py` and check the page.

**Note:** the portfolio text is not yet managed by the editor. Section 8 explains the plan.

## 8. The Decap CMS editor (`/admin`)

**What it is:** Decap CMS is a free editor for websites stored in Git. You open `/admin`, log in with GitHub, fill in a form, and press **Publish**. Decap saves the change as a commit, and Netlify rebuilds the site.

**What is done:**

- The editor page: `site/admin/index.html`, which loads Decap from a public CDN.
- The editor settings: `site/admin/config.yml`, with one collection (**Competition heatmap**), one form field per entry field, dropdowns for category and status, **Hidden only** / **Visible only** filter buttons for the heatmap list, and the preview pane disabled (JSON entries have no preview template, so it only costs render work).
- Heatmap entries stored as one file each in `content/heatmap/`.
- The GitHub login helper, in `netlify/functions/`:
  - `auth.js` sends the editor to GitHub to log in.
  - `callback.js` receives GitHub's reply, exchanges the code for a token, and hands the token to the editor window.
  - `_shared.js` holds the shared code, with no secrets.
  - `netlify.toml` routes `/auth` and `/callback` to these functions.
- Tests for the helper: `qa/test_login_helper.js` (run with `node qa/test_login_helper.js`).

**What you need to do:**

1. **Set the GitHub OAuth App's callback.** On GitHub, go to **Settings → Developer settings → OAuth Apps → Portfolio CMS → Redirect URI** and set it to:
   ```
   https://portfolio-sxtym.netlify.app/callback
   ```
   Click **Update application**.
2. **Set the two Netlify environment variables** (Site configuration → Environment variables):
   - `GITHUB_CLIENT_ID`: the Client ID of the OAuth App.
   - `GITHUB_CLIENT_SECRET`: the client secret you generated. Do not paste it anywhere else.
3. **Check the repository name** in `site/admin/config.yml`. It must be `satyam-kumar-singh-sys/portfolio`.
4. **Add the new files to the repository.** The repo needs `netlify/functions/`, `netlify.toml`, `qa/test_login_helper.js` and `site/admin/config.yml`. Commit them and push. Netlify redeploys automatically.
5. **Test the login:** open `https://portfolio-sxtym.netlify.app/admin/`, click **Login with GitHub**, approve the app, then open **Competition heatmap**.
6. **Test a save:** change one small field, press **Publish**, then check that the deploy finishes and `/heatmap.html` shows the change.

If login fails, check the Netlify function log (**Logs → Functions**) and the callback URL on GitHub. The log shows which step failed, never the token.

**Portfolio text now round-trips:** the projects, competitions, achievements, skills and other sections live in `content/site/` and can be edited in `/admin`.

## 9. Known issues

- The portfolio page is `index.html`, so its address is `/`. The heatmap is `/heatmap.html`.
- The build scripts run on Netlify only if Netlify's image has `python3`. Check the first deploy log (section 5).
- The browser check (`qa/check.py`) needs Playwright and Chromium. The site does not.
- `.gitignore` covers caches and generated QA screenshots only. Keep private notes out of the repository.

## 10. Licence

MIT (see `LICENSE`). Anyone may reuse the code if the copyright notice is kept. Photos and written text are not covered by the MIT licence unless you say so.

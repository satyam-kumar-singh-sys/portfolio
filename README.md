# Satyam Kumar Singh · Portfolio

A personal portfolio in an arcade-cabinet style, with a competition heatmap page.
Plain HTML, CSS and JavaScript. No framework and no database. The build uses only the Python standard library.

## Screenshots

**Portfolio home**

![Portfolio home](docs/screenshots/portfolio-home.png)

**Competitions page** (press `4`, or click *Competitions*). The **View as heatmap ↗** link sits on the right of the heading.

![Competitions page](docs/screenshots/portfolio-competitions.png)

**Competition heatmap** (opened from the link above). **← Back to Portfolio** returns to the site.

![Heatmap page](docs/screenshots/heatmap-page.png)

**Day detail:** click any coloured square to list that day's entries, with the competition note and, once it is out, the result.

![Day detail](docs/screenshots/03-heatmap-day-detail.png)

**Editor login** (`/admin`). Sign in with GitHub, then use the **Import JSON** button to add entries in bulk.

![Editor before login](docs/screenshots/steps/admin-before-login.png)

## Quick start

```bash
python3 src/build.py            # builds site/index.html and site/llms.txt from content/site/
python3 src/build_heatmap.py    # builds site/heatmap.html from content/heatmap/*.json
cd site && python3 -m http.server 8000
```

Then open <http://localhost:8000/> in your browser.

## What's where

| Path | Purpose |
| --- | --- |
| `site/` | The published website (generated). Vercel publishes this folder. |
| `site/admin/` | The Decap CMS editor (`/admin`): `config.yml`, and `import.js` for the JSON import. |
| `content/site/` | Portfolio content: `profile.json` (name, bio, skills, GitHub, LinkedIn, email), `achievements.json`, `categories.json`, `pending.json`, `photo.png`, and one JSON file per project, competition and result set. |
| `content/heatmap/` | One JSON file per heatmap entry. This is what the heatmap reads. |
| `src/build.py` | Builds the portfolio page, its readable-without-JavaScript content, the SEO tags and `llms.txt`. |
| `src/build_heatmap.py` | Builds the heatmap page from `content/heatmap/`. |
| `src/portfolio-template.html` | Layout, styling and the screen logic of the portfolio page. |
| `src/content.js` | An older copy of the portfolio text. The build no longer reads it. Kept for reference. |
| `api/` | The GitHub login helper for `/admin` (Vercel functions). |
| `vercel.json` | Build and publish settings for Vercel. Runs both builders on each push. |
| `qa/check.py` | Optional browser check for errors and layout overflow. |
| `docs/SETUP_GUIDE.md` | Full setup, editing and publishing guide. |
| `docs/REMAINING_STEPS.md` | What is left to do, with diagrams of where to work. |
| `docs/screenshots/` | Images used in this README and the guides. |
| `docs/activity-map/activity_heatmap.html` | The Activity Map: study, competition, bot and GitHub work over a rolling 12 months. Standalone page with its own data array. Not published on the site, because it includes private competition details. |
| `docs/design-history/` | The design analysis (Word) and resume review notes. Not used by the site. |

## Requirements

| For | Needs |
| --- | --- |
| Viewing the site | Any modern browser |
| Rebuilding | Python 3.10+ (standard library only) |
| Browser check (optional) | `pip install -r qa/requirements.txt`, then `python3 -m playwright install chromium` |

## Editing

- **Portfolio text** (about, skills, projects, competitions, result sets): edit the files in `content/site/`, or use the editor at `/admin` once it is set up. Then rebuild.
- **Heatmap entries:** edit the files in `content/heatmap/`, or use `/admin`. Then rebuild.
- **Bulk import:** in `/admin`, click **Import JSON**, pick a collection, paste a JSON array, click **Check**, then **Commit to GitHub**. All entries go in one commit.
- **Hidden entries** are left out of the heatmap page and its source, so their names and notes are never published. Each hidden entry carries a private `redReason`; review them in `/admin` with the **Hidden only** filter button.
- **Search:** the magnifying glass at the top of `/admin` searches every collection — type a competition name instead of scrolling. Use the **Hidden only** filter to browse hidden entries alone.
- **Did not qualify:** set an entry's `status` to `not-qualified`. The build drops it from the heatmap page, so it disappears entirely.
- **Publishing:** Vercel rebuilds the site on each push to GitHub. The "Last updated" date on the page is the date of the last build.

Local rebuilds write `site/index.html`, `site/llms.txt` and `site/heatmap.html`. Do not edit those files by hand; edit the sources above instead.

See [docs/SETUP_GUIDE.md](docs/SETUP_GUIDE.md) for the full steps.

## Licence

MIT. See [LICENSE](LICENSE). Photos and written text are not covered by the MIT licence unless stated otherwise.

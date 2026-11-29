# Satyam Kumar Singh · Portfolio

A personal portfolio in an arcade-cabinet style, with a competition heatmap page.
Plain HTML, CSS and JavaScript. No framework, no npm packages, no database.

## Screenshots

**Portfolio home**

![Portfolio home](docs/screenshots/portfolio-home.png)

**Competitions page** (press `4`, or click *Competitions*). The **View as heatmap ↗** link sits on the right of the heading.

![Competitions page](docs/screenshots/portfolio-competitions.png)

**Competition heatmap** (opened from the link above). **← Back to Portfolio** returns to the site.

![Heatmap page](docs/screenshots/heatmap-page.png)

**Day detail:** click any coloured square to list that day's entries.

![Day detail](docs/screenshots/03-heatmap-day-detail.png)

## Quick start

```bash
python3 src/build.py            # builds site/index.html from src/content.js
python3 src/build_heatmap.py    # builds site/heatmap.html from content/heatmap/*.json
cd site && python3 -m http.server 8000
```

Then open <http://localhost:8000/> in your browser.

## What's where

| Path | Purpose |
| --- | --- |
| `site/` | The published website (generated). Netlify publishes this folder. |
| `site/admin/` | The Decap CMS editor (`/admin`), with `config.yml`. |
| `src/content.js` | Portfolio text and facts (about, projects, competitions, skills). |
| `src/portfolio-template.html` | Layout and styling of the portfolio page. |
| `src/build.py` | Builds the portfolio page. |
| `content/heatmap/` | One JSON file per competition entry. This is what the heatmap reads. |
| `src/build_heatmap.py` | Builds the heatmap page from `content/heatmap/`. |
| `netlify.toml` | Build and publish settings for Netlify. |
| `qa/check.py` | Optional browser check for errors and layout overflow. |
| `docs/SETUP_GUIDE.md` | Full setup, editing and publishing guide. |
| `docs/REMAINING_STEPS.md` | What is left to do, with diagrams of where to work. |

## Requirements

| For | Needs |
| --- | --- |
| Viewing the site | Any modern browser |
| Rebuilding | Python 3.10+ (standard library only) |
| Browser check (optional) | `pip install -r qa/requirements.txt`, then `python3 -m playwright install chromium` |

## Editing

- **Heatmap entries:** edit the files in `content/heatmap/`, or use the editor at `/admin` once it is set up (see the guide). Then rebuild.
- **Portfolio text:** edit `src/content.js`, then rebuild with `python3 src/build.py`.

See [docs/SETUP_GUIDE.md](docs/SETUP_GUIDE.md) for the full steps.

## Licence

MIT. See [LICENSE](LICENSE). Photos and written text are not covered by the MIT licence unless stated otherwise.

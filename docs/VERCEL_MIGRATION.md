# Migrating from Netlify to Vercel

Why: the Netlify free-tier monthly credit allowance ran out. Vercel Hobby has no
monthly deploy-credit pot — a static site with occasional rebuilds consumes
effectively nothing (the binding limits are bandwidth ~100 GB/month and function
invocations, both far beyond a personal portfolio).

Other Netlify projects (e.g. QuantStorm trainer, bankroll) are **not** touched by
this migration. Only this repository moves.

## What this commit changes

| Path | Change |
| --- | --- |
| `netlify.toml` | Removed (do the `git rm` below — a zip can't delete files). |
| `netlify/functions/` | Removed; replaced by `api/` (Vercel functions). |
| `api/auth.js`, `api/callback.js`, `api/_shared.js` | The Decap GitHub login helper, ported to Vercel's Node runtime with mocked-request tests passing (`node qa/test_login_helper.js`). |
| `vercel.json` | Build command, output folder `site`, and rewrites `/auth` and `/callback` → `/api/auth`, `/api/callback`. |
| `qa/test_login_helper.js` | Rewritten: dynamic import of the ES modules + mock `(req, res)`. |
| `src/build.py` | `SITE_URL` → `https://portfolio-sxtym.vercel.app/` (canonical, og:url, llms.txt). |
| `site/admin/config.yml` | `base_url` → `https://portfolio-sxtym.vercel.app`. |
| `docs/SETUP_GUIDE.md`, `README.md` | Publishing steps and paths updated to Vercel. |
| `site/index.html`, `site/llms.txt`, `src/content.js` | Rebuilt with the new URL. |

Nothing else changes: the heatmap, the content files, the build scripts and the
`/admin` editor all work as before.

## What you need to do (steps I cannot do for you)

**0. Apply this commit and push FIRST — then import.** If you import
`portfolio` into Vercel before pushing this, Vercel mis-detects the repo as
Python apps (it auto-detects `qa/` and the old root `requirements.txt` stub)
and forces you into a "Services" preset, which demands a services `vercel.json`
and produces a broken or failed deploy. After this commit the repo has no such
manifests, so the import screen is a plain static one.

1. **Apply this commit and remove the Netlify files** in the repo:
   ```
   git rm netlify.toml
   git rm -r netlify
   git rm requirements.txt
   ```
   (If you leave `netlify.toml` in the repo *and* keep Netlify connected, every
   push keeps building on Netlify too and eats credits — remove it or unlink
   the Netlify site.)
2. **Import the repo into Vercel:** vercel.com → Add New… → Project → import
   `satyam-kumar-singh-sys/portfolio`. The `vercel.json` in the repo drives the
   build (`framework: null` = no framework detection, output folder `site`,
   rewrites for `/auth` and `/callback`). No Services/preset prompts are needed.
   - **Project Name:** set it to `portfolio-sxtym` (this is what makes the URL
     `https://portfolio-sxtym.vercel.app`; the name `portfolio` on its own is
     almost certainly unavailable and would not match the committed references).
   - **Root Directory:** `./` (leave as-is).
   - Click **Deploy**.
   - The URL assumes the Vercel project is named such that the domain is
     `portfolio-sxtym.vercel.app` (project name `portfolio-sxtym`; adjustable
     under Project → Settings → Domains, or rename the project before first
     deploy). If Vercel assigns a different URL, tell me and I will re-cut the
     `SITE_URL`/`base_url`/OAuth references.
3. **Environment variables** in Vercel (Project → Settings → Environment Variables,
   all three environments): `GITHUB_CLIENT_ID` and `GITHUB_CLIENT_SECRET` — the
   same values you set in Netlify. Do not paste them anywhere else.
4. **GitHub OAuth App callback:** github.com → Settings → Developer settings →
   OAuth Apps → (your Portfolio CMS app) → Authorization callback URL →
   `https://portfolio-sxtym.vercel.app/callback` → Update application.
   (GitHub allows multiple callback URLs; you can keep the old one until you are
   sure the migration works.)
5. **Test the editor:** open `https://portfolio-sxtym.vercel.app/admin/`, log in
   with GitHub, press **Login**, and save a small heatmap change; confirm the
   deploy finishes and `/heatmap.html` updates.
6. **Disable the Netlify build for this repo** once Vercel works (Netlify site →
   settings, or just leave `netlify.toml` deleted as in step 1) so pushes stop
   consuming Netlify credits.
7. **After verifying**, optionally delete the old Netlify site for this repo.
   Keep it if you want a fallback URL for a few days.

## Notes

- `portfolio-sxtym.netlify.app` cannot move: it is Netlify's subdomain. The
  portfolio's public address changes to the Vercel one unless you buy a custom
  domain later (a custom domain can be pointed at Vercel at any time, and all
  references here would need a one-line edit).
- `/admin` needs steps 3–4; the static site itself (index, heatmap, llms.txt)
  works without them.
- The login helper port is verified offline (mocked GitHub). The first live
  login after migration is the real end-to-end test — if it fails, check the
  Vercel function log (**Logs → Functions**) and the OAuth callback URL.

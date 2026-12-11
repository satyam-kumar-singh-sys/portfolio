> **Historical note (Dec 2026):** this guide describes the original Netlify setup, which the project no longer uses. Publishing now runs on Vercel — see `docs/VERCEL_MIGRATION.md` and `docs/SETUP_GUIDE.md` section 5. Kept for reference.

# What's Left, and Where to Do Each Step

This page covers only what is still to do. The full reference is in [SETUP_GUIDE.md](SETUP_GUIDE.md).

## Where you work

Four places. Each step below says which one to use.

![Where you work](screenshots/steps/01-where-you-work.png)

| Place | Use it for |
| --- | --- |
| **1 · Your computer** | Text editor and terminal: edit files and rebuild. |
| **2 · GitHub.com** | The repository (code, entries) and the OAuth App for the editor login. |
| **3 · Netlify.com** | Deploying the site and reading the deploy log. |
| **4 · /admin on your site** | The Decap editor, for changing heatmap entries in forms. |

## Remaining steps at a glance

![Remaining steps](screenshots/steps/04-remaining-steps.png)

## Step 1. Replace the two placeholders (your computer)

Open `site/admin/config.yml` in a plain-text editor. Find the two lines marked **REPLACE** and change them. Keep the spaces and quotes as they are.

![Placeholders in config.yml](screenshots/steps/02-config-placeholders.png)

- `repo:` your GitHub username and repository, for example `satyam/portfolio-site`.
- `base_url:` your Netlify address. You can change it after Step 3 when you know it.

Then rebuild:

```bash
python3 src/build_heatmap.py
```

## Step 2. Create the GitHub repository and push (GitHub.com + terminal)

1. Go to github.com, click **+ → New repository**.
2. Name it `portfolio-site`, choose **Private**, and do not tick "Add a README".
3. In the project folder, run:

```bash
git init
git add .
git commit -m "Initial portfolio and heatmap"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/portfolio-site.git
git push -u origin main
```

Git asks you to sign in. Use a personal access token if GitHub asks for a password.

## Step 3. Deploy on Netlify (Netlify.com)

1. Log in to Netlify, choose **Add new site → Import an existing project**.
2. Connect GitHub and choose `portfolio-site`.
3. Leave the build settings as they are. They come from `netlify.toml`.
4. Click **Deploy**.

Check the deploy log for `built site/index.html` and `wrote site/heatmap.html`. If you see `python3: command not found`, tell me, and I will change the build.

When the deploy finishes, copy the address Netlify gives you (for example `https://something.netlify.app`). Put it in `base_url` in `config.yml` (Step 1), commit, and push.

## Step 4. Create a GitHub OAuth App (GitHub.com)

The editor logs in with GitHub. GitHub needs to know about your site first.

1. On GitHub, go to **Settings → Developer settings → OAuth Apps → New OAuth App**.
2. **Homepage URL:** your Netlify address.
3. **Authorization callback URL:** use the callback address that your OAuth helper (Step 5) shows you. If you have not chosen a helper yet, enter a placeholder and edit it later.
4. Click **Register application**. Copy the **Client ID** and generate a **Client secret**. Keep the secret private. Do not put it in any file in the repository.

## Step 5. Deploy the OAuth helper (needs your choice)

Decap cannot finish GitHub login by itself. A small server function must exchange the login code for a token. This is the one piece I have not built, because it needs a host and secrets that only you can provide.

Options, to check on the Decap docs before picking one:

- An open-source Decap OAuth proxy, deployed as a Netlify function.
- A helper service that your site calls at the path set by `auth_endpoint`.

Once it is running, set `auth_endpoint:` in `config.yml` to its path and push the change.

**Tell me which option you prefer**, or share its address, and I will set `auth_endpoint` and check the wiring.

## Step 6. Test the editor (your site at /admin)

Open `https://your-site.netlify.app/admin/`. This is the login screen you should see:

![Decap login screen](screenshots/steps/admin-before-login.png)

1. Click **Login with GitHub** and approve the app.
2. Open **Competition heatmap** and pick one entry.
3. Change a small field (for example, a note), press **Publish**.
4. Wait for Netlify to finish the new deploy, then reload `/heatmap.html` and check the change.

If the login fails, check the repository name in `config.yml`, and the callback URL in the OAuth App.

## Step 7. Later: portfolio text in the editor (me, next turn)

The portfolio text (`src/content.js`) is not in the editor yet. It will move into one file per entry, once the heatmap editor works.

## Where to go for help

- Stuck on a step? Send me a screenshot of the screen you are on, and say which step it is.
- Decap docs and the OAuth helper options change over time. Check the current docs before you start Step 5.

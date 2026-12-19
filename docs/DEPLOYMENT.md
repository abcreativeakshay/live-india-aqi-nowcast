# Frontend deployment (Vercel or Netlify)

The frontend is a static site in `frontend/` — no build step. Either
host works; config for both is committed (`vercel.json`, `netlify.toml`).

## Option A — Vercel

1. https://vercel.com → Add New → Project → import the GitHub repo
   `live-india-aqi-nowcast`.
2. Framework preset: **Other**. Root directory: repo root
   (`vercel.json` already sets the output directory to `frontend`).
3. Deploy. Every push to `main` redeploys automatically.

## Option B — Netlify

1. https://app.netlify.com → Add new site → Import an existing project
   → GitHub → `live-india-aqi-nowcast`.
2. Build command and publish directory are read from `netlify.toml`
   (publish = `frontend`).
3. Deploy. Every push to `main` redeploys automatically.

## After deploying

- Put the live URL in the README "Live demo" line and the GitHub repo
  description/website field.
- Fill `frontend/config.js` with the Firebase web config once the
  backend is deployed (docs/FIREBASE_SETUP.md), then redeploy.
- Custom domain (optional): add it in the host's domain settings.

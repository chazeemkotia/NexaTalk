# NEXA TALK Android starter

This project builds a lightweight Android APK with GitHub Actions and deploys its AI backend as a Cloudflare Worker.

## Important architecture
- `wrangler.toml` at the repository root tells Cloudflare this is a Worker script, not a static-assets-only site.
- Worker entry point: `cloudflare-worker/worker.js`
- Android app calls `https://nexatalk.chazeemkotia.workers.dev/api/chat` by default.
- Gemini API key is stored only as a Cloudflare Secret named `GEMINI_API_KEY`.

## Cloudflare Git deployment settings
Connect this GitHub repository to Workers Builds, then use:
- Root directory: `/`
- Build command: leave empty / None
- Deploy command: `npx wrangler deploy`
- Build token: leave empty unless Cloudflare explicitly requires one

The root `wrangler.toml` is essential. Do not set the root directory to `cloudflare-worker`.

After the Worker has deployed successfully, open Worker Settings -> Variables and Secrets:
- Environment: Production
- Type: Secret
- Name: `GEMINI_API_KEY`
- Value: your NEW Gemini API key
Save and deploy. Never commit the key to GitHub or share it in screenshots.

## Android APK
GitHub Actions builds a debug APK on every push to the `main` branch.
Open repository -> Actions -> latest successful workflow -> Artifacts -> `NEXA-TALK-debug-apk`.
Download and extract the artifact ZIP to get `app-debug.apk`.

## Before first APK build
`app/src/main/assets/config.js` defaults to the Worker URL above. If your Worker URL differs, edit `API_BASE_URL` to your own URL ending in `/api/chat`.

This is a starter project. Test the APK and API quota before relying on it. Gemini free-tier limits apply and are not unlimited.

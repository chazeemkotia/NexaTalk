# NEXA TALK Android — GitHub + Cloudflare Workers

A lightweight Android WebView app for the itel A49 (Android 11 Go target), with:
- Futuristic NEXA TALK interface
- AI chat and conversation history (stored locally on the device)
- New chat
- Voice input (Android speech recognizer)
- Text-to-speech replies
- Image attachment (sent to the backend as an image)

## Important: free-tier limits
The Android build and GitHub Actions workflow use free tooling. Cloudflare Workers has a free tier, but AI provider usage (for example Gemini API) may have quotas, rate limits, or paid usage depending on provider and account. This is not unlimited free AI. A public Worker URL can be used by others, so add provider-side limits and monitor usage.

## 1. Create the backend
1. Create a free Cloudflare account and open **Workers & Pages**.
2. Create a Worker named `nexa-talk-api`.
3. Replace its starter code with `cloudflare-worker/worker.js`.
4. In Worker **Settings → Variables and Secrets**, add:
   - `GEMINI_API_KEY` as a Secret (never commit this key to GitHub).
   - `GEMINI_MODEL` as a plain variable, e.g. `gemini-2.5-flash`.
5. Deploy the Worker and copy its HTTPS URL, e.g. `https://nexa-talk-api.<your-subdomain>.workers.dev`.

## 2. Configure the Android app
Open `app/src/main/assets/config.js` and replace:
`https://YOUR-WORKER-NAME.YOUR-SUBDOMAIN.workers.dev`
with your actual Worker URL (keep `/api/chat` at the end).

Commit and push the change to GitHub.

## 3. Build the APK with GitHub Actions
1. Create a GitHub repository and upload the entire contents of this folder.
2. Open the repository's **Actions** tab.
3. Run **Build NEXA TALK APK** (or push to `main`).
4. When the workflow finishes, open the workflow run → **Artifacts** → download `NEXA-TALK-debug-apk`.
5. Extract the ZIP and install `app-debug.apk` on the itel A49. If Android asks, allow installation from the browser/file manager you used.

## 4. Permissions and first run
The app asks for microphone permission only when voice input is used. It asks for image access only when you select an image. Internet access is required for AI chat.

## Security notes
- Do not put the provider API key in `config.js`, HTML, Kotlin, or GitHub.
- The Worker keeps the key server-side. The Worker includes basic CORS handling, request-size checks, and a small per-isolate rate guard, but this is not a complete anti-abuse system.
- Local chat history is stored on the phone; it is not synced between devices.
- This starter uses a debug APK workflow. Do not distribute it publicly as a production release without proper authentication, stronger abuse protection, privacy policy, and testing.
- If a provider key was previously exposed in a chat or public repo, revoke it and create a new one.

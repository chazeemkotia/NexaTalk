---
title: NEXA TALK
emoji: 🌐
colorFrom: blue
colorTo: indigo
sdk: docker
app_port: 7860
pinned: false
---

# NEXA TALK

A NEXA TALK web app with a server-side AI API proxy.

## Important: use a Docker Space, not a Static Space

The API key must remain on the server. This project reads it from the environment variable `GEMINI_API_KEY`; it is never placed in `index.html` or sent from the browser.

## Deploy

1. Create a new Hugging Face Space and select **Docker** as the SDK.
2. Upload `index.html`, `app.py`, `requirements.txt`, `Dockerfile`, and this `README.md`.
3. Open **Settings → Variables and secrets → New secret**.
4. Set the secret name to `GEMINI_API_KEY` and paste your newly created API key as its value.
5. Save the secret and restart/rebuild the Space.
6. Open the Space URL. Visit `/health` if you want to check whether the backend sees the secret. It reports only true/false, never the key.

Optional variable: `AI_MODEL` (defaults to `gemini-2.5-flash`).

## Notes

- Never paste API keys into `index.html`, public source code, screenshots, or chat messages.
- If an API key was previously exposed, revoke it and create a new one before deployment.
- Browser-based sign-up in this demo stores accounts in that browser only. It is not production-grade account authentication. Add a real authentication/database service before collecting real users' accounts or personal data.
- A backend prevents the API key from being exposed in browser source, but provider outages, quota limits, network errors, or invalid credentials can still interrupt AI responses.

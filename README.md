# MS WAVE

**Created by \\:Mrinmoy Saikia.**

MS WAVE is a browser-style, multi-source research workspace. It combines legitimate public/API providers behind one normalized search pipeline, removes duplicate URLs, ranks results with an internal relevance score, exposes provider status, and optionally sends retrieved results to a server-side AI provider for grounded summaries.

## Architecture

- `frontend/` — React + TypeScript + Vite PWA
- `backend/` — FastAPI API and provider adapters
- `api/index.py` — Vercel Python entrypoint
- `backend/app/providers/` — isolated provider integrations
- `backend/app/search/` — concurrent retrieval, deduplication and ranking

## Authentication

Production authentication uses an Argon2 password hash, HTTP-only SameSite cookie sessions, session expiry and login rate limiting. The supplied login credentials are **not stored in source code as plaintext**. Generate the password hash with:

```bash
python -c "from argon2 import PasswordHasher; print(PasswordHasher().hash('YOUR_PASSWORD'))"
```

Put the resulting value in `MS_WAVE_PASSWORD_HASH` and keep `.env` out of Git.

## Provider configuration

Free/public providers work without most API keys: Wikipedia, OpenAlex, arXiv, OpenStreetMap/Nominatim, Open-Meteo, Frankfurter, CoinGecko, Open Library, MusicBrainz, Internet Archive and GDELT. SearXNG, Brave and YouTube are optional keyed/configured integrations. NASA image search uses the public NASA Images API and does not require the NASA REST key for that endpoint.

Provider status is exposed without revealing credentials.

## Security notes

The browser-style URL field is a navigation affordance only. MS WAVE does **not** implement an unrestricted server-side URL fetch/proxy, which prevents the application from becoming a general SSRF service. Search providers are explicit adapters; arbitrary URLs are never passed to a backend fetch route.

For horizontally scaled production deployment, replace the in-memory session/history/bookmark stores with a persistent session/data store (for example Redis/Postgres). The current Vercel package intentionally keeps those stores isolated so that persistence can be added without changing the UI or provider contracts.

## Deployment

The repository contains `vercel.json` and a Vercel-compatible Python entrypoint. A real deployment still requires a connected Vercel/Git provider and production environment variables. Do not claim a public URL until the deployed HTTPS URL has been independently tested.

## Supplied source review

The six supplied ZIPs were inspected for directory structure, documentation, manifests, dependencies, licenses, deployment configuration, authentication, API usage, media/browser functionality, and obvious secret-risk files before the architecture was rebuilt. See `THIRD_PARTY_NOTICES.md` for reuse/licensing decisions.

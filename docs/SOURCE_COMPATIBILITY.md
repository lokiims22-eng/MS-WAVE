# Supplied-source compatibility report

Reviewed before integration. The final application uses the supplied repositories as references and selectively reuses concepts rather than blindly merging incompatible projects.

| Supplied ZIP | Findings | Decision |
|---|---|---|
| `Ms_Wave_Vercel.zip` | Existing React/Vite + FastAPI skeleton with auth, SearXNG, Wikipedia, arXiv, OpenAlex, OSM and YouTube adapters. It had a useful deployment shape but was too small for the requested product and had identity/default mismatches. | Rebuilt and expanded in place; retained the Vercel/FastAPI/React architecture. |
| `browser-use-main.zip` | Large Python browser automation framework, MIT licensed. Strong browser/LLM automation capabilities, but adding a general browser automation engine would materially increase attack surface and dependency size. | Reference only. MS WAVE implements a browser-style UI and safe navigation affordance, not a server-side unrestricted browser/URL proxy. |
| `api-samples-master.zip` | Official Google/YouTube API examples across multiple languages; sample source contains Apache 2.0 notices. | Reference only for legitimate YouTube Data API request shapes. No sample code is copied into the final app. |
| `public-apis-master (1).zip` | The supplied archive contains the validation/contribution tooling and license, but not the large catalog README. The public catalog was therefore checked separately as requested. | Discovery/reference source only. Provider integrations are implemented against the providers' actual endpoints and docs. |
| `infinite-image-browsing-main.zip` | MIT-licensed FastAPI/Vue/Tauri application with image browsing, media metadata, caching, plugins and AI-related features. It is primarily a local image/file manager rather than a web metasearch service. | Reference only. MS WAVE keeps image/media search focused on public web/API results. |
| `youtubuddy-main.zip` | GPLv3 desktop Bash/YAD/youtube-dl utility. Useful UX ideas around search/playback/watchlists, but GPLv3 is incompatible with blindly embedding its source into this project. | No GPL source copied. Only high-level product ideas informed the media UX. |

## Security decisions

- No CAPTCHA/anti-bot bypassing, paywall circumvention or protected scraping.
- No unrestricted server-side URL fetch endpoint.
- API keys remain server-side.
- Login uses Argon2 password verification and HTTP-only session cookies.
- Provider failures are isolated with timeouts and `asyncio.gather` so one provider does not fail the complete search.
- Result URLs are normalized and duplicates are collapsed while preserving the provider provenance list.

## Free API catalog verification

The supplied prompt required `free-apis.github.io` as a discovery source. Its public site describes itself as a collection of free APIs derived from Public APIs, with browsing by category and API metadata. The live catalog was checked during this build. Specific production integrations are still based on each provider's own endpoint/documentation rather than assuming the catalog itself is an API.

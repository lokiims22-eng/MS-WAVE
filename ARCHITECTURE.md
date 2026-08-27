# MS WAVE architecture

`Browser/PWA -> React UI -> FastAPI -> provider adapters -> public/official APIs`

The search pipeline is:

1. Validate query/category and authenticate.
2. Select providers matching the requested category.
3. Run providers concurrently with per-provider timeouts.
4. Normalize provider responses to `SearchResult`.
5. Normalize URLs and deduplicate overlapping results.
6. Calculate the internal MS WAVE relevance score.
7. Return results plus transparent provider health/status.
8. Optionally pass the retrieved result set to the configured AI provider.

The provider interface is intentionally small so new APIs can be added without changing the UI.

# Security

- Passwords are Argon2-hashed; plaintext credentials are not stored in source.
- Sessions use random, HTTP-only, SameSite cookies with expiry.
- Production requires a 32+ character session secret and secure cookies.
- Login attempts are rate-limited.
- API credentials are server-side environment variables.
- Responses include CSP, frame, MIME-sniffing and referrer-policy headers.
- Search query length is bounded.
- No server endpoint accepts an arbitrary URL for fetching. This prevents the search backend from becoming an SSRF proxy.
- Provider requests have timeouts and failures are isolated.
- Important user data stores are currently in-memory and therefore should be moved to a persistent shared store for a horizontally scaled deployment.

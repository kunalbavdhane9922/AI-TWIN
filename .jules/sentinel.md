## 2024-05-26 - Information Leakage and Hardcoded Secret Fixes
**Vulnerability:**
1. Hardcoded database connection string `DATABASE_URL` in `database/config.py` as default fallback.
2. Exception details and stack traces being leaked in HTTP 500 error responses in `api/events.py` and `api/recommendations.py`.

**Learning:**
1. Hardcoding default connection strings that might include secrets or fallback to local environments can lead to security bypasses or unintended data exposure if the application defaults run in untrusted environments.
2. Catching broad exceptions (`Exception as e`) and dumping `str(e)` to client responses exposes internal architecture, database errors, and potentially sensitive stack trace data which an attacker can use for reconnaissance.

**Prevention:**
1. Enforce strict configuration by raising errors (e.g., `ValueError`) when required environment variables (like `DATABASE_URL`) are missing. Do not provide unauthenticated or "dev" defaults in application code.
2. Log actual exceptions (`logger.error(..., exc_info=True)`) for internal debugging while returning sanitized, generic messages (`"An internal error occurred"`) to the client using `HTTPException`.

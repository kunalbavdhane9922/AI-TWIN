## 2024-05-18 - [Critical] Hardcoded Database Credentials in Connection String
**Vulnerability:** A hardcoded connection string `postgresql://postgres:postgres@localhost:5432/ai_twin` was present in `database/config.py` as a fallback when `DATABASE_URL` was not set.
**Learning:** Even default/local credentials shouldn't be hardcoded as fallbacks, since they represent a pattern where missing configuration silently falls back to an insecure state. It's better to explicitly fail early when critical configuration is missing.
**Prevention:** Enforce required environment variables (like `DATABASE_URL`) without providing hardcoded default fallback values. Use explicit checks and raise errors (e.g. `ValueError`) when configuration is absent.

## 2024-05-18 - [Medium] Error Detail Leakage in API Responses
**Vulnerability:** The API endpoints (`/events/log` and `/recommendations`) were returning detailed exception strings directly to the client in HTTP 500 responses.
**Learning:** Returning exception details (e.g. `str(e)`) to the client can expose sensitive internal architecture, database schema, or state information.
**Prevention:** Catch exceptions securely, log them internally using a proper logger (with `exc_info=True` to retain the stack trace internally), and return generic user-friendly error messages (e.g. "An internal server error occurred") to the client.

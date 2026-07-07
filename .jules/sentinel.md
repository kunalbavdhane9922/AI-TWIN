## 2024-05-15 - [CRITICAL] Prevent Hardcoded Secrets and Information Leakage

**Vulnerability:** Default database credentials were hardcoded in `database/config.py`. Exception handlers in API endpoints (`api/events.py`, `api/recommendations.py`) leaked internal error details to the client through HTTP 500 responses.

**Learning:** Relying on default connection strings provides a false sense of security and risks deploying development credentials into production. Returning raw exception strings directly to API clients can expose internal system state, database queries, or stack traces, increasing the risk of reconnaissance by malicious actors.

**Prevention:** Enforce fail-secure defaults by removing default values from `os.getenv` for secrets like `DATABASE_URL` and explicitly raising a `ValueError` if the variable is not set. Use structured logging (`logging.error(..., exc_info=True)`) to capture detailed internal exceptions securely, and return a sanitized, generic error message in `HTTPException` responses.

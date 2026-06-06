## 2024-03-24 - [CRITICAL] Hardcoded Database Credentials
**Vulnerability:** The PostgreSQL database connection string, including credentials (`postgresql://postgres:postgres@localhost:5432/ai_twin`), was hardcoded as a fallback in `database/config.py`.
**Learning:** Hardcoding credentials, even as local development fallbacks, risks accidental commits of production secrets or unauthorized access if the codebase is exposed. Defaulting to insecure configurations in code should be avoided.
**Prevention:** Removed the hardcoded connection string and strictly required the `DATABASE_URL` environment variable to be set, raising a clear exception if it's missing to fail fast and securely.

## 2024-03-24 - [HIGH] API Information Leakage via Error Messages
**Vulnerability:** Global exception handlers in API endpoints (`api/events.py` and `api/recommendations.py`) were catching generic exceptions and returning the raw error string `str(e)` directly to the client in a 500 HTTP response.
**Learning:** Returning raw exception strings can leak sensitive internal implementation details, such as file paths, database queries, or server environment configurations, to potentially malicious actors.
**Prevention:** Updated the exception handlers to use Python's `logging` module to log the detailed error internally (`logger.error(..., exc_info=True)`) and modified the `HTTPException` detail to return a generic "Internal server error" message to the client.
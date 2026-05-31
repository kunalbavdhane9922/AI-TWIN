## 2024-05-31 - Hardcoded Database Credentials in Code
**Vulnerability:** A fallback connection string containing `postgres:postgres` was hardcoded in `database/config.py` in the case where the `DATABASE_URL` environment variable was missing.
**Learning:** Default credentials for local development in production code bases are a critical risk because they might accidentally be pushed or used if environment configuration fails.
**Prevention:** Environment variables containing sensitive connection details should be required via raising an error (`ValueError`) upon initialization instead of silently falling back to insecure defaults.

## 2024-05-31 - Information Leakage via HTTP Exceptions
**Vulnerability:** API endpoints (`api/events.py` and `api/recommendations.py`) exposed raw exception messages, including Python traceback data if triggered, back to the user in HTTP 500 responses.
**Learning:** Returning `str(e)` in an exception handler creates an information disclosure vulnerability that reveals server-side internals, path info, or database schema details to potential attackers.
**Prevention:** Use a secure pattern using `logger.error` to save exception tracebacks on the server while returning static, generic error messages to clients (e.g. "An internal server error occurred").
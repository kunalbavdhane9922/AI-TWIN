## 2024-05-15 - [CRITICAL] Prevent Hardcoded Database Credentials and Data Leakage

**Vulnerability:**
1. The database connection URL had a hardcoded default string in `database/config.py`, making it possible for local credentials to slip into production if environment variables were missing.
2. The exception handling in `api/events.py` and `api/recommendations.py` returned raw error messages (`str(e)`) to the client, leading to a potential information leakage of stack traces and internal errors.

**Learning:**
1. Hardcoded default connection strings can easily bypass secure production configurations if `DATABASE_URL` is omitted, defaulting to a potentially insecure setup.
2. Relying on generic `Exception` catches and concatenating the stringified exception directly into public HTTP responses is an anti-pattern that exposes internals.

**Prevention:**
1. Always omit fallback connection strings for critical secrets. Instead, raise a descriptive configuration error (`ValueError`) immediately when required environment variables are absent.
2. Ensure internal errors are logged using server-side logging (e.g., `logger.error(..., exc_info=True)`) and only generic, safe messages are returned to users.

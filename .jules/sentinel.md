## 2024-06-28 - [CRITICAL] Fix hardcoded secrets and exception leakage

**Vulnerability:**
1. `database/config.py` contained a hardcoded fallback database connection string in code, violating the rule against storing credentials in source control.
2. `api/events.py` and `api/recommendations.py` returned raw exception strings (`str(e)`) in `HTTPException` responses, leaking potentially sensitive internal server details or stack traces to API clients.

**Learning:**
1. Relying on default connection strings for local development is dangerous because they can easily end up in production if the environment variable fails to load.
2. Blanket `except Exception as e` blocks that reflect the error back to the user are common anti-patterns for APIs because they expose backend implementation details and schema information that could be exploited by an attacker.

**Prevention:**
1. Fail securely. If a required credential like `DATABASE_URL` is missing, the application should throw a fatal error (like `ValueError`) on startup rather than falling back to an insecure default.
2. Use internal logging (e.g., `logging.error(..., exc_info=True)`) for debugging, but always return generic, opaque error messages (e.g., "An internal server error occurred") to clients.

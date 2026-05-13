## 2024-05-13 - Hardcoded Database Credentials
**Vulnerability:** A fallback PostgreSQL connection string (`postgresql://postgres:postgres@localhost:5432/ai_twin`) was hardcoded as a default for the `DATABASE_URL` environment variable.
**Learning:** Hardcoded default credentials, even for local development, pose a risk if the code is executed in an unconfigured environment, potentially connecting to an unintended or unsecured database, or exposing standard default credential patterns.
**Prevention:** Strictly enforce that the `DATABASE_URL` environment variable must be set. Fail early and explicitly if it is missing, rather than relying on an insecure fallback.

## 2024-05-13 - Exception Detail Leakage in API Responses
**Vulnerability:** Broad exception handlers in API endpoints (`api/events.py` and `api/recommendations.py`) caught all exceptions and returned the raw error string (`str(e)`) to the client via a 500 `HTTPException`.
**Learning:** Returning unhandled exception details directly to API consumers can leak sensitive internal system information, such as database schemas, library versions, or file paths, providing potential attack vectors.
**Prevention:** Catch exceptions, log their full details and stack traces internally using standard logging (`logging` or `sys.stderr`), and return a generic, static error message to the client indicating an internal server error.

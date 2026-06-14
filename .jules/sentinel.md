## 2024-06-14 - Information Leakage in API Endpoints
**Vulnerability:** API endpoints (`api/events.py` and `api/recommendations.py`) were exposing sensitive internal information and potential stack traces by directly including `str(e)` in `HTTPException` responses when unhandled exceptions occurred.
**Learning:** There was a recurring pattern of not properly sanitizing error responses in exception handlers across the codebase, which could leak internal implementation details to external clients.
**Prevention:** Always catch exceptions securely. Log the detailed errors internally (e.g., using a proper logging mechanism with `exc_info=True`) and return generic error messages to the client via `HTTPException` to prevent sensitive data leakage.

## 2024-06-14 - Hardcoded Database Credentials
**Vulnerability:** The database configuration (`database/config.py`) had a hardcoded PostgreSQL connection string containing default credentials (`postgresql://postgres:postgres@localhost:5432/ai_twin`) as a fallback for the `DATABASE_URL` environment variable.
**Learning:** Hardcoding credentials, even defaults for local development, in the source code risks accidental exposure if the code is pushed to a public repository or shared insecurely.
**Prevention:** Database configuration must strictly read from environment variables (like `DATABASE_URL`). If the required environment variable is not set, the application should fail fast (e.g., raise a `ValueError`) rather than falling back to hardcoded secrets.

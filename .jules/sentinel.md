## 2024-05-24 - [CRITICAL] Hardcoded Secrets in Configuration
**Vulnerability:** The PostgreSQL database connection string, including credentials, was hardcoded as a fallback in `database/config.py`.
**Learning:** Hardcoded fallbacks in configuration files are a common source of accidental secret exposure, especially when developers rely on defaults during local testing and inadvertently commit them.
**Prevention:** Strictly enforce that sensitive configuration values must be loaded from environment variables and raise an explicit error (e.g., `ValueError`) if they are missing. Never provide fallback credentials in source code.

## 2024-05-24 - [CRITICAL] Information Leakage in API Error Handling
**Vulnerability:** API endpoints (`api/events.py` and `api/recommendations.py`) exposed internal stack traces and detailed error messages via `str(e)` in HTTP 500 responses.
**Learning:** Exposing detailed exception messages to clients can leak sensitive internal architecture, database schema, or state details, aiding attackers in further exploitation.
**Prevention:** Implement a standard pattern of logging detailed exceptions internally (using standard logging with `exc_info=True`) while returning generic, opaque error messages (e.g., "An internal server error occurred") to clients.

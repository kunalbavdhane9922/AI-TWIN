## 2024-05-15 - [CRITICAL/MEDIUM] Fix Hardcoded Database Credentials and API Information Leakage
**Vulnerability:**
1. Database connection string with username/password was hardcoded as a fallback in `database/config.py`.
2. Unhandled exceptions in `api/events.py` and `api/recommendations.py` exposed full internal error details (`str(e)`) to API clients via `HTTPException`.

**Learning:**
1. The app incorrectly prioritized convenience (fallback credentials for local dev) over security.
2. Error handling allowed `str(e)` leakage. In APIs, we must follow "Fail securely" and use internal logging combined with generic client messages to prevent revealing database architectures or tracebacks.

**Prevention:**
1. Enforce a fail-secure configuration by strictly sourcing credentials from environment variables and raising errors during startup (e.g., `ValueError`) if absent.
2. Standardize API error blocks to capture and log internally using `logging.error("...", exc_info=True)` while only returning generic `detail` messages to clients.

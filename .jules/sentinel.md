## 2024-05-15 - [CRITICAL] Fix hardcoded database credentials and error information leakage
**Vulnerability:**
1. Hardcoded database connection strings, including passwords, in configuration (`database/config.py`).
2. Error handling exposed exception messages/internal state to clients in API responses (`api/events.py`, `api/recommendations.py`).
**Learning:**
Hardcoded default credentials in fallback connections pose critical risks for unauthenticated database access. Detailed error messages returned as API responses can leak internal paths or state.
**Prevention:**
1. Enforce the mandatory use of environment variables (like `DATABASE_URL`) without providing functional fallbacks in the code.
2. Ensure generic API response messages are sent to clients on failures while logging the detailed exception traces (`exc_info=True`) internally for debugging.

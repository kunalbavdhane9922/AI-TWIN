
## 2026-06-09 - [Fix Hardcoded DB Credentials and Exception Information Leakage]
**Vulnerability:** A hardcoded default database connection string `postgresql://postgres:postgres@localhost:5432/ai_twin` was used as a fallback in `database/config.py`. Exception handlers in API endpoints (`api/events.py`, `api/recommendations.py`) leaked internal exception details to the client via HTTP 500 responses (`detail=f"... {str(e)}"`).
**Learning:** Hardcoding connection strings, even as local defaults, poses a risk if accidentally deployed, and leaking stack traces or internal errors provides potential attackers with insights into the system's architecture or current state.
**Prevention:** Strictly enforce environment variables for critical secrets (e.g., raise `ValueError` if `DATABASE_URL` is missing). Always log internal errors securely using `logger.error("...", exc_info=True)` while returning a generic message to the client.

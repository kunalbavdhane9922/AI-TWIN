
## 2024-06-25 - Fix hardcoded secrets and exception leakage
**Vulnerability:** The `database/config.py` contained hardcoded, fallback Postgres credentials, and both `api/events.py` and `api/recommendations.py` exposed sensitive exception details to API clients via generic HTTP 500 exceptions containing the `str(e)` output of caught errors.
**Learning:** Returning exception details to API clients can expose internal system states and structures (like DB queries), increasing vulnerability footprint. Developers sometimes include fallback secrets for "developer convenience".
**Prevention:** Rely entirely on environment variables to set up connections, implementing fail-secure checks if expected values are missing. Log detailed exceptions internally and return generic errors to clients.

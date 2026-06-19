## 2024-06-19 - [CRITICAL] Hardcoded database credential and Exception Leakage

**Vulnerability:** Hardcoded fallback database connection string in `database/config.py` and exception detail leakage via string interpolation in API endpoints (`api/events.py` and `api/recommendations.py`).

**Learning:** Fallback development configurations containing credentials can accidentally end up in production environments if environment variables are unset. Broad exception handling exposing internal python exception details (`str(e)`) exposes application internals.

**Prevention:** Employ a strict "fail-secure" mechanism where applications refuse to start if sensitive configurations are missing, and rigorously sanitize all API error responses by logging actual exceptions internally and returning generic error details.

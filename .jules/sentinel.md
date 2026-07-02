
## 2024-05-15 - [Critical] Fix hardcoded secrets and exception leakage
**Vulnerability:** Found hardcoded fallback database credentials in `database/config.py` which could lead to unauthorized access if default local credentials differ, and generic exceptions exposing internal application details via FastAPI HTTP responses.
**Learning:** Default configuration fallbacks can inadvertently bypass environment security layers, and exposing `str(e)` in HTTP endpoints directly leaks stack traces/internal workings to end users.
**Prevention:** Always enforce a fail-secure approach requiring critical credentials via environment variables (e.g. raising `ValueError` if absent) and use internal logging (`logging.error(..., exc_info=True)`) combined with generic client-facing HTTP exceptions.

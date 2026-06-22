## 2024-05-28 - [Critical] Hardcoded Database Credentials and Information Leakage

**Vulnerability:**
1. The `database/config.py` file contained a hardcoded fallback database connection string `postgresql://postgres:postgres@localhost:5432/ai_twin` which could inadvertently connect to insecure environments or leak structural information.
2. The `api/events.py` and `api/recommendations.py` endpoints were leaking internal stack traces and exception details (`str(e)`) to the client via `HTTPException` responses on generic server errors.

**Learning:**
1. Relying on default connection strings in the code for developer convenience can lead to insecure production deployments and violating the fail-secure principle.
2. While `HTTPException` allows customized detail messages, it's easy to accidentally expose internal application logic or database failures if catching generic `Exception as e`.

**Prevention:**
1. Always strictly require `DATABASE_URL` via environment variables and raise a `ValueError` if absent to fail securely.
2. Implement secure error handling patterns where detailed errors are logged server-side (`logging.error(..., exc_info=True)`) and generic, sanitized messages are returned to the client.

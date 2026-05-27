## 2026-05-27 - Information Leakage & Hardcoded Secrets

**Vulnerability:**
1. Database configuration included a hardcoded fallback connection string with default credentials for the `DATABASE_URL`.
2. API exception handlers were returning the raw `str(e)` of internal errors to the client, exposing system and stack trace details in 500 errors.

**Learning:**
1. Default fallback credentials in connection initialization can inadvertently be used in production or higher environments if the env var isn't configured, leading to unsecured databases.
2. Generic Exception blocks mapping directly to API detail responses constitute an information leakage risk because Python exceptions can contain sensitive backend structure, paths, and logic info.

**Prevention:**
1. Enforce strict checks for required connection string environment variables using `if not os.getenv("DB_VAR"): raise ValueError(...)` and fail fast, rather than silently falling back.
2. Use Python's `logging` module to log exact error details using `exc_info=True` internally, and map any unhandled exception to a static, generic HTTP detail message (e.g. "An unexpected error occurred.") before returning to the client.

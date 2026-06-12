## 2024-06-12 - Hardcoded Credentials & Exception Leakage
**Vulnerability:** Hardcoded database credentials in default connection strings and generic exception handlers leaking `str(e)` traces to API clients.
**Learning:** Default configurations can accidentally commit secrets if not strictly dependent on environment variables. Exception handling must strictly delineate internal logging from client-facing error messages to avoid leaking sensitive stack traces or internal errors.
**Prevention:** Always use environment variables for secrets/configurations and raise `ValueError` on missing critical env vars. Always use `logger.error(..., exc_info=True)` for internal logs and return generic `HTTPException` details to clients.

## 2026-06-02 - [CRITICAL] Fix hardcoded database credentials
**Vulnerability:** The database configuration (`database/config.py`) had a hardcoded default PostgreSQL connection string that included a plaintext password (`postgres:postgres`), exposing it in the repository.
**Learning:** Default connections for local development must never include credentials or remain in codebase. Applications should refuse to start (fail securely) without explicitly provided credentials.
**Prevention:** Remove fallback default credentials in config files. Use environment variables strictly. Add validation to enforce required configuration (e.g., raise `ValueError` on missing `DATABASE_URL`).

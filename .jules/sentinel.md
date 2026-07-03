## 2024-07-03 - [CRITICAL] Removed hardcoded database credentials
**Vulnerability:** Hardcoded PostgreSQL credentials in `database/config.py`.
**Learning:** Fallback connection strings in database configurations can inadvertently expose credentials. Fail-secure design is necessary.
**Prevention:** Use environment variables for all sensitive configuration and fail fast/securely if they are absent.

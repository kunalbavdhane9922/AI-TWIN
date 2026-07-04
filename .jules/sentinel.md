
## 2024-05-18 - Remove Hardcoded Database Credentials and Fail Securely
**Vulnerability:** The `database/config.py` module had hardcoded default database credentials (`postgresql://postgres:postgres@localhost:5432/ai_twin`) as a fallback if the `DATABASE_URL` environment variable was not set.
**Learning:** Hardcoded default credentials pose a significant security risk, especially if the code is deployed in an environment where the environment variable might be accidentally omitted, resulting in connection attempts with default administrative credentials.
**Prevention:** Always enforce a fail-secure approach for critical secrets like database URLs. Read strictly from environment variables and raise an exception (e.g., `ValueError`) immediately if the variable is absent, halting application startup rather than falling back to an insecure default.

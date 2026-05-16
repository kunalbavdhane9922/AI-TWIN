## 2024-05-16 - Hardcoded Database Credentials in Config
**Vulnerability:** A fallback default database connection string with hardcoded credentials `postgresql://postgres:postgres@localhost:5432/ai_twin` was present in `database/config.py`.
**Learning:** Hardcoded credentials even for development environments can accidentally be committed and provide unauthorized access if deployed or used in staging setups. Relying on default fallbacks undermines the requirement for explicit environment configurations.
**Prevention:** Mandate that configuration variables like database credentials strictly rely on environment variables. In case an essential environment variable is missing, the application should fail fast (e.g., raise a `ValueError`) instead of providing default insecure credentials.

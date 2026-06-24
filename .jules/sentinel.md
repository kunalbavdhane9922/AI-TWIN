
## 2024-05-18 - [Fail-Secure Database Configuration Pattern]
**Vulnerability:** Hardcoded fallback database connection strings (`DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://...")`) in `database/config.py`.
**Learning:** Default fallback connection strings present a critical risk. If the production environment variable is omitted or misspelled during deployment, the application might silently connect to a default, potentially exposing an insecure local database to the internet or failing in unpredictable ways without explicitly alerting operators.
**Prevention:** Implement a fail-secure approach for all critical configurations. Use `os.getenv("DATABASE_URL")` without a fallback, and immediately `raise ValueError` if the variable is not set during application startup. This enforces that database credentials are intentionally configured via secure environment variables.

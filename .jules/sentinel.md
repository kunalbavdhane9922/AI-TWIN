## 2024-06-01 - [CRITICAL] Fix hardcoded database credentials
**Vulnerability:** Hardcoded fallback database connection string (`postgresql://postgres:postgres@localhost:5432/ai_twin`) found in `database/config.py`.
**Learning:** Defaulting to a hardcoded local connection string for development poses a significant risk if the code is deployed without properly setting environment variables, potentially leading to unauthorized access or connection to an incorrect database instance.
**Prevention:** Strictly enforce the use of environment variables for database configurations. Raise an explicit error (`ValueError`) if the required configuration (`DATABASE_URL`) is not provided, preventing the application from starting in an insecure or unintended state.

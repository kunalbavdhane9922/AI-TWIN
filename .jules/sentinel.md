## 2024-06-26 - [CRITICAL] Prevent Hardcoded Database Credentials

**Vulnerability:** The `DATABASE_URL` in `database/config.py` contained hardcoded default connection strings (`postgresql://postgres:postgres@localhost:5432/ai_twin`), which could inadvertently leak credentials to production if environment variables are unset.
**Learning:** Default fallback strings for sensitive configurations (like database URLs) can easily slip into production environments if deployment configurations are missed, leading to critical credential exposure.
**Prevention:** Enforce a fail-secure approach. Do not provide default values for sensitive configurations. Instead, explicitly raise an error (e.g., `ValueError`) during initialization if required environment variables are missing, ensuring the application fails fast rather than silently using unsafe defaults.

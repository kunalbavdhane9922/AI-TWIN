## 2024-05-15 - Hardcoded Database Credentials

**Vulnerability:** The application was falling back to a hardcoded database connection string (`postgresql://postgres:postgres@localhost:5432/ai_twin`) containing plaintext credentials if the `DATABASE_URL` environment variable was not set.

**Learning:** Having fallback connection strings with default credentials in code can lead to those credentials being used in production if configuration fails or is omitted. It's an anti-pattern that violates "secure by default".

**Prevention:** Always enforce the use of environment variables for secrets and connection strings. If a required secret is missing at runtime, the application should fail to start with a clear error message (e.g., `ValueError`) rather than falling back to an insecure default.

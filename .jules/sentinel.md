## 2026-06-15 - [Remove Hardcoded DB Credentials]
**Vulnerability:** A hardcoded database connection string (`postgresql://postgres:postgres@localhost:5432/ai_twin`) was found as a fallback in `database/config.py`.
**Learning:** Default fallback credentials present a high risk of being deployed into environments or exposing local development structures, creating a direct critical vulnerability.
**Prevention:** Always require external environment variables for sensitive connection strings and raise explicit errors (e.g., `ValueError`) when they are missing.

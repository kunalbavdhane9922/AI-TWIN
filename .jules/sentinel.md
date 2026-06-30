## 2024-06-30 - Fix hardcoded local database credentials

**Vulnerability:** A hardcoded PostgreSQL connection string was present in `database/config.py` as a fallback value for local development, which is a critical security vulnerability and violates the policy of not committing secrets in code.
**Learning:** Default connections or local dev connection strings can accidentally be committed, posing a security risk or being mistaken as hardcoded secrets by static analyzers.
**Prevention:** Remove fallback default connection strings from codebase configurations; force applications to fail securely if configuration variables are missing using `raise ValueError` or similar mechanisms.

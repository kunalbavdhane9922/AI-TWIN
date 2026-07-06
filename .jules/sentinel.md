## 2024-07-06 - Fail-Secure Database Configuration
**Vulnerability:** Hardcoded fallback database connection strings (including credentials like postgres:postgres) left in configuration files intended for development.
**Learning:** Default parameter fallbacks for sensitive environment variables can easily leak credentials or misdirect application environments when moved across systems. Relying on default fallbacks ignores the fail-secure principle.
**Prevention:** Always use strict checks for required configuration options (e.g. `raise ValueError` if an environment variable like `DATABASE_URL` is missing), completely avoiding hardcoded fallback connection strings in code.

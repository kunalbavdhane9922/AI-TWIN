
## 2024-05-18 - Remove Hardcoded Database Credentials
**Vulnerability:** `DATABASE_URL` default connection string containing hardcoded `postgres:postgres` credentials existed in `database/config.py`.
**Learning:** Developer convenience default fallbacks can expose sensitive information or permit untrusted connections if deployed to production without configuration.
**Prevention:** Enforce environment variables explicitly using `os.getenv()` and raise errors (`ValueError`) immediately if they are unset instead of providing fallback values.

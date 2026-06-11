## 2024-06-11 - Hardcoded Database Credentials
**Vulnerability:** Default database connection strings with credentials (`postgresql://postgres:postgres@localhost...`) were hardcoded in `database/config.py`.
**Learning:** It's a common pattern to include default connection strings for "local dev" convenience, but this can lead to accidental exposure if the code is deployed or shared without environment variables being set properly.
**Prevention:** Always enforce that sensitive configuration like `DATABASE_URL` is provided via environment variables, even for local development. Use `os.getenv()` without fallbacks or raise an explicit error if the variable is missing.

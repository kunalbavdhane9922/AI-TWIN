## 2024-05-10 - [CRITICAL] Fix hardcoded database credentials
**Vulnerability:** A hardcoded PostgreSQL connection string containing default database credentials (`postgres:postgres`) was found in `database/config.py` as a fallback for the `DATABASE_URL` environment variable.
**Learning:** Hardcoded credentials even as fallbacks for local dev are dangerous as they might accidentally be deployed to production, exposing the database to unauthorized access.
**Prevention:** Database credentials should exclusively be loaded from environment variables or secure secret managers. The application should immediately fail or raise an error upon startup if the required connection string is missing, rather than attempting to guess a default.

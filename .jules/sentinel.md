## 2024-05-15 - [Hardcoded Secret and Information Leakage]
**Vulnerability:**
1. Hardcoded database credentials (PostgreSQL connection string) present as a fallback in `database/config.py`.
2. Detailed error messages/stack traces exposed to the client in HTTP responses in `api/events.py` and `api/recommendations.py`.
**Learning:**
1. Default fallbacks for environment variables should not contain sensitive data like credentials, especially in a production-oriented app.
2. Direct propagation of exception details in `HTTPException` can inadvertently expose internal architecture or system details to end users.
**Prevention:**
1. `DATABASE_URL` must be strictly required from the environment without default fallback credentials.
2. Error details should be logged internally (e.g., using `sys.stderr` or logging module), and clients should receive generic error messages like "Internal Server Error" for unhandled exceptions.

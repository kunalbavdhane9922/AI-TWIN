## 2024-05-09 - [Preventing Hardcoded Database Credentials]
**Vulnerability:** Found hardcoded fallback database credentials (`postgresql://postgres:postgres@localhost:5432/ai_twin`) in `database/config.py` using `os.getenv("DATABASE_URL", default_value)`.
**Learning:** Default fallback values in configuration files can inadvertently expose sensitive connection strings, especially in production environments if environment variables fail to load.
**Prevention:** Strictly rely on environment variables for sensitive configurations and raise errors if they are not set.

## 2024-05-09 - [Preventing Information Leakage in API Exceptions]
**Vulnerability:** FastAPI exceptions in `api/events.py` and `api/recommendations.py` were leaking exact exception strings (`str(e)`) to the client upon `500 INTERNAL SERVER ERROR`.
**Learning:** Including raw exception messages in HTTP responses exposes internal system details and potential stack trace information, which can be leveraged by attackers.
**Prevention:** Always log detailed exception strings internally (e.g., to `sys.stderr`) and return generic error messages to the client.

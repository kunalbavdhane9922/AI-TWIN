## 2024-06-04 - [CRITICAL] Prevent Hardcoded Database Credentials and Fallback

**Vulnerability:** A hardcoded PostgreSQL connection string containing credentials (`postgresql://postgres:postgres@localhost:5432/ai_twin`) was used as a fallback default when the `DATABASE_URL` environment variable was missing in `database/config.py`.

**Learning:** Providing fallback credentials for easy local development risks exposing sensitive data or connecting to untrusted default sources in different environments. It acts as an unsecured default if the environment configuration is skipped.

**Prevention:** Never provide fallback hardcoded secrets. Instead, enforce the required environment variable by raising a clear initialization error (e.g., `ValueError`) if `DATABASE_URL` is missing.

## 2024-06-04 - [MEDIUM] Insecure Exception Handling Leaking Internal Application Details

**Vulnerability:** API endpoints (`api/events.py` and `api/recommendations.py`) caught generic exceptions (`except Exception as e:`) and directly returned the string representation of the exception (`str(e)`) to the client via `HTTPException`.

**Learning:** Returning raw exception messages to the client can inadvertently expose sensitive internal details, such as SQL syntax errors, file paths, or internal component names.

**Prevention:** Use standard logging libraries to capture detailed internal error messages (`logging.error("...", exc_info=True)`) and return only generic, uninformative messages (e.g., "An internal server error occurred.") to the client.

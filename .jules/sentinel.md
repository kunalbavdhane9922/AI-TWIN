## 2024-05-15 - [CRITICAL] Hardcoded Database Credentials
**Vulnerability:** A fallback connection string containing a hardcoded username and password (`postgresql://postgres:postgres@localhost:5432/ai_twin`) was present in `database/config.py`.
**Learning:** Default fallback connection strings often get committed and expose local or staging environment credentials, making it easier for attackers to identify and potentially exploit database access vectors.
**Prevention:** Always require environment variables for database URLs, avoiding hardcoded default fallback credentials. Ensure application fails to start via `raise ValueError` if the variable is missing.

## 2024-05-15 - [HIGH] Information Leakage in API Error Responses
**Vulnerability:** Exception blocks in `api/events.py` and `api/recommendations.py` returned raw exception messages (`str(e)`) inside HTTP 500 responses.
**Learning:** Exposing raw exceptions directly to the API client can reveal sensitive implementation details, database schema information, or internal file paths to malicious actors.
**Prevention:** Catch generic exceptions, log them securely server-side using `logging.error(..., exc_info=True)`, and return generic HTTP error messages to the client (e.g., "An internal server error occurred...").

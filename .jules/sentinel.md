## 2024-05-24 - Fix information leakage in API endpoints
**Vulnerability:** API endpoints in `api/events.py` and `api/recommendations.py` leaked internal exception messages to the client on failure.
**Learning:** Exception messages can reveal sensitive internal system details to potential attackers.
**Prevention:** Use generic error messages for client responses and log detailed errors internally using `logger.error(..., exc_info=True)`.

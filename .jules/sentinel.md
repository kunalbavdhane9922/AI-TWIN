## 2024-07-08 - Fix Hardcoded Secrets and Information Leakage
**Vulnerability:** Found hardcoded database fallback credentials in config and unhandled exceptions leaking stack traces via API responses.
**Learning:** Default fallback configs shouldn't contain sensitive data, and API error handlers must catch exceptions securely, internally logging while returning generic client messages.
**Prevention:** Use strictly environment variable-based configuration for database credentials and enforce generic error messages for HTTP 500s.

## 2024-06-27 - [Hardcoded Secrets and Information Leakage]
**Vulnerability:** The `database/config.py` contained hardcoded database credentials, and `api/events.py` exposed raw exception stack traces in 500 error responses.
**Learning:** Initial scaffolding often relies on hardcoded strings and overly verbose errors which can be forgotten. Failing to enforce `os.getenv` without fallback for secrets opens the codebase to immediate risk.
**Prevention:** Always raise errors when critical environment variables like `DATABASE_URL` are missing. For APIs, catch exceptions securely, log internally with `exc_info=True`, and return generic messages to clients to maintain a fail-secure posture.

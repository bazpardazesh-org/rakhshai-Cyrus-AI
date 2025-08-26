"""Scheduler app using APScheduler.

This app configures and runs periodic tasks such as re‑crawling
documents, compressing indices and clearing out stale cache entries.
The scheduler is optional and can be disabled during development.
"""

__all__: list[str] = []

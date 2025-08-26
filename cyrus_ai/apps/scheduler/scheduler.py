"""Background task scheduler using APScheduler.

This module defines periodic jobs such as re‑crawling documents,
compressing vector indices and clearing caches. It can be invoked
from a management command or application startup hook. Tasks are
registered with the APScheduler's BackgroundScheduler.
"""

from __future__ import annotations

try:
    from apscheduler.schedulers.background import BackgroundScheduler  # type: ignore
except ImportError:  # pragma: no cover
    BackgroundScheduler = None  # type: ignore

from datetime import timedelta

from cyrus_ai.apps.crawler.crawler import Crawler


def start_scheduler() -> None:
    """Start the APScheduler if available."""
    if BackgroundScheduler is None:
        return
    scheduler = BackgroundScheduler()
    # Example periodic job: re-crawl allowlisted domains every day
    crawler = Crawler(allowlist=["https://example.com"], rate_limit_per_sec=1.0)

    def job():  # pragma: no cover
        # Re-crawl the seed URLs; use asyncio.run because crawl is async
        # The crawler now yields raw HTML along with extracted text.
        import asyncio

        asyncio.run(crawler.crawl(["https://example.com"]))

    scheduler.add_job(job, 'interval', days=1, id='recrawl_job')
    scheduler.start()

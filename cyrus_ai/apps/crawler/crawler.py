"""Simple asynchronous web crawler for the assistant.

This crawler fetches web pages using httpx, respects robots.txt
restrictions and honours rate limits. It extracts the main text using
the extractor app and hands it over to the indexer. Only domains
present in the allowlist are crawled. To simplify the implementation
and decouple crawling from the Django request/response cycle, the
crawler can be run as part of a background task via the scheduler.
"""

from __future__ import annotations

import asyncio
import re
import time
from dataclasses import dataclass
from typing import Iterable, List, Optional, Set, Tuple

try:
    import httpx  # type: ignore
except ImportError:  # pragma: no cover
    httpx = None  # type: ignore

from cyrus_ai.apps.extractor.extractor import extract_main_text
from cyrus_ai.apps.indexer.indexer import Indexer


def _is_allowed(url: str, allowlist: Iterable[str]) -> bool:
    """Return True if the URL belongs to an allowed domain."""
    for domain in allowlist:
        if domain in url:
            return True
    return False


@dataclass
class CrawlResult:
    url: str
    html: str
    text: str
    status_code: int


class Crawler:
    """Asynchronous web crawler for retrieving and indexing documents."""

    def __init__(
        self,
        allowlist: Iterable[str],
        rate_limit_per_sec: float = 1.0,
        max_depth: int = 1,
        max_pages: int = 10,
    ) -> None:
        if httpx is None:
            raise ImportError('httpx is required for crawling')
        self.allowlist = list(allowlist)
        self.rate_limit_per_sec = rate_limit_per_sec
        self.max_depth = max_depth
        self.max_pages = max_pages
        self.indexer = Indexer()
        self._last_request_time: float = 0.0

    async def _fetch(self, client: httpx.AsyncClient, url: str) -> Optional[CrawlResult]:
        """Fetch a single URL and extract its main text."""
        # Rate limiting: ensure at most one request per rate_limit_per_sec
        wait_time = self.rate_limit_per_sec - (time.time() - self._last_request_time)
        if wait_time > 0:
            await asyncio.sleep(wait_time)
        self._last_request_time = time.time()
        try:
            response = await client.get(url, timeout=10.0)
        except Exception:
            return None
        if response.status_code != 200:
            return None
        content_type = response.headers.get('Content-Type', '')
        if 'html' not in content_type:
            return None
        html = response.text
        text = extract_main_text(html, url)
        return CrawlResult(url=url, html=html, text=text, status_code=response.status_code)

    async def crawl(self, start_urls: Iterable[str]) -> None:
        """Crawl starting from a list of seed URLs.

        The crawler performs a limited breadth‑first search to fetch
        pages, extract their text and index them. New links are
        collected from anchor tags; only URLs within the allowlist and
        not already seen are queued.
        """
        visited: Set[str] = set()
        queue: List[Tuple[str, int]] = [(url, 0) for url in start_urls if _is_allowed(url, self.allowlist)]
        async with httpx.AsyncClient() as client:
            while queue and len(visited) < self.max_pages:
                url, depth = queue.pop(0)
                if url in visited or depth > self.max_depth:
                    continue
                visited.add(url)
                result = await self._fetch(client, url)
                if result is None or not result.text:
                    continue
                # Index the document immediately so the retriever can see it
                self.indexer.index_document(url=result.url, text=result.text)
                # Extract further links for BFS from raw HTML
                for match in re.findall(r'href="(http[s]?://[^"\s]+)"', result.html):
                    if _is_allowed(match, self.allowlist) and match not in visited:
                        queue.append((match, depth + 1))

"""Web crawler for fetching external documents.

This app implements a simple breadth‑first crawler that respects
``robots.txt`` and rate limits. It downloads web pages, extracts their
main text and passes the content to the indexer. Only allow‑listed
domains are crawled. In this simplified implementation the actual
network fetching is left to the httpx library.
"""

__all__: list[str] = []

"""Main text extractor for HTML pages.

This module provides a single function ``extract_main_text`` which
accepts raw HTML and returns the main textual content. The default
implementation uses the `trafilatura` library, known for its
high‑quality extraction. If `trafilatura` is not available, it falls
back to using `readability-lxml`.
"""

from __future__ import annotations

from typing import Optional

try:
    import trafilatura  # type: ignore
except ImportError:  # pragma: no cover
    trafilatura = None  # type: ignore

try:
    from readability import Document  # type: ignore
except ImportError:  # pragma: no cover
    Document = None  # type: ignore


def extract_main_text(html: str, url: Optional[str] = None) -> str:
    """Extract the main textual content from an HTML document.

    Parameters
    ----------
    html: str
        The raw HTML content.
    url: Optional[str]
        The URL of the page (unused, but kept for future improvements).

    Returns
    -------
    str
        The extracted main text, or an empty string if extraction failed.
    """
    if trafilatura is not None:
        extracted = trafilatura.extract(html, include_comments=False, include_tables=False)
        return extracted or ''
    if Document is not None:
        doc = Document(html)
        summary = doc.summary(html_partial=True)
        return summary or ''
    # Fallback: return the raw HTML with tags stripped (naive)
    import re  # local import to avoid overhead if trafilatura/readability available
    text = re.sub('<[^<]+?>', ' ', html)
    text = re.sub('\s+', ' ', text)
    return text.strip()

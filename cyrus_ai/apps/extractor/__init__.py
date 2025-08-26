"""Text extraction utilities for HTML content.

The extractor isolates the main body text of a web page, stripping
boilerplate content like navigation menus and advertisements. It
leverages `trafilatura` when available and falls back to
`readability-lxml` otherwise.
"""

__all__: list[str] = []

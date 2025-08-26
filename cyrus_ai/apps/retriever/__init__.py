"""Hybrid retriever combining vector and lexical search.

This app encapsulates the logic for retrieving relevant pieces of
evidence for a given question. It performs a hybrid search over the
vector and lexical stores, fuses the rankings and optionally triggers
crawling if insufficient evidence is found.
"""

__all__: list[str] = []

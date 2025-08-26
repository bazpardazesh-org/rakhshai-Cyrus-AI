"""Top-level package for the Cyrus AI project.

This package defines the Django project configuration and pulls together
the various sub-apps that implement the assistant's functionality.

The modular architecture allows each component (normalizer, retriever,
crawler, etc.) to be developed and tested independently while still
integrating cleanly into the overall Django project.
"""

__all__ = [
    "__version__",
]

__version__ = "0.1.0"

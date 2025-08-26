"""API Gateway app for the Persian Assistant.

This app exposes RESTful endpoints for interacting with the assistant. It
validates input, delegates work to the underlying components and
returns JSON responses. The API follows the contract described in the
system design: clients POST their questions to ``/api/ask/`` with a
``user_id`` and receive an answer along with diagnostics.
"""

__all__: list[str] = []

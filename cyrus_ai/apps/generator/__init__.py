"""Answer generation module for the assistant.

The generator uses a local language model (e.g. via llama-cpp-python)
to craft a concise, coherent answer in Persian based on the retrieved
evidence. If the model is unavailable the generator falls back to a
simple heuristic summarization.
"""

__all__: list[str] = []

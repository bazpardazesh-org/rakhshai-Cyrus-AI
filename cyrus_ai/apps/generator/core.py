"""Generate answers from evidence using a local LLM or heuristic fallback.

The generator aggregates the question and retrieved evidence into a
prompt and feeds it into a local instruction‑tuned language model
implemented via llama-cpp-python. The model produces a concise answer
in Persian. If llama-cpp is unavailable, the generator simply
concatenates the evidence snippets and returns them as the answer.
"""

from __future__ import annotations

from typing import List, Optional

try:
    from llama_cpp import Llama  # type: ignore
except ImportError:  # pragma: no cover
    Llama = None  # type: ignore


class Generator:
    """Answer generator using a local LLaMA model or fallback heuristics."""

    def __init__(self, model_path: Optional[str] = None) -> None:
        """Initialize the generator.

        Parameters
        ----------
        model_path: Optional[str]
            Path to the quantized LLaMA model file (gguf). If None, the
            generator will attempt to load a default model. If loading
            fails, it will resort to heuristic summarization.
        """
        self.model = None
        if Llama is not None:
            try:
                path = model_path or 'models/multilingual-instruct.gguf'
                # ``n_ctx`` controls the context length (can be tuned)
                self.model = Llama(model_path=path, n_ctx=2048)
            except Exception:
                self.model = None

    def _build_prompt(self, question: str, evidence_texts: List[str], metadata: dict) -> str:
        """Construct the prompt fed to the language model."""
        instructions = (
            "شما یک دستیار پاسخ‌گوی فارسی هستید. سوال کاربر و برخی شواهد را دریافت "
            "می‌کنید و باید پاسخی کوتاه، دقیق و مؤدب ارائه دهید. اگر شواهد کافی "
            "یا مرتبط ندارید، به صراحت عدم قطعیت خود را بیان کنید."
        )
        evidence_section = "\n\n".join(evidence_texts[:5])  # use top 5 evidence snippets
        prompt = (
            f"{instructions}\n\n"
            f"سوال: {question}\n"
            f"شواهد:\n{evidence_section}\n\n"
            f"پاسخ را بنویس:"
        )
        return prompt

    def _generate_with_model(self, prompt: str) -> str:
        """Generate text using the loaded LLaMA model."""
        if self.model is None:
            return ''
        response = self.model.create_completion(
            prompt=prompt,
            max_tokens=256,
            temperature=0.7,
            top_p=0.9,
            stop=["\n", "###"],
        )
        return response['choices'][0]['text'].strip()

    def generate_answer(
        self,
        question: str,
        evidence_chunks: List[object],
        metadata: Optional[dict] = None,
    ) -> str:
        """Produce an answer from the question and evidence.

        Parameters
        ----------
        question: str
            The user's question (already normalized).
        evidence_chunks: List[object]
            List of chunk objects containing text and associated metadata.
        metadata: Optional[dict]
            Additional metadata such as source or confidence; unused here
            but could be included in the prompt for more transparency.

        Returns
        -------
        str
            The generated answer. If the LLM is unavailable, returns a
            concatenation of evidence snippets.
        """
        evidence_texts = [getattr(chunk, 'text_norm', str(chunk)) for chunk in evidence_chunks]
        # If no evidence was found, state uncertainty
        if not evidence_texts:
            return 'متأسفم، اطلاعات کافی برای پاسخ‌گویی به این سوال در دسترس نیست.'
        # Build the prompt
        prompt = self._build_prompt(question, evidence_texts, metadata or {})
        if self.model is not None:
            result = self._generate_with_model(prompt)
            if result:
                return result
        # Fallback: simple summarization by concatenation
        return ' '.join(evidence_texts)[:500]  # limit length to 500 characters

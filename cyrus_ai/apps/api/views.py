"""Views for the API Gateway.

Defines the HTTP endpoints that clients interact with. Each view
validates input, calls into the appropriate components of the system
and returns a JSON response. The views are kept thin to adhere to
Django's MTV (Model–Template–View) separation of concerns.
"""

from __future__ import annotations

import json
from typing import Any, Dict

from django.http import HttpRequest, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from cyrus_ai.apps.normalize.utils import normalize_text
from cyrus_ai.apps.retriever.core import Retriever, RetrievalResult
from cyrus_ai.apps.generator.core import Generator
from cyrus_ai.apps.storage.models import Answer, AnswerEvidence, Chunk, Question


@csrf_exempt
@require_http_methods(["POST"])
def ask_view(request: HttpRequest) -> JsonResponse:
    """Endpoint for posing a question to the assistant.

    Expects a JSON payload with ``question`` and optional ``user_id``.
    The question is normalized, then passed to the retriever. If
    sufficient internal evidence is found, an answer is generated. If
    not, the retriever may trigger crawling to gather fresh evidence.

    The result is stored in the database and returned to the client
    along with diagnostic information such as confidence and number of
    evidence chunks used.
    """
    try:
        payload = json.loads(request.body.decode('utf-8'))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        return JsonResponse({'error': f'Invalid JSON: {exc}'}, status=400)

    question_text: str | None = payload.get('question')
    user_id: str | None = payload.get('user_id')
    if not question_text:
        return JsonResponse({'error': 'Field "question" is required.'}, status=400)

    # Normalize the question (e.g. fix spacing and orthography)
    normalized_question: str = normalize_text(question_text)

    # Execute hybrid retrieval to gather evidence.
    retriever = Retriever()
    retrieval_result: RetrievalResult = retriever.retrieve(normalized_question)

    # Use the local LLM to generate a final answer.
    generator = Generator()
    answer_text: str = generator.generate_answer(
        question=normalized_question,
        evidence_chunks=[chunk for chunk, _score in retrieval_result.evidence],
        metadata={
            'source': retrieval_result.source,
            'confidence': retrieval_result.confidence,
        },
    )

    # Persist the question and answer in the database.
    question_obj = Question.objects.create(
        user_id=user_id or '', question_norm=normalized_question
    )
    answer_obj = Answer.objects.create(
        question=question_obj,
        answer_text=answer_text,
        source=retrieval_result.source,
        confidence=retrieval_result.confidence,
    )
    # Link answer to evidence chunks
    for chunk, score in retrieval_result.evidence:
        AnswerEvidence.objects.create(answer=answer_obj, chunk=chunk, score=score)

    response_data: Dict[str, Any] = {
        'answer': answer_text,
        'source': retrieval_result.source,
        'diagnostics': {
            'confidence': retrieval_result.confidence,
            'evidence_count': len(retrieval_result.evidence),
        },
    }
    return JsonResponse(response_data)

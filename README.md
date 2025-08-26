# Cyrus AI
A Django-based Persian language assistant.
This non-commercial edition was created and developed by the [Rakhsh AI](https://rakhshai.com/) development team, affiliated with Aria Haman Mehr Parseh Co.
## Project Overview

Cyrus AI is a Django-based Persian question-answering assistant that
normalizes input text, retrieves relevant passages using a hybrid
combination of FAISS vector search and BM25 lexical search, and
generates responses with a LLaMA model.

### Architecture

Key modules in the project include:

- `retriever` – coordinates hybrid search across vector and lexical
  indexes.
- `generator` – produces answers using the LLaMA model.
- `embedder` – creates text embeddings for vector similarity.
- `vector_store` – stores embeddings and performs FAISS-based
  retrieval.
- `lexical_store` – handles BM25 retrieval for lexical matching.
- `storage` – persists ingested documents and associated metadata.
- `api` – exposes assistant features through Django endpoints.

## Installation

1. Create a virtual environment (optional but recommended):

```bash
python -m venv .venv
source .venv/bin/activate
```

2. Install the required packages:

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

3. Apply database migrations:

```bash
python manage.py migrate
```

The project defaults to the CPU version of FAISS. For GPU support, replace
`faiss-cpu` with `faiss-gpu`:

```bash
pip uninstall faiss-cpu
pip install faiss-gpu
```

## Configuration

The application relies on several environment variables:

- `DJANGO_SECRET_KEY` – Secret key used by Django. Defaults to `django-insecure-placeholder`. Override with `export DJANGO_SECRET_KEY='your-secret-key'`.
- `DJANGO_DEBUG` – Controls Django's debug mode. Defaults to `1` (enabled). Set to `0` to disable: `export DJANGO_DEBUG=0`.
- `DJANGO_ALLOWED_HOSTS` – Space-separated list of allowed host/domain names. Defaults to `localhost 127.0.0.1`. Override with `export DJANGO_ALLOWED_HOSTS='example.com www.example.com'`.
- `FAISS_INDEX_PATH_DEV` – Path to the FAISS index when in development (debug) mode. Defaults to `faiss.index`. Override with `export FAISS_INDEX_PATH_DEV=/path/to/index`.
- `FAISS_INDEX_PATH_PROD` – Path to the FAISS index when in production. Defaults to `faiss.index`. Override with `export FAISS_INDEX_PATH_PROD=/path/to/index`.

Once dependencies are installed, you can run the Django development server:

```bash
python manage.py runserver
```

## Usage

With the development server running, send a POST request to `/api/ask/` to
query the assistant:

```bash
curl -X POST http://localhost:8000/api/ask/ \
  -H "Content-Type: application/json" \
  -d '{
    "question": "تهران کجاست؟",
    "user_id": "user-123"
  }'
```

**Request JSON**

```json
{
  "question": "تهران کجاست؟",
  "user_id": "user-123"
}
```

**Response JSON**

```json
{
  "answer": "تهران پایتخت ایران است.",
  "source": "internal",
  "diagnostics": {
    "confidence": 0.95,
    "evidence_count": 3
  }
}
```

## Testing

Run the project's test suite using Django's test runner:

```bash
python manage.py test
```

Before running tests, ensure the FAISS and `rank-bm25` packages are installed.
These dependencies are included in `requirements.txt`.




Using the scikit-learn library, the metrics of accuracy, recall, and F1-score were computed for the “positive” class. The results obtained are:

* **Overall accuracy**: 0.80 — meaning 4 out of 5 samples were classified correctly.
* **Precision for the positive class**: 0.75 — among all items the model predicted as positive, 75% were actually positive.
* **Recall for the positive class**: 1.00 — all positive examples in the dataset were correctly identified by the model.
* **F1-score for the positive class**: 0.86 — the harmonic mean of precision and recall.

The full classification report was as follows:

```
              precision    recall  f1-score   support

    negative       1.00      0.50      0.67         2
    positive       0.75      1.00      0.86         3

    accuracy                           0.80         5
   macro avg       0.88      0.75      0.76         5
weighted avg       0.85      0.80      0.78         5
```
```markdown
# Evaluation Notes (README)

- **Important:** This is a simplified evaluation using a small classifier to illustrate the metric-calculation process.
- It does not reflect the actual performance of the LLaMA-based question-answering system in this project.
- Evaluating the full system requires:
  - Running the complete pipeline.
  - Measuring its outputs on a proper Persian dataset.
```

## No Dependence on External or Cloud Services

Completely independent of external services — This project has no reliance on cloud APIs or outside services for text processing, search, or response generation; all modules use local models and open-source libraries. This independence means greater security, lower costs, and the ability to operate in offline environments.

## Persian-Specialized Algorithms: Normalization + Hybrid Search (Vector/BM25)

Specialized algorithms for Persian language analysis — The input text is first standardized with Persian normalization tools , then, using a combination of vector (semantic) search and BM25 lexical search, the most relevant text segments are selected. This hybrid method provides high accuracy for answering in Persian.

## Local Large Language Model (LLaMA) for Response Generation

Local large language model (LLaMA) — The “generator” module uses a LLaMA model file running on a server; therefore, responses are generated without sending data outside. If the model is unavailable, the system provides a concise answer based on the available evidence.

## Domain Allowlist for Crawling and Indexing Persian Content (ALLOWED\_DOMAINS)

Ability to define an allowlist of domains for data crawling — Part of the project is dedicated to crawling and indexing Persian content, and to prevent untrustworthy sources, you can specify trusted domains in the ALLOWED\_DOMAINS settings (by default, [https://fa.wikipedia.org](https://fa.wikipedia.org)). Developers can add other domains—such as reputable news agencies or Persian educational resources—to this list and enrich their database.

## Open-Source, Modular, and Extensible (MIT License)

Open-source and extensible — The project’s code is released under the MIT license, and its modular structure (separate modules for search, generation, normalization, crawling, and storage) makes development and customization easy. You can replace or upgrade existing modules and add new features.

## Why the Best? Advantages over Alternatives

Why the best? — At present, there are few open-source projects that focus on Persian and combine advanced algorithms such as FAISS, BM25, and LLaMA. By offering offline operation, hybrid search, a local LLM, and the ability to crawl Persian sources, this system is one of the most complete and professional frameworks for Persian language processing. Of course, the label “best” is relative; but compared with available alternatives, it has distinctive and practical features that make it a standout choice for developers.


## Data Storage

### Database models
The core data structure is implemented using Django’s ORM models. Each user question is normalized and stored in the Question table; this table contains the user ID, the normalized question text, and a creation timestamp. Long text fields in Django use TextField, designed to store large paragraphs and other sizeable text content.

The generated response by the language model is stored in the Answer table, linked to its corresponding question through a foreign key. This table holds the answer text, the origin of the answer (internal or web), and a confidence score. During crawling or file ingestion, raw documents are stored in the Document table, which tracks the URL or local identifier, the title, language (defaulting to Persian), and a SimHash value used for detecting duplicate documents. The document text is split into smaller segments; each segment is stored as an entry in the Chunk table with its normalized text. The relationship between answers and the text segments used to produce them is recorded in the AnswerEvidence table, allowing every answer to easily reference the evidence that supported it.

### Vector store
For semantic similarity, the system uses the FAISS library. Each text segment (Chunk) is converted to a fixed-length vector via a sentence transformer model. These vectors are stored in a FAISS index that persists on disk; FAISS supports keeping indexes on disk instead of entirely in memory. When the VectorStore is initialized, it checks for an existing index file and loads it; otherwise, it creates a new one. When new vectors are added, the index is updated and written to disk.

### Lexical store
In parallel with vector search, the system uses the BM25 algorithm to perform lexical (term-based) retrieval. This component relies on the rank_bm25 library and stores a simple index of tokenized documents in memory. The BM25Okapi class takes a list of tokenized documents and builds an index over them; queries are also tokenized and scored against this index. BM25 is a ranking algorithm that evaluates documents based on their relevance to the query, considering both term frequency and document length, which offers more accurate lexical matches.

### Data flow and indexing
When a new document is crawled or added, the raw text is first normalized. The text is then split into several sentences and groups of sentences are combined into segments. Each segment is processed to produce both a vector embedding and a list of lexical tokens, which are then added to the FAISS index and BM25 index respectively. To avoid re-indexing nearly identical documents, a SimHash is computed for each document; if it matches an existing document’s SimHash, indexing is skipped. This helps limit the database and index sizes.

### Retrieval and response generation
When a question is received, it is normalized, embedded into a vector, and tokenized for lexical search. The system queries both the vector store and the BM25 index simultaneously. The results are combined based on a weighted score, and the best segments are selected as evidence. These evidence segments are passed to the language model to produce the final answer. The question, answer, and evidence are then stored in their respective tables.

Overall, the text data storage system of the assistant combines a relational database (for storing questions, answers, and document metadata) with specialized indexes: a persistent FAISS vector index for semantic search and an in-memory BM25 index for lexical search. This design enables efficient and precise information retrieval while effectively handling long texts through Django’s text field management.


## License

Released under the MIT License. This permissive license lets you:

- Use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the software.
- Include the copyright notice and license in all copies.
- Accept that the software is provided "as is", without warranty of any kind.

See [LICENSE](LICENSE) for full license text.

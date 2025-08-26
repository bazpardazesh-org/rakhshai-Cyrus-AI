"""Default configuration values for the Persian assistant."""

# Retrieval thresholds
MIN_INTERNAL_CONFIDENCE: float = 0.2  # minimum confidence to avoid crawling
VECTOR_TOP_K: int = 5  # number of vector neighbours to retrieve
LEXICAL_TOP_K: int = 5  # number of lexical matches to retrieve
ALPHA: float = 0.7  # weighting factor for vector vs lexical scores

# Crawler settings
ALLOWED_DOMAINS: list[str] = [
    # Populate with domains you trust and wish to crawl
    'https://fa.wikipedia.org',
]
RATE_LIMIT_PER_SEC: float = 0.5
MAX_CRAWL_DEPTH: int = 1
MAX_PAGES_PER_REQUEST: int = 5

# Embedding model
EMBEDDING_MODEL_NAME: str = 'intfloat/multilingual-e5-base'

# LLM model path (for llama-cpp)
LLM_MODEL_PATH: str = 'models/multilingual-instruct.gguf'

# FAISS index paths
# Default locations of the persisted FAISS vector index for different
# deployment environments.  These can be overridden via environment
# variables ``FAISS_INDEX_PATH_DEV`` and ``FAISS_INDEX_PATH_PROD`` in the
# Django settings.
FAISS_INDEX_PATH_DEV: str = 'faiss.index'
FAISS_INDEX_PATH_PROD: str = 'faiss.index'

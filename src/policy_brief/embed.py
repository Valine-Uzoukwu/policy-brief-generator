"""Turn text chunks into vectors, so similar meanings can be found by distance."""

from functools import lru_cache
from typing import TYPE_CHECKING

import numpy as np

if TYPE_CHECKING:
    from sentence_transformers import SentenceTransformer

# Runs locally, so no API key or cost. It reads up to 512 tokens, which fits typical
# 1000-character chunks; anything past a model's limit is silently ignored.
MODEL_NAME = "BAAI/bge-small-en-v1.5"


@lru_cache(maxsize=1)
def _load_model() -> "SentenceTransformer":
    """Load the model once and reuse it. The first ever call downloads it."""
    # Imported here because it's slow to load, and the HTTP API doesn't need it.
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(MODEL_NAME)


def embed(texts: list[str]) -> np.ndarray:
    """Return one vector per text, in the same order.

    Args:
        texts: the chunks to embed.

    Returns:
        An array of shape (len(texts), 384). The width must match the
        `embedding` column in `db.py`.
    """
    # Unit-length vectors keep scores comparable between chunks.
    return _load_model().encode(texts, normalize_embeddings=True)

# bge models were trained with this prefix on questions, but not on the passages
# they search. Leaving it off still works, just a little less accurately.
QUERY_PREFIX = "Represent this sentence for searching relevant passages: "


def embed_query(query: str) -> np.ndarray:
    """Return one vector for a search query, with bge's query prefix added."""
    return embed([QUERY_PREFIX + query])[0]
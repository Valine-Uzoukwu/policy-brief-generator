"""Hybrid search: combine meaning-based and keyword-based results into one ranking."""

import psycopg

from .db import keyword_search, semantic_search
from .embed import embed_query
from .models import SearchHit


def reciprocal_rank_fusion(
    result_lists: list[list[SearchHit]], k: int = 60, limit: int = 5
) -> list[SearchHit]:
    """Merge several ranked lists into one, rewarding chunks that rank well in any of them.

    Args:
        result_lists: each inner list is one search's results, best first.
        k: damping constant. Bigger k flattens the gap between rank 1 and rank 10.
        limit: how many merged results to return.

    Returns:
        The best `limit` hits, each with its fused score, best first.
    """
    # A chunk is identified by its document and position, so the same chunk
    # found by both searches lands on the same key.
    scores: dict[tuple[str, int], float] = {}
    hits: dict[tuple[str, int], SearchHit] = {}
    for results in result_lists:
        # Ranks start at 1, so the top result scores 1 / (k + 1).
        for rank, hit in enumerate(results, start=1):
            key = (hit.document_number, hit.chunk_index)
            # Add, don't overwrite: a chunk found by both searches gets both scores.
            scores[key] = scores.get(key, 0.0) + 1 / (k + rank)
            hits[key] = hit
    # Highest fused score first.
    ranked = sorted(scores, key=lambda key: scores[key], reverse=True)
    # model_copy returns a new object, so the input hits aren't changed.
    return [hits[key].model_copy(update={"score": scores[key]}) for key in ranked[:limit]]


def hybrid_search(conn: psycopg.Connection, query: str, limit: int = 5) -> list[SearchHit]:
    """Search chunks by meaning and by keyword, then fuse the two rankings.

    Args:
        conn: an open connection to a database with embedded chunks.
        query: the user's question or search words.
        limit: how many results to return.

    Returns:
        Up to `limit` hits, best first.
    """
    # Fetch more than needed from each search, so fusion has candidates to choose from.
    candidates = limit * 4
    by_meaning = semantic_search(conn, embed_query(query), candidates)
    by_keyword = keyword_search(conn, query, candidates)
    return reciprocal_rank_fusion([by_meaning, by_keyword], limit=limit)
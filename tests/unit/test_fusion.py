"""Unit tests for reciprocal_rank_fusion. No database, no model."""

import pytest

from policy_brief.models import SearchHit
from policy_brief.search import reciprocal_rank_fusion


def hit(doc: str, index: int = 0) -> SearchHit:
    """Make a small hit. Only the document and index matter to fusion."""
    return SearchHit(document_number=doc, chunk_index=index, content=f"{doc}-{index}")


def test_found_by_both_beats_found_by_one() -> None:
    # B is second in both lists; A and C are each first in only one.
    by_meaning = [hit("A"), hit("B")]
    by_keyword = [hit("C"), hit("B")]
    fused = reciprocal_rank_fusion([by_meaning, by_keyword])
    assert fused[0].document_number == "B"


def test_score_is_sum_of_reciprocal_ranks() -> None:
    fused = reciprocal_rank_fusion([[hit("A")], [hit("B"), hit("A")]], k=60)
    scores = {h.document_number: h.score for h in fused}
    assert scores["A"] == pytest.approx(1 / 61 + 1 / 62)
    assert scores["B"] == pytest.approx(1 / 61)


def test_results_are_best_first_and_cut_to_limit() -> None:
    fused = reciprocal_rank_fusion([[hit("A"), hit("B"), hit("C")]], limit=2)
    assert [h.document_number for h in fused] == ["A", "B"]


def test_same_document_different_chunks_are_separate() -> None:
    fused = reciprocal_rank_fusion([[hit("A", 0), hit("A", 1)]])
    assert [(h.document_number, h.chunk_index) for h in fused] == [("A", 0), ("A", 1)]


def test_empty_lists_give_no_results() -> None:
    assert reciprocal_rank_fusion([[], []]) == []
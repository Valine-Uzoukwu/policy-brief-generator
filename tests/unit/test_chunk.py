"""Unit tests for chunk_text. No database, no network, no model."""

from policy_brief.chunk import chunk_text


def test_empty_text_gives_no_chunks() -> None:
    assert chunk_text("") == []
    assert chunk_text("   \n\n  ") == []


def test_short_text_is_one_chunk() -> None:
    assert chunk_text("One short paragraph.") == ["One short paragraph."]


def test_small_paragraphs_are_packed_together() -> None:
    text = "First paragraph.\n\nSecond paragraph.\n\nThird paragraph."
    assert chunk_text(text, max_chars=1000) == [
        "First paragraph.\n\nSecond paragraph.\n\nThird paragraph."
    ]


def test_new_chunk_starts_when_the_next_paragraph_would_not_fit() -> None:
    text = ("a" * 60) + "\n\n" + ("b" * 60)
    assert chunk_text(text, max_chars=100) == ["a" * 60, "b" * 60]


def test_no_chunk_is_longer_than_max_chars() -> None:
    text = "x" * 2500  # one paragraph longer than the limit
    chunks = chunk_text(text, max_chars=1000)
    assert [len(c) for c in chunks] == [1000, 1000, 500]


def test_no_text_is_lost() -> None:
    text = "Alpha beta.\n\nGamma delta.\n\n" + ("z" * 1500)
    joined = "".join(chunk_text(text, max_chars=1000)).replace("\n", "")
    assert joined == text.replace("\n", "")
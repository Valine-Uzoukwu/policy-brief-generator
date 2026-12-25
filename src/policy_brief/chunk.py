"""Split long document text into chunks small enough to embed and search."""

import re


def chunk_text(text: str, max_chars: int = 1000) -> list[str]:
    """Split text into chunks of at most max_chars, keeping paragraphs together.

    Args:
        text: the full document text. Paragraphs are separated by blank lines.
        max_chars: the longest a chunk may be.

    Returns:
        Chunks in document order. Empty or blank text gives an empty list.
    """
    # Paragraphs are separated by blank lines. Drop empty ones.
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]

    # [aaa,bbb,ccc]
    chunks: list[str] = []
    current = ""
    for para in paragraphs:
        # A paragraph longer than max_chars is cut into max_chars-sized pieces.
        for i in range(0, len(para), max_chars):
            piece = para[i : i + max_chars]
            # + 2 counts the "\n\n" that would join current and piece.
            if current and len(current) + 2 + len(piece) > max_chars:
                chunks.append(current)
                current = ""
            current = f"{current}\n\n{piece}" if current else piece
    # Whatever is left after the loop is the last chunk.
    if current:
        chunks.append(current)
    return chunks
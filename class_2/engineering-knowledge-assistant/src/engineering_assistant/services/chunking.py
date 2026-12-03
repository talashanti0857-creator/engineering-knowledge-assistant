"""Split extracted document text into deterministic overlapping chunks."""


import re

def chunk_text(text: str, max_chars: int = 1000, overlap: int = 150) -> list[str]:
    if max_chars <= 0:
        raise ValueError("max_chars must be positive")
    if overlap < 0 or overlap >= max_chars:
        raise ValueError("overlap must be >= 0 and < max_chars")

    # Normalize whitespace: any run of spaces/tabs/newlines -> single space
    cleaned = re.sub(r"\s+", " ", text).strip()
    if not cleaned:
        return []

    chunks = []
    step = max_chars - overlap
    start = 0
    while start < len(cleaned):
        end = start + max_chars
        chunks.append(cleaned[start:end])
        if end >= len(cleaned):
            break
        start += step
    return chunks
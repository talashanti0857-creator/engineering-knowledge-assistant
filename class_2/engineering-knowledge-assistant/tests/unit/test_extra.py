import pytest
from engineering_assistant.services.chunking import chunk_text

def test_chunking_with_custom_overlap():
    """Extra Test 1: Check that chunks are created correctly and have the requested overlap."""
    text = "ABCDEFGHIJ"
    # max_chars=4, overlap=2 means step is 2. 
    # Chunk 1: ABCD, Chunk 2: CDEF, Chunk 3: EFGH, Chunk 4: GHIJ
    chunks = chunk_text(text, max_chars=4, overlap=2)
    assert len(chunks) == 4
    assert chunks[0] == "ABCD"
    assert chunks[1] == "CDEF"

def test_unsupported_file_extension():
    """Extra Test 2: Ensure the extractor raises ValueError for an unsupported file type."""
    from engineering_assistant.services.extraction import extract_text
    from pathlib import Path
    
    # We don't even need a real file to test this, just a path with a bad extension
    fake_path = Path("test.csv")
    with pytest.raises(ValueError):
        extract_text(fake_path)
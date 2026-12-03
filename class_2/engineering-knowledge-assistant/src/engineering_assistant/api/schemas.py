"""Pydantic response models exposed by the HTTP API."""

from pydantic import BaseModel

class DocumentOut(BaseModel):
    id: int
    filename: str
    relative_path: str
    extension: str
    size_bytes: int
    sha256: str
    created_at: str

class IngestResult(BaseModel):
    discovered: int
    indexed: int
    skipped: int

class SearchResult(BaseModel):
    chunk_id: int
    chunk_index: int
    text: str
    document_id: int
    filename: str
    relative_path: str

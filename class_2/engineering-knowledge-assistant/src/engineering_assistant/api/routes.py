"""HTTP route declarations for the Engineering Knowledge Assistant."""

from pathlib import Path
from fastapi import APIRouter, HTTPException, Query, status, Response
from engineering_assistant.api.schemas import DocumentOut, IngestResult, SearchResult
from engineering_assistant.services.ingestion import ingest_directory
from engineering_assistant.repositories import documents as repo

def create_router(db_path: Path, docs_dir: Path) -> APIRouter:
    router = APIRouter()

    @router.get("/health")
    def health():
        return {"status": "ok"}

    @router.post("/documents/ingest", response_model=IngestResult)
    def ingest():
        result = ingest_directory(docs_dir, db_path)
        return result

    @router.get("/documents", response_model=list[DocumentOut])
    def list_docs():
        return repo.list_documents(db_path)

    @router.get("/documents/{document_id}", response_model=DocumentOut)
    def get_doc(document_id: int):
        doc = repo.get_document(db_path, document_id)
        if doc is None:
            raise HTTPException(status_code=404, detail="Document not found")
        return doc

    @router.delete("/documents/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
    def delete_doc(document_id: int):
        if not repo.delete_document(db_path, document_id):
            raise HTTPException(status_code=404, detail="Document not found")
        return Response(status_code=204)

    @router.get("/search", response_model=list[SearchResult])
    def search(q: str = Query(..., min_length=1), limit: int = Query(10, ge=1, le=100)):
        return repo.search_chunks(db_path, q, limit=limit)

    return router
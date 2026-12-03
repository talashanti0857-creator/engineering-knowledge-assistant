"""Coordinate document discovery, extraction, chunking and persistence."""

import hashlib
from pathlib import Path
from engineering_assistant.services.catalog import discover_documents, describe_document
from engineering_assistant.services.extraction import extract_text
from engineering_assistant.services.chunking import chunk_text
from engineering_assistant.repositories import documents as repo

def ingest_directory(root: Path, db_path: Path) -> dict:
    repo.initialize_database(db_path)
    discovered = 0
    indexed = 0
    skipped = 0

    for path in discover_documents(root):
        discovered += 1
        try:
            meta = describe_document(path, root)
            text = extract_text(path)
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            chunks = chunk_text(text)

            repo.save_document(
                db_path=db_path,
                doc_info=meta,
                sha256=digest,
                chunks=chunks
            )
            indexed += 1
        except Exception as exc:
            print(f"Skipping {path}: {exc}")
            skipped += 1

    return {"discovered": discovered, "indexed": indexed, "skipped": skipped}

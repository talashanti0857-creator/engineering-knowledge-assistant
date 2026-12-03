"""SQLite access for document metadata and extracted text chunks."""

import sqlite3
from pathlib import Path
from engineering_assistant.services.catalog import DocumentInfo

DB_PATH = Path("data/assistant.sqlite3")

def get_connection(db_path: Path = DB_PATH) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def initialize_database(db_path: Path = DB_PATH) -> None:
    with get_connection(db_path) as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            relative_path TEXT NOT NULL UNIQUE,
            extension TEXT NOT NULL,
            size_bytes INTEGER NOT NULL,
            sha256 TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS chunks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            document_id INTEGER NOT NULL,
            chunk_index INTEGER NOT NULL,
            text TEXT NOT NULL,
            FOREIGN KEY (document_id) REFERENCES documents(id) ON DELETE CASCADE,
            UNIQUE (document_id, chunk_index)
        );
        """)

def save_document(db_path: Path, doc_info: DocumentInfo, sha256: str, chunks: list[str]) -> int:
    with get_connection(db_path) as conn:
        cur = conn.execute("""
            INSERT INTO documents (filename, relative_path, extension, size_bytes, sha256)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(relative_path) DO UPDATE SET
                filename = excluded.filename,
                extension = excluded.extension,
                size_bytes = excluded.size_bytes,
                sha256 = excluded.sha256
        """, (doc_info.name, doc_info.relative_path, doc_info.extension, doc_info.size_bytes, sha256))

        row = conn.execute("SELECT id FROM documents WHERE relative_path = ?", (doc_info.relative_path,)).fetchone()
        doc_id = row["id"]

        conn.execute("DELETE FROM chunks WHERE document_id = ?", (doc_id,))
        conn.executemany(
            "INSERT INTO chunks (document_id, chunk_index, text) VALUES (?, ?, ?)",
            [(doc_id, i, text) for i, text in enumerate(chunks)],
        )
        return doc_id

def list_documents(db_path: Path = DB_PATH) -> list[dict]:
    with get_connection(db_path) as conn:
        rows = conn.execute("SELECT id, filename, relative_path, extension, size_bytes, sha256, created_at FROM documents ORDER BY id").fetchall()
    return [dict(r) for r in rows]

def get_document(db_path: Path, document_id: int) -> dict | None:
    with get_connection(db_path) as conn:
        row = conn.execute("SELECT * FROM documents WHERE id = ?", (document_id,)).fetchone()
    return dict(row) if row else None

def delete_document(db_path: Path, document_id: int) -> bool:
    with get_connection(db_path) as conn:
        cur = conn.execute("DELETE FROM documents WHERE id = ?", (document_id,))
        return cur.rowcount > 0

def search_chunks(db_path: Path, query: str, limit: int = 10) -> list[dict]:
    if not query or not str(query).strip():
        raise ValueError("query must not be empty")
    if limit <= 0:
        raise ValueError("limit must be greater than 0")
    
    like = f"%{query}%"
    with get_connection(db_path) as conn:
        rows = conn.execute("""
            SELECT c.id AS chunk_id, c.chunk_index, c.text,
                   d.id AS document_id, d.filename, d.relative_path
            FROM chunks c
            JOIN documents d ON d.id = c.document_id
            WHERE c.text LIKE ? COLLATE NOCASE
            ORDER BY d.id, c.chunk_index
            LIMIT ?
        """, (like, limit)).fetchall()
    return [dict(r) for r in rows]
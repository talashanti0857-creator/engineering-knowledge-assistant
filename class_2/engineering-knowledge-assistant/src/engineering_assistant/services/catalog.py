"""Discover and describe documents for the course project.

These functions are the Class 1 starter tasks. They intentionally remain
unfinished in the public Class 2 snapshot. Read the unit tests before coding.
"""

from dataclasses import dataclass
from pathlib import Path

@dataclass(frozen=True)
class DocumentInfo:
    name: str
    relative_path: str
    extension: str
    size_bytes: int

def is_supported_document(path: Path) -> bool:
    supported_extensions = {".pdf", ".txt", ".md"}
    return path.is_file() and path.suffix.lower() in supported_extensions

def discover_documents(root: Path) -> list[Path]:
    if not root.exists():
        return []
    if not root.is_dir():
        raise NotADirectoryError(f"{root} is not a directory")
    files = [p for p in root.rglob("*") if is_supported_document(p)]
    return sorted(files, key=lambda p: p.relative_to(root).as_posix())

def describe_document(path: Path, root: Path) -> DocumentInfo:
    if not is_supported_document(path):
        raise ValueError(f"Unsupported file: {path}")
    try:
        rel_path = path.relative_to(root).as_posix()
    except ValueError:
        raise ValueError(f"{path} is outside {root}")
    return DocumentInfo(
        name=path.name,
        relative_path=rel_path,
        extension=path.suffix.lower(),
        size_bytes=path.stat().st_size,
    )

def build_manifest(root: Path) -> list[DocumentInfo]:
    return [describe_document(p, root) for p in discover_documents(root)]